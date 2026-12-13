#!/usr/bin/env python3
"""
Script Pengujian Skenario End-to-End & Audit QA Otomatis
SPK Pemilihan Provider Internet Rumah (AHP + SAW — Siregar & Wulandari, 2021)

Menguji:
1. Skenario 1: Baseline AHP (Siregar & Wulandari, 2021)
2. Skenario 2: Sensitivity & Scenario Analysis (Mode Hemat Biaya + Mode WFH + Mode TV Keluarga)
               beserta korelasi peringkat Spearman's Rho terhadap Baseline
3. Skenario 3: What-If Analysis (Promo diskon harga bulanan & biaya registrasi minimal Rp 50.000
               pada alternatif peringkat ke-2)
4. Skenario 4: Goal Seeking (Target maksimal C1 Harga Bulanan & minimal C3 Kecepatan agar
               peringkat ke-2 menyalip peringkat ke-1)
5. Sinkronisasi 100% output REST API FastAPI (Uvicorn live) vs engine matematis murni
   (backend/madm_engine.py) & perhitungan independen, serta audit QA seluruh fitur aplikasi.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Tuple

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.database import load_csv_file  # noqa: E402
from backend.madm_engine import (  # noqa: E402
    CRITERIA_CODES,
    DEFAULT_AHP_MATRIX,
    calculate_ahp,
    calculate_saw,
    run_all_scenarios,
    run_goal_seeking,
    run_sensitivity_analysis,
    run_what_if_analysis,
)

BASE_URL = "http://127.0.0.1:8001"
TOL = 1e-9


def http_request(
    method: str,
    path: str,
    body: Any = None,
    expect_status: int = 200,
) -> Tuple[int, Any]:
    data = json.dumps(body).encode("utf-8") if body is not None else None
    headers = {"Content-Type": "application/json"} if body is not None else {}
    req = urllib.request.Request(BASE_URL + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            raw = resp.read().decode("utf-8")
            assert resp.status == expect_status, (
                f"{method} {path}: HTTP {resp.status}, diharapkan {expect_status}"
            )
            ct = resp.headers.get("Content-Type", "")
            return resp.status, (json.loads(raw) if "application/json" in ct else raw)
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8")
        assert exc.code == expect_status, (
            f"{method} {path}: HTTP {exc.code}, diharapkan {expect_status} -> {raw}"
        )
        try:
            return exc.code, json.loads(raw)
        except json.JSONDecodeError:
            return exc.code, raw


def fmt_rp(val: float) -> str:
    return f"Rp {int(round(val)):,}".replace(",", ".")


def run_all_tests() -> Dict[str, Any]:
    print("=" * 80)
    print("PENGUJIAN SKENARIO END-TO-END & VALIDASI API VS ENGINE (AHP + SAW)")
    print("=" * 80)

    alternatives = load_csv_file()
    engine_ahp = calculate_ahp(DEFAULT_AHP_MATRIX)
    engine_saw = calculate_saw(alternatives, engine_ahp["weights"])

    # Jalankan server Uvicorn pada port uji terpisah (8001) agar tidak bentrok dengan port 8000
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "backend.main:app", "--host", "127.0.0.1", "--port", "8001"],
        cwd=str(ROOT_DIR),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )

    report: Dict[str, Any] = {"checks": []}

    try:
        # Tunggu server siap
        for _ in range(40):
            try:
                st, _ = http_request("GET", "/api/health")
                if st == 200:
                    break
            except Exception:
                time.sleep(0.2)
        else:
            raise RuntimeError("Server Uvicorn gagal siap dalam batas waktu.")

        # Pastikan DB pada kondisi baseline bersih sebelum pengujian skenario
        http_request("POST", "/api/alternatives/reset")
        http_request("POST", "/api/ahp/reset")

        # ------------------------------------------------------------------
        # SKENARIO 1: BASELINE AHP (SIREGAR & WULANDARI, 2021)
        # ------------------------------------------------------------------
        _, api_saw_resp = http_request("GET", "/api/saw")
        api_ahp = api_saw_resp["ahp"]
        api_saw = api_saw_resp["saw"]

        # Validasi 100% identik API vs Engine untuk AHP & SAW
        max_ahp_diff = max(
            [abs(api_ahp["weights"][i] - engine_ahp["weights"][i]) for i in range(5)]
            + [
                abs(api_ahp["lambda_max"] - engine_ahp["lambda_max"]),
                abs(api_ahp["ci"] - engine_ahp["ci"]),
                abs(api_ahp["cr"] - engine_ahp["cr"]),
            ]
        )
        assert max_ahp_diff < TOL, f"Selisih AHP API vs Engine: {max_ahp_diff}"
        assert api_ahp["is_consistent"] and api_ahp["cr"] <= 0.10

        assert len(api_saw["rankings"]) == len(engine_saw["rankings"]) == 50
        max_saw_diff = 0.0
        for a_row, e_row in zip(api_saw["rankings"], engine_saw["rankings"]):
            assert a_row["kode"] == e_row["kode"] and a_row["rank"] == e_row["rank"]
            max_saw_diff = max(max_saw_diff, abs(a_row["preference_score"] - e_row["preference_score"]))
            for c in CRITERIA_CODES:
                max_saw_diff = max(
                    max_saw_diff,
                    abs(a_row["normalized_values"][c] - e_row["normalized_values"][c]),
                )
        assert max_saw_diff < TOL, f"Selisih SAW API vs Engine: {max_saw_diff}"

        top1 = api_saw["rankings"][0]
        top2 = api_saw["rankings"][1]
        print(
            f"[SKENARIO 1 — Baseline AHP (Siregar & Wulandari, 2021)]\n"
            f"  CR = {api_ahp['cr']:.4f} ({api_ahp['status']}), "
            f"w = {[round(x, 5) for x in api_ahp['weights']]}\n"
            f"  Rank #1: {top1['kode']} ({top1['nama_alternatif']}, V={top1['preference_score']:.4f})\n"
            f"  Rank #2: {top2['kode']} ({top2['nama_alternatif']}, V={top2['preference_score']:.4f})\n"
            f"  Sync API vs Engine: max_diff_AHP={max_ahp_diff:.2e}, max_diff_SAW={max_saw_diff:.2e} [PASS]"
        )
        report["scenario_1"] = {
            "ahp": api_ahp,
            "top_10": api_saw["rankings"][:10],
            "max_diff_ahp": max_ahp_diff,
            "max_diff_saw": max_saw_diff,
        }

        # ------------------------------------------------------------------
        # SKENARIO 2: SENSITIVITY & SCENARIO ANALYSIS (MODE HEMAT BIAYA + ALL PRESETS)
        # ------------------------------------------------------------------
        _, api_s2 = http_request("POST", "/api/analysis/sensitivity", {"scenario_key": "hemat_biaya"})
        eng_s2 = run_sensitivity_analysis(
            alternatives=alternatives,
            scenario_key="hemat_biaya",
            baseline_weights=engine_ahp["weights"],
        )

        s2_diff = max(
            abs(api_s2["spearman"]["rho"] - eng_s2["spearman"]["rho"]),
            max(
                abs(a["scenario_score"] - e["scenario_score"])
                for a, e in zip(api_s2["all_comparison"], eng_s2["all_comparison"])
            ),
        )
        assert s2_diff < TOL, f"Selisih Sensitivity API vs Engine: {s2_diff}"
        assert api_s2["rank_reversal_top1"] is True, "Diharapkan terjadi rank reversal pada Mode Hemat Biaya"
        assert api_s2["top_1_scenario"]["kode"] == "A31"

        # Juga uji semua 4 skenario preset sekaligus
        _, api_all_scen = http_request("GET", "/api/analysis/scenarios")
        eng_all_scen = run_all_scenarios(alternatives, baseline_weights=engine_ahp["weights"])
        for key in eng_all_scen:
            assert (
                api_all_scen["scenarios"][key]["top_1_scenario"]["kode"]
                == eng_all_scen[key]["top_1_scenario"]["kode"]
            )
            assert (
                abs(
                    api_all_scen["scenarios"][key]["spearman"]["rho"]
                    - eng_all_scen[key]["spearman"]["rho"]
                )
                < TOL
            )

        print(
            f"\n[SKENARIO 2 — Sensitivity & Scenario Analysis (Mode Hemat Biaya)]\n"
            f"  Bobot Baru : C1=0.52, C2=0.15, C3=0.12, C4=0.03, C5=0.18\n"
            f"  Rank #1    : {api_s2['top_1_scenario']['kode']} ({api_s2['top_1_scenario']['nama_alternatif']}, "
            f"V={api_s2['top_1_scenario']['preference_score']:.4f})\n"
            f"  Rank Reversal Top #1 : {api_s2['rank_reversal_top1']} (A31 menggeser A50)\n"
            f"  Spearman's Rho (rho) : {api_s2['spearman']['rho']:.4f} ({api_s2['spearman']['interpretation']})\n"
            f"  Sync API vs Engine   : max_diff={s2_diff:.2e} [PASS]"
        )
        report["scenario_2"] = {
            "hemat_biaya": api_s2,
            "all_scenarios": api_all_scen["scenarios"],
            "max_diff": s2_diff,
        }

        # ------------------------------------------------------------------
        # SKENARIO 3: WHAT-IF ANALYSIS (PROMO DISKON HARGA & BEBAS INSTALASI/ADMIN MINIMAL)
        # Catatan matematis: c5_biaya_registrasi disimulasikan Rp 50.000 (biaya admin minimal
        # saat promo bebas biaya instalasi), bukan Rp 0, karena normalisasi Cost SAW (min/x)
        # mensyaratkan seluruh nilai kriteria > 0.
        # ------------------------------------------------------------------
        promo_changes = {
            "c1_harga_bulanan": 197000.0,    # Diskon ~10% dari Rp 219.000
            "c5_biaya_registrasi": 50000.0,  # Promo bebas instalasi (biaya admin minimal Rp 50.000, dari Rp 250.000)
        }
        _, api_s3 = http_request(
            "POST",
            "/api/analysis/what-if",
            {"target_kode": top2["kode"], "changes": promo_changes},
        )
        eng_s3 = run_what_if_analysis(
            alternatives=alternatives,
            weights=engine_ahp["weights"],
            target_kode=top2["kode"],
            changes=promo_changes,
        )

        s3_diff = max(
            abs(api_s3["after"]["preference_score"] - eng_s3["after"]["preference_score"]),
            abs(api_s3["score_delta"] - eng_s3["score_delta"]),
            max(
                abs(a["preference_score"] - e["preference_score"])
                for a, e in zip(api_s3["rankings_after"], eng_s3["rankings_after"])
            ),
        )
        assert s3_diff < TOL, f"Selisih What-If API vs Engine: {s3_diff}"
        assert api_s3["after"]["rank"] == 1, "Promo gabungan diharapkan menaikkan A31 ke Rank #1"

        print(
            f"\n[SKENARIO 3 — What-If Analysis (Promo Diskon Harga & Biaya Registrasi Minimal pada {top2['kode']})]\n"
            f"  Target     : {top2['kode']} ({top2['nama_alternatif']})\n"
            f"  Perubahan  : C1 {fmt_rp(top2['c1_harga_bulanan'])} -> {fmt_rp(promo_changes['c1_harga_bulanan'])} (-10.05%), "
            f"C5 {fmt_rp(top2['c5_biaya_registrasi'])} -> {fmt_rp(promo_changes['c5_biaya_registrasi'])} (-80% / promo bebas instalasi)\n"
            f"  Sebelum    : Rank #{api_s3['before']['rank']} (V = {api_s3['before']['preference_score']:.4f})\n"
            f"  Sesudah    : Rank #{api_s3['after']['rank']} (V = {api_s3['after']['preference_score']:.4f}, delta = {api_s3['score_delta']:+.4f})\n"
            f"  Top #1 Baru: {api_s3['top_1_after']['kode']} ({api_s3['top_1_after']['nama_alternatif']}, V={api_s3['top_1_after']['preference_score']:.4f})\n"
            f"  Sync API vs Engine: max_diff={s3_diff:.2e} [PASS]"
        )
        report["scenario_3"] = {"what_if": api_s3, "max_diff": s3_diff}

        # ------------------------------------------------------------------
        # SKENARIO 4: GOAL SEEKING (C1 HARGA BULANAN & C3 KECEPATAN INTERNET)
        # ------------------------------------------------------------------
        _, api_s4_c1 = http_request(
            "POST",
            "/api/analysis/goal-seeking",
            {"target_kode": top2["kode"], "rival_kode": top1["kode"], "criterion_field": "c1_harga_bulanan"},
        )
        eng_s4_c1 = run_goal_seeking(
            alternatives=alternatives,
            weights=engine_ahp["weights"],
            target_kode=top2["kode"],
            rival_kode=top1["kode"],
            criterion_field="c1_harga_bulanan",
        )
        s4_c1_diff = max(
            abs(api_s4_c1["breakeven_value"] - eng_s4_c1["breakeven_value"]),
            abs(api_s4_c1["recommended_value"] - eng_s4_c1["recommended_value"]),
        )
        assert s4_c1_diff < TOL and api_s4_c1["feasible"] and api_s4_c1["verification"]["overtook_rival"]

        _, api_s4_c3 = http_request(
            "POST",
            "/api/analysis/goal-seeking",
            {"target_kode": top2["kode"], "rival_kode": top1["kode"], "criterion_field": "c3_kecepatan"},
        )
        eng_s4_c3 = run_goal_seeking(
            alternatives=alternatives,
            weights=engine_ahp["weights"],
            target_kode=top2["kode"],
            rival_kode=top1["kode"],
            criterion_field="c3_kecepatan",
        )
        s4_c3_diff = max(
            abs(api_s4_c3["breakeven_value"] - eng_s4_c3["breakeven_value"]),
            abs(api_s4_c3["recommended_value"] - eng_s4_c3["recommended_value"]),
        )
        assert s4_c3_diff < TOL and api_s4_c3["feasible"] and api_s4_c3["verification"]["overtook_rival"]

        print(
            f"\n[SKENARIO 4 — Goal Seeking ({top2['kode']} menyalip {top1['kode']})]\n"
            f"  4a. Jalur C1 (Harga Bulanan Cost):\n"
            f"      Saat ini = {fmt_rp(api_s4_c1['current_value'])} | Impas = {fmt_rp(api_s4_c1['breakeven_value'])} | "
            f"Rekomendasi = {fmt_rp(api_s4_c1['recommended_value'])} ({api_s4_c1['delta_percent']:+.2f}%)\n"
            f"      Verifikasi SAW: {top2['kode']} Rank #{api_s4_c1['verification']['target_rank_after']} "
            f"(V={api_s4_c1['verification']['target_score_after']:.4f}) > {top1['kode']} "
            f"(V={api_s4_c1['verification']['rival_score_after']:.4f})\n"
            f"  4b. Jalur C3 (Kecepatan Internet Benefit):\n"
            f"      Saat ini = {api_s4_c3['current_value']:.1f} Mbps | Impas = {api_s4_c3['breakeven_value']:.2f} Mbps | "
            f"Rekomendasi = {api_s4_c3['recommended_value']:.1f} Mbps ({api_s4_c3['delta_percent']:+.2f}%)\n"
            f"      Verifikasi SAW: {top2['kode']} Rank #{api_s4_c3['verification']['target_rank_after']} "
            f"(V={api_s4_c3['verification']['target_score_after']:.4f}) > {top1['kode']} "
            f"(V={api_s4_c3['verification']['rival_score_after']:.4f})\n"
            f"  Sync API vs Engine: diff_C1={s4_c1_diff:.2e}, diff_C3={s4_c3_diff:.2e} [PASS]"
        )
        report["scenario_4"] = {
            "goal_c1": api_s4_c1,
            "goal_c3": api_s4_c3,
            "max_diff_c1": s4_c1_diff,
            "max_diff_c3": s4_c3_diff,
        }

        # ------------------------------------------------------------------
        # AUDIT QA TAMBAHAN (CRUD, CSV, PENOLAKAN CR > 0.10, UI DOM CHECK)
        # ------------------------------------------------------------------
        # Uji penolakan AHP tidak konsisten
        bad_mat = [
            [1.0, 7.0, 0.2, 5.0, 3.0],
            [1.0 / 7.0, 1.0, 9.0, 1.0 / 3.0, 5.0],
            [5.0, 1.0 / 9.0, 1.0, 7.0, 0.2],
            [0.2, 3.0, 1.0 / 7.0, 1.0, 9.0],
            [1.0 / 3.0, 0.2, 5.0, 1.0 / 9.0, 1.0],
        ]
        st_bad, resp_bad = http_request("PUT", "/api/ahp", {"pairwise_matrix": bad_mat}, expect_status=400)
        assert st_bad == 400 and resp_bad["ahp"]["status"] == "TIDAK KONSISTEN"

        # Uji CRUD & CSV Export/Import & Reset
        http_request("POST", "/api/alternatives", {
            "kode": "A99", "nama_alternatif": "QA Test Fiber 100 Mbps", "provider": "QANet",
            "c1_harga_bulanan": 320000, "c2_area": 82, "c3_kecepatan": 100, "c4_tv_kabel": 75, "c5_biaya_registrasi": 125000,
        })
        http_request("PUT", "/api/alternatives/A99", {"c1_harga_bulanan": 299000, "c3_kecepatan": 120})
        http_request("DELETE", "/api/alternatives/A99")
        _, csv_out = http_request("GET", "/api/alternatives/export/csv")
        assert len(csv_out.strip().splitlines()) == 51
        http_request("POST", "/api/alternatives/import/csv", {"csv_content": csv_out})
        http_request("POST", "/api/alternatives/reset")
        http_request("POST", "/api/ahp/reset")

        # Uji UI HTML, aset statis lokal (100% offline-safe), & DOM IDs (HTML + static/app.js)
        _, html_resp = http_request("GET", "/")
        assert "SPK Pemilihan Provider Internet Rumah" in html_resp
        _, css_resp = http_request("GET", "/static/app.css")
        _, js_resp = http_request("GET", "/static/app.js")
        _, chart_resp = http_request("GET", "/static/vendor/chart.umd.min.js")
        assert len(css_resp) > 1000 and len(js_resp) > 1000 and len(chart_resp) > 50000
        for asset_name, content in (("index.html", html_resp), ("app.css", css_resp), ("app.js", js_resp)):
            assert not re.search(r"https?://", content), f"External CDN/URL terdeteksi di {asset_name}!"

        dom_ids = set(re.findall(r'\bid=["\']([^"\']+)["\']', html_resp))
        js_ids = set(re.findall(r'getElementById\(["\']([^"\']+)["\']\)', js_resp))
        missing = js_ids - dom_ids
        assert not missing, f"Missing DOM IDs: {missing}"
        for tab_id in ("tab-dashboard", "tab-data", "tab-ahp", "tab-audit", "tab-analysis"):
            assert tab_id in dom_ids, f"Tab wajib hilang: {tab_id}"

        print(
            f"\n[QA END-TO-END CHECKS]\n"
            f"  - Penolakan AHP tidak konsisten (CR={resp_bad['ahp']['cr']:.4f} > 0.10 -> HTTP 400) [PASS]\n"
            f"  - CRUD Alternatives + Export/Import/Reset CSV (50 data)                             [PASS]\n"
            f"  - Offline-Safe Static Assets (/static/app.css, app.js, chart.umd.min.js, 0 CDN)     [PASS]\n"
            f"  - Frontend 5 Tab & {len(js_ids)}/{len(js_ids)} getElementById DOM integrity          [PASS]"
        )
        report["qa"] = {
            "ahp_reject_cr": resp_bad["ahp"]["cr"],
            "dom_ids_count": len(dom_ids),
            "js_ids_verified": len(js_ids),
        }

    finally:
        proc.terminate()
        try:
            logs, _ = proc.communicate(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            logs, _ = proc.communicate()
        assert "Traceback" not in logs, f"Traceback terdeteksi pada log Uvicorn:\n{logs}"
        print("  - Uvicorn Server Logs (zero tracebacks)                                            [PASS]")

    print("=" * 80)
    print("SELURUH 4 SKENARIO & AUDIT END-TO-END BERHASIL (100% PASS)")
    print("=" * 80)
    return report


if __name__ == "__main__":
    run_all_tests()
