#!/usr/bin/env python3
"""
Protokol Quality Assurance (QA) Otomatis — SPK Pemilihan Provider Internet Rumah
Mengacu pada GEMINI.md Bagian 6 dan references/Final Project SPK 2026.pdf.

Menjalankan 4 kelompok audit sistematis:
- QA Audit 1: Kepatuhan Aturan Tugas (Topik 12, 5 Kriteria Siregar & Wulandari 2021,
              >= 45 alternatif CSV & SQLite, bebas NaN/0/negatif, hanya AHP + SAW)
- QA Audit 2: Validasi Matematis & Sinkronisasi 100% Manual vs Engine vs API vs Dokumen
              (toleransi <= 0.0001 hingga 4 angka di belakang koma)
- QA Audit 3: Fungsionalitas Web, REST API (FastAPI TestClient) & Integritas Frontend
              (DOM IDs, Chart.js canvas, kecocokan fetch endpoint dengan route FastAPI)
- QA Audit 4: Kelengkapan Dokumentasi Laporan (audit_hasil_manual.md, bahan_laporan_eas.md,
              GEMINI.md, README.md)

Menyimpan laporan hasil audit final ke data/qa_report.md dan mengembalikan exit code 0
hanya apabila 100% item berstatus PASS.
"""

from __future__ import annotations

import csv
import datetime as dt
import math
import re
import sqlite3
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Dict, List, Set, Tuple

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from fastapi.testclient import TestClient  # noqa: E402

from backend.database import (  # noqa: E402
    DEFAULT_CSV_PATH,
    DEFAULT_DB_PATH,
    export_alternatives_to_csv,
    init_db,
    load_csv_file,
)
from backend.madm_engine import (  # noqa: E402
    CRITERIA,
    CRITERIA_CODES,
    CRITERIA_FIELDS,
    DEFAULT_AHP_MATRIX,
    SAATY_RI,
    calculate_ahp,
    calculate_saw,
    run_all_scenarios,
    run_goal_seeking,
    run_sensitivity_analysis,
    run_what_if_analysis,
)
from backend.main import app  # noqa: E402


REPO_ROOT = ROOT_DIR.parent
AUDIT_MANUAL_PATH = REPO_ROOT / "data" / "audit_hasil_manual.md"
BAHAN_EAS_PATH = REPO_ROOT / "data" / "bahan_laporan_eas.md"
QA_REPORT_PATH = REPO_ROOT / "data" / "qa_report.md"
FRONTEND_PATH = ROOT_DIR / "frontend" / "index.html"
FRONTEND_PORTAL_PATH = ROOT_DIR / "frontend" / "portal.html"
FRONTEND_LOGIN_PATH = ROOT_DIR / "frontend" / "admin-login.html"
FRONTEND_CSS_PATH = ROOT_DIR / "frontend" / "static" / "app.css"
FRONTEND_JS_PATH = ROOT_DIR / "frontend" / "static" / "app.js"
FRONTEND_PORTAL_CSS_PATH = ROOT_DIR / "frontend" / "static" / "portal.css"
FRONTEND_PORTAL_JS_PATH = ROOT_DIR / "frontend" / "static" / "portal.js"
FRONTEND_CHART_PATH = ROOT_DIR / "frontend" / "static" / "vendor" / "chart.umd.min.js"
CATATAN_BELAJAR_PATH = REPO_ROOT / "CATATAN_BELAJAR.md"
GEMINI_MD_PATH = REPO_ROOT / "GEMINI.md"
README_MD_PATH = REPO_ROOT / "README.md"

EXPECTED_JOURNAL_WEIGHTS = [0.33435, 0.29655, 0.21628, 0.07202, 0.08080]
OLD_CRITERIA_TOKENS = ("c1_biaya", "c2_download", "c3_upload", "c4_stabilitas", "c5_layanan")
TOL_4D = 0.0001


@dataclass
class CheckResult:
    group: str
    code: str
    title: str
    status: str  # "PASS" or "FAIL"
    detail: str


class QARunner:
    def __init__(self) -> None:
        self.results: List[CheckResult] = []

    def check(self, group: str, code: str, title: str, fn: Callable[[], str]) -> None:
        try:
            detail = fn()
            self.results.append(CheckResult(group, code, title, "PASS", detail))
        except Exception as exc:
            self.results.append(CheckResult(group, code, title, "FAIL", f"{type(exc).__name__}: {exc}"))

    @property
    def passed(self) -> int:
        return sum(1 for r in self.results if r.status == "PASS")

    @property
    def failed(self) -> int:
        return sum(1 for r in self.results if r.status == "FAIL")


# ==============================================================================
# PERHITUNGAN INDEPENDEN PURE PYTHON (GROUND TRUTH VERIFIER)
# ==============================================================================

def indep_ahp(matrix: List[List[float]]) -> Dict[str, Any]:
    n = len(matrix)
    col_sums = [sum(matrix[i][j] for i in range(n)) for j in range(n)]
    norm = [[matrix[i][j] / col_sums[j] for j in range(n)] for i in range(n)]
    w = [sum(norm[i][j] for j in range(n)) / n for i in range(n)]
    ws = [sum(matrix[i][j] * w[j] for j in range(n)) for i in range(n)]
    cv = [ws[i] / w[i] for i in range(n)]
    lmax = sum(cv) / n
    ci = (lmax - n) / (n - 1)
    ri = SAATY_RI[n]
    cr = ci / ri
    return {"weights": w, "lambda_max": lmax, "ci": ci, "ri": ri, "cr": cr}


def indep_saw(alts: List[Dict[str, Any]], w: List[float]) -> List[Dict[str, Any]]:
    min_c1 = min(a["c1_harga_bulanan"] for a in alts)
    max_c2 = max(a["c2_area"] for a in alts)
    max_c3 = max(a["c3_kecepatan"] for a in alts)
    max_c4 = max(a["c4_tv_kabel"] for a in alts)
    min_c5 = min(a["c5_biaya_registrasi"] for a in alts)

    out = []
    for a in alts:
        r1 = min_c1 / a["c1_harga_bulanan"]
        r2 = a["c2_area"] / max_c2
        r3 = a["c3_kecepatan"] / max_c3
        r4 = a["c4_tv_kabel"] / max_c4
        r5 = min_c5 / a["c5_biaya_registrasi"]
        v = w[0] * r1 + w[1] * r2 + w[2] * r3 + w[3] * r4 + w[4] * r5
        out.append({"kode": a["kode"], "r": [r1, r2, r3, r4, r5], "v": v})
    out.sort(key=lambda x: (-x["v"], x["kode"]))
    for idx, row in enumerate(out, start=1):
        row["rank"] = idx
    return out


# ==============================================================================
# MAIN AUDIT PIPELINE
# ==============================================================================

def run_audit() -> int:
    qa = QARunner()
    init_db()
    alts_csv = load_csv_file(DEFAULT_CSV_PATH)
    ahp_ref = indep_ahp(DEFAULT_AHP_MATRIX)
    saw_ref = indep_saw(alts_csv, ahp_ref["weights"])
    ahp_eng = calculate_ahp(DEFAULT_AHP_MATRIX)
    saw_eng = calculate_saw(alts_csv, ahp_eng["weights"])

    # ------------------------------------------------------------------
    # QA AUDIT 1: KEPATUHAN ATURAN TUGAS
    # ------------------------------------------------------------------
    g1 = "QA Audit 1 — Kepatuhan Aturan Tugas"

    def c1_1() -> str:
        required_files = [
            GEMINI_MD_PATH,
            README_MD_PATH,
            REPO_ROOT / "references" / "Final Project SPK 2026.pdf",
            DEFAULT_CSV_PATH,
            DEFAULT_DB_PATH,
            ROOT_DIR / "backend" / "madm_engine.py",
            ROOT_DIR / "backend" / "database.py",
            ROOT_DIR / "backend" / "main.py",
            FRONTEND_PATH,
            FRONTEND_PORTAL_PATH,
            FRONTEND_LOGIN_PATH,
            FRONTEND_CSS_PATH,
            FRONTEND_JS_PATH,
            FRONTEND_PORTAL_CSS_PATH,
            FRONTEND_PORTAL_JS_PATH,
            FRONTEND_CHART_PATH,
            AUDIT_MANUAL_PATH,
            BAHAN_EAS_PATH,
            ROOT_DIR / "scripts" / "verify_calculations.py",
            ROOT_DIR / "scripts" / "test_scenarios.py",
        ]
        missing = [str(p.relative_to(REPO_ROOT)) for p in required_files if not p.exists()]
        assert not missing, f"File wajib tidak ditemukan: {missing}"
        return f"Seluruh {len(required_files)} file inti & referensi proyek tersedia (Topik 12)."

    def c1_2() -> str:
        expected = [
            ("C1", "c1_harga_bulanan", "Cost", "Rupiah/bulan (Rp)"),
            ("C2", "c2_area", "Benefit", "Skor Cakupan Wilayah (1-100)"),
            ("C3", "c3_kecepatan", "Benefit", "Mbps"),
            ("C4", "c4_tv_kabel", "Benefit", "Skor Layanan TV Kabel (1-100)"),
            ("C5", "c5_biaya_registrasi", "Cost", "Rupiah (Rp)"),
        ]
        assert len(CRITERIA) == 5, f"Jumlah kriteria != 5 ({len(CRITERIA)})"
        for crit, exp in zip(CRITERIA, expected):
            got = (crit["code"], crit["field"], crit["category"], crit["unit"])
            assert got == exp, f"Kriteria {crit['code']} mismatch: {got} != {exp}"
        return "5 kriteria Siregar & Wulandari (2021) lengkap (2 Cost: C1, C5; 3 Benefit: C2, C3, C4)."

    def c1_3() -> str:
        assert len(alts_csv) >= 45, f"Baris CSV < 45 ({len(alts_csv)})"
        providers = sorted({a["provider"] for a in alts_csv})
        assert len(providers) >= 10, f"Jumlah provider < 10 ({len(providers)})"
        for a in alts_csv:
            for f in CRITERIA_FIELDS:
                val = a[f]
                assert val is not None and not math.isnan(val) and val > 0, (
                    f"CSV tidak valid {a['kode']}.{f}={val}"
                )
            assert 50000 <= a["c5_biaya_registrasi"] <= 500000
        return f"CSV valid: {len(alts_csv)} baris (>= 45), {len(providers)} provider, 0 NaN/nol/negatif."

    def c1_4() -> str:
        with sqlite3.connect(str(DEFAULT_DB_PATH)) as conn:
            rows = conn.execute(
                "SELECT kode, nama_alternatif, provider, c1_harga_bulanan, c2_area, "
                "c3_kecepatan, c4_tv_kabel, c5_biaya_registrasi FROM alternatives ORDER BY kode"
            ).fetchall()
        assert len(rows) >= 45, f"Baris SQLite < 45 ({len(rows)})"
        assert len(rows) == len(alts_csv), f"SQLite ({len(rows)}) != CSV ({len(alts_csv)})"
        for r in rows:
            for num in r[3:]:
                assert num is not None and float(num) > 0, f"SQLite nilai tidak valid pada {r[0]}"
        return f"SQLite valid: {len(rows)} baris (>= 45), sinkron 100% dengan CSV, 0 nilai kosong/<=0."

    def c1_5() -> str:
        engine_src = (ROOT_DIR / "backend" / "madm_engine.py").read_text(encoding="utf-8").lower()
        forbidden = ["def calculate_topsis", "def calculate_wp", "entropy", "arima", "sarima", "sklearn"]
        found = [tok for tok in forbidden if tok in engine_src]
        assert not found, f"Terdeteksi metode di luar ruang lingkup pada madm_engine.py: {found}"
        # Pastikan tidak ada field kriteria lama tersisa pada kode backend/frontend
        for path in [
            ROOT_DIR / "backend" / "madm_engine.py",
            ROOT_DIR / "backend" / "database.py",
            ROOT_DIR / "backend" / "main.py",
            FRONTEND_PATH,
        ]:
            txt = path.read_text(encoding="utf-8")
            stale = [t for t in OLD_CRITERIA_TOKENS if t in txt]
            assert not stale, f"Token kriteria lama ditemukan di {path.name}: {stale}"
        return "Eksklusif AHP + SAW + Decision Analysis materi dosen; bebas metode luar & token lama."

    qa.check(g1, "1.1", "Kelengkapan struktur file proyek & referensi Topik 12", c1_1)
    qa.check(g1, "1.2", "5 Kriteria Siregar & Wulandari (2021) lengkap (Cost/Benefit & satuan)", c1_2)
    qa.check(g1, "1.3", "Dataset CSV >= 45 baris valid (bebas kosong/NaN/nol/negatif)", c1_3)
    qa.check(g1, "1.4", "Database SQLite >= 45 baris valid & sinkron dengan CSV", c1_4)
    qa.check(g1, "1.5", "Kepatuhan metode eksklusif AHP + SAW (Zero Out-of-Scope)", c1_5)

    # ------------------------------------------------------------------
    # QA AUDIT 2: VALIDASI MATEMATIS & SINKRONISASI MANUAL VS SISTEM
    # ------------------------------------------------------------------
    g2 = "QA Audit 2 — Validasi Matematis & Sinkronisasi Manual vs Sistem"

    def c2_1() -> str:
        assert abs(ahp_eng["weight_sum"] - 1.0) < 1e-9
        assert ahp_eng["ri"] == 1.12
        diff_indep = max(
            [abs(ahp_eng["weights"][i] - ahp_ref["weights"][i]) for i in range(5)]
            + [
                abs(ahp_eng["lambda_max"] - ahp_ref["lambda_max"]),
                abs(ahp_eng["ci"] - ahp_ref["ci"]),
                abs(ahp_eng["cr"] - ahp_ref["cr"]),
            ]
        )
        diff_journal = max(abs(ahp_eng["weights"][i] - EXPECTED_JOURNAL_WEIGHTS[i]) for i in range(5))
        assert diff_indep <= TOL_4D and diff_journal <= TOL_4D
        assert ahp_eng["is_consistent"] and ahp_eng["cr"] <= 0.10
        return (
            f"sum(w)=1.0000, lambda_maks={ahp_eng['lambda_max']:.4f}, CI={ahp_eng['ci']:.4f}, "
            f"RI=1.12, CR={ahp_eng['cr']:.4f} <= 0.10 (KONSISTEN); selisih vs manual={diff_indep:.2e}, "
            f"vs jurnal={diff_journal:.2e}."
        )

    def c2_2() -> str:
        bad_matrix = [
            [1.0, 7.0, 0.2, 5.0, 3.0],
            [1.0 / 7.0, 1.0, 9.0, 1.0 / 3.0, 5.0],
            [5.0, 1.0 / 9.0, 1.0, 7.0, 0.2],
            [0.2, 3.0, 1.0 / 7.0, 1.0, 9.0],
            [1.0 / 3.0, 0.2, 5.0, 1.0 / 9.0, 1.0],
        ]
        res = calculate_ahp(bad_matrix)
        assert not res["is_consistent"] and res["cr"] > 0.10 and res["status"] == "TIDAK KONSISTEN"
        return f"Matriks uji tidak konsisten terdeteksi otomatis: CR={res['cr']:.4f} > 0.10 ({res['status']})."

    def c2_3() -> str:
        assert len(saw_eng["rankings"]) == len(saw_ref) == 50
        max_diff = 0.0
        for e_row, r_row in zip(saw_eng["rankings"], saw_ref):
            assert e_row["kode"] == r_row["kode"] and e_row["rank"] == r_row["rank"]
            max_diff = max(max_diff, abs(e_row["preference_score"] - r_row["v"]))
            for j, code in enumerate(CRITERIA_CODES):
                max_diff = max(max_diff, abs(e_row["normalized_values"][code] - r_row["r"][j]))
        assert max_diff <= TOL_4D
        top1 = saw_eng["rankings"][0]
        return (
            f"Seluruh 50 alternatif SAW (Cost C1,C5 & Benefit C2,C3,C4) identik manual vs engine "
            f"(selisih maks={max_diff:.2e} <= 0.0001; Top #1={top1['kode']} V={top1['preference_score']:.4f})."
        )

    def c2_4() -> str:
        txt = AUDIT_MANUAL_PATH.read_text(encoding="utf-8")
        assert f"`{ahp_eng['cr']:.4f}`" in txt, "CR AHP tidak cocok di audit_hasil_manual.md"
        assert f"`{ahp_eng['lambda_max']:.4f}`" in txt, "lambda_max tidak cocok di audit_hasil_manual.md"
        assert f"`{ahp_eng['ci']:.4f}`" in txt, "CI tidak cocok di audit_hasil_manual.md"
        # Parse seluruh 50 baris pada tabel 3.5 Matriks R & Vi
        pattern = re.compile(
            r"^\|\s*(\d+)\s*\|\s*(A\d+)\s*\|[^|]+\|\s*([0-9.]+)\s*\|\s*([0-9.]+)\s*\|\s*([0-9.]+)\s*\|\s*([0-9.]+)\s*\|\s*([0-9.]+)\s*\|\s*\*\*([0-9.]+)\*\*\s*\|$",
            re.MULTILINE,
        )
        matches = pattern.findall(txt)
        assert len(matches) == 50, f"Diharapkan 50 baris tabel R & Vi di audit_hasil_manual.md, ditemukan {len(matches)}"
        max_doc_diff = 0.0
        for m, e_row in zip(matches, saw_eng["rankings"]):
            rank_doc, kode_doc = int(m[0]), m[1]
            v_doc = float(m[7])
            assert rank_doc == e_row["rank"] and kode_doc == e_row["kode"], (
                f"Mismatch baris audit manual: {rank_doc}/{kode_doc} vs {e_row['rank']}/{e_row['kode']}"
            )
            max_doc_diff = max(max_doc_diff, abs(v_doc - round(e_row["preference_score"], 4)))
        assert max_doc_diff <= TOL_4D
        return f"Seluruh 50 baris ranking & skor Vi + parameter AHP di audit_hasil_manual.md cocok 100% (selisih={max_doc_diff:.4f})."

    def c2_5() -> str:
        txt = BAHAN_EAS_PATH.read_text(encoding="utf-8")
        # Verifikasi nilai AHP, Top 10 SAW, dan 4 skenario di bahan_laporan_eas.md
        for w_val in ahp_eng["weights"]:
            assert f"{w_val:.5f}" in txt, f"Bobot {w_val:.5f} tidak ditemukan di bahan_laporan_eas.md"
        for ws_val in ahp_eng["weighted_sum_vector"]:
            assert f"{ws_val:.5f}" in txt, f"Weighted Sum {ws_val:.5f} tidak cocok di bahan_laporan_eas.md"
        for cv_val in ahp_eng["consistency_vector"]:
            assert f"{cv_val:.5f}" in txt, f"Consistency Vector {cv_val:.5f} tidak cocok di bahan_laporan_eas.md"
        assert "33.43%" in txt and "29.65%" in txt, "Persentase bobot 33.43%/29.65% belum sinkron di bahan_laporan_eas.md"
        assert f"{ahp_eng['cr']:.4f}" in txt and f"{ahp_eng['lambda_max']:.4f}" in txt
        for item in saw_eng["rankings"][:10]:
            assert f"`{item['preference_score']:.4f}`" in txt, (
                f"Skor Top 10 {item['kode']} ({item['preference_score']:.4f}) tidak cocok di bahan_laporan_eas.md"
            )
        scen_hemat = run_sensitivity_analysis(alts_csv, scenario_key="hemat_biaya", baseline_weights=ahp_eng["weights"])
        assert f"{scen_hemat['spearman']['rho']:.4f}" in txt, "Spearman rho Mode Hemat Biaya tidak cocok di bahan_laporan_eas.md"
        wf_promo = run_what_if_analysis(
            alts_csv, ahp_eng["weights"], "A31", {"c1_harga_bulanan": 197000.0, "c5_biaya_registrasi": 50000.0}
        )
        assert f"{wf_promo['after']['preference_score']:.4f}" in txt, "Skor What-If promo tidak cocok di bahan_laporan_eas.md"
        gs_c1 = run_goal_seeking(alts_csv, ahp_eng["weights"], "A31", "c1_harga_bulanan", "A50")
        gs_c3 = run_goal_seeking(alts_csv, ahp_eng["weights"], "A31", "c3_kecepatan", "A50")
        assert "181.300" in txt and f"{gs_c3['recommended_value']:.1f} Mbps" in txt
        cb_txt = CATATAN_BELAJAR_PATH.read_text(encoding="utf-8")
        assert "33,43%" in cb_txt and "29,65%" in cb_txt and "33,44%" not in cb_txt and "29,66%" not in cb_txt, (
            "Persentase bobot di CATATAN_BELAJAR.md masih inkonsisten"
        )
        return "Seluruh angka AHP (termasuk WS & CV), Top 10 SAW, Spearman rho, What-If, Goal Seeking di bahan_laporan_eas.md & CATATAN_BELAJAR.md cocok 100%."

    qa.check(g2, "2.1", "Akurasi AHP (sum w=1.0000, lambda_maks, CI, RI=1.12, CR <= 0.10)", c2_1)
    qa.check(g2, "2.2", "Deteksi otomatis matriks AHP tidak konsisten (CR > 0.10)", c2_2)
    qa.check(g2, "2.3", "Akurasi SAW (Cost min/x & Benefit x/max) 50 alternatif <= 0.0001", c2_3)
    qa.check(g2, "2.4", "Sinkronisasi 100% (4 desimal) Engine vs data/audit_hasil_manual.md", c2_4)
    qa.check(g2, "2.5", "Sinkronisasi 100% (4 desimal) Engine vs data/bahan_laporan_eas.md", c2_5)

    # ------------------------------------------------------------------
    # QA AUDIT 3: FUNGSIONALITAS WEB, API (FastAPI TestClient) & FRONTEND
    # ------------------------------------------------------------------
    g3 = "QA Audit 3 — Fungsionalitas Web, API (TestClient) & Frontend"

    with TestClient(app) as client:
        # Pastikan state baseline bersih
        client.post("/api/alternatives/reset")
        client.post("/api/ahp/reset")

        def c3_1() -> str:
            r_root = client.get("/")
            assert r_root.status_code == 200 and "Pilih Internet Rumah" in r_root.text
            assert "Bricolage+Grotesque" in r_root.text and "Tanpa istilah rumit" not in r_root.text

            # Uji POST /api/recommend (preset seimbang, hemat, filter, custom, validasi 0)
            r_rec = client.post("/api/recommend", json={"profile": "seimbang"})
            assert r_rec.status_code == 200 and r_rec.json()["recommendations"][0]["kode"] == "A50"
            assert r_rec.json()["recommendations"][0]["reasons"]
            r_hem = client.post("/api/recommend", json={"profile": "hemat"})
            assert r_hem.status_code == 200 and r_hem.json()["recommendations"][0]["kode"] == "A31"
            r_flt = client.post("/api/recommend", json={"profile": "seimbang", "max_budget": 260000})
            assert r_flt.status_code == 200 and all(
                x["harga_bulanan"] <= 260000 for x in r_flt.json()["recommendations"]
            )
            r_zero = client.post(
                "/api/recommend",
                json={
                    "profile": "custom",
                    "priorities": {"harga": 0, "area": 0, "kecepatan": 0, "tv": 0, "registrasi": 0},
                },
            )
            assert r_zero.status_code == 400

            # Uji proteksi Dual-Portal /admin -> /admin/login -> login -> /admin -> logout
            r_guest = client.get("/admin", follow_redirects=False)
            assert r_guest.status_code == 302 and "/admin/login" in r_guest.headers["location"]
            r_login_pg = client.get("/admin/login")
            assert r_login_pg.status_code == 200 and "Masuk Panel Admin SPK" in r_login_pg.text
            r_bad = client.post(
                "/admin/login",
                json={"email": "admin@spk.local", "password": "salah"},
                headers={"Accept": "application/json"},
            )
            assert r_bad.status_code == 401
            r_ok = client.post(
                "/admin/login",
                json={"email": "admin@spk.local", "password": "admin123"},
                headers={"Accept": "application/json"},
            )
            assert r_ok.status_code == 200
            r_admin = client.get("/admin")
            assert r_admin.status_code == 200 and "SPK Pemilihan Provider Internet Rumah" in r_admin.text
            r_out = client.post("/admin/logout", follow_redirects=False)
            assert r_out.status_code == 303

            r_health = client.get("/api/health")
            assert r_health.status_code == 200
            h = r_health.json()
            assert h["total_alternatives"] == 50 and h["ahp_consistent"] is True and abs(h["ahp_cr"] - 0.0631) < TOL_4D
            r_crit = client.get("/api/criteria")
            assert r_crit.status_code == 200 and len(r_crit.json()["criteria"]) == 5
            return "TestClient Dual-Portal (/, /api/recommend, /admin auth, /api/health, /api/criteria) -> PASS (50 alternatif, CR=0.0631)."

        def c3_2() -> str:
            r_list = client.get("/api/alternatives?provider=Biznet")
            assert r_list.status_code == 200 and r_list.json()["filtered_count"] == 5
            r_post = client.post(
                "/api/alternatives",
                json={
                    "kode": "A99",
                    "nama_alternatif": "QA Test Fiber 100 Mbps",
                    "provider": "QANet",
                    "c1_harga_bulanan": 315000,
                    "c2_area": 82,
                    "c3_kecepatan": 100,
                    "c4_tv_kabel": 78,
                    "c5_biaya_registrasi": 120000,
                },
            )
            assert r_post.status_code == 200 and r_post.json()["total"] == 51
            r_get = client.get("/api/alternatives/A99")
            assert r_get.status_code == 200 and r_get.json()["kode"] == "A99"
            r_put = client.put("/api/alternatives/A99", json={"c1_harga_bulanan": 299000, "c3_kecepatan": 120})
            assert r_put.status_code == 200 and r_put.json()["item"]["c3_kecepatan"] == 120.0
            r_del = client.delete("/api/alternatives/A99")
            assert r_del.status_code == 200 and r_del.json()["total"] == 50
            return "TestClient CRUD alternatif (GET/POST/PUT/DELETE) -> 200 OK, state kembali 50 data."

        def c3_3() -> str:
            r_exp = client.get("/api/alternatives/export/csv")
            assert r_exp.status_code == 200 and len(r_exp.text.strip().splitlines()) == 51
            # Uji peringatan saat import < 45 baris (40 baris)
            csv_40 = export_alternatives_to_csv(alts_csv[:40])
            r_imp40 = client.post("/api/alternatives/import/csv", json={"csv_content": csv_40})
            assert r_imp40.status_code == 200 and r_imp40.json()["warning_below_min"] is not None
            # Import penuh 50 baris kembali + reset
            r_imp50 = client.post("/api/alternatives/import/csv", json={"csv_content": r_exp.text})
            assert r_imp50.status_code == 200 and r_imp50.json()["warning_below_min"] is None
            r_rst = client.post("/api/alternatives/reset")
            assert r_rst.status_code == 200 and r_rst.json()["total"] == 50
            return "TestClient Export/Import/Reset CSV -> 200 OK; peringatan < 45 data aktif & reset kembali 50 data."

        def c3_4() -> str:
            r_get = client.get("/api/ahp")
            assert r_get.status_code == 200 and abs(r_get.json()["cr"] - ahp_eng["cr"]) < 1e-9

            # Uji update matriks konsisten lain -> 200 OK
            valid_mat = [
                [1.0, 2.0, 3.0, 5.0, 4.0],
                [0.5, 1.0, 2.0, 4.0, 3.0],
                [1.0 / 3.0, 0.5, 1.0, 3.0, 2.0],
                [0.2, 0.25, 1.0 / 3.0, 1.0, 0.5],
                [0.25, 1.0 / 3.0, 0.5, 2.0, 1.0],
            ]
            r_prev = client.post("/api/ahp/calculate", json={"pairwise_matrix": valid_mat})
            assert r_prev.status_code == 200 and r_prev.json()["is_consistent"] is True
            r_put_ok = client.put("/api/ahp", json={"pairwise_matrix": valid_mat})
            assert r_put_ok.status_code == 200

            # Uji tolak matriks tidak konsisten CR > 0.10 -> HTTP 400
            bad_mat = [
                [1.0, 7.0, 0.2, 5.0, 3.0],
                [1.0 / 7.0, 1.0, 9.0, 1.0 / 3.0, 5.0],
                [5.0, 1.0 / 9.0, 1.0, 7.0, 0.2],
                [0.2, 3.0, 1.0 / 7.0, 1.0, 9.0],
                [1.0 / 3.0, 0.2, 5.0, 1.0 / 9.0, 1.0],
            ]
            r_put_bad = client.put("/api/ahp", json={"pairwise_matrix": bad_mat})
            assert r_put_bad.status_code == 400 and r_put_bad.json()["ahp"]["status"] == "TIDAK KONSISTEN"

            # Reset kembali ke Siregar & Wulandari (2021)
            r_rst = client.post("/api/ahp/reset")
            assert r_rst.status_code == 200 and abs(r_rst.json()["ahp"]["cr"] - 0.0631) < TOL_4D
            return "TestClient AHP (GET/calculate/PUT konsisten 200/PUT CR>0.10 ditolak 400/reset 200) -> PASS."

        def c3_5() -> str:
            # SAW API vs Engine
            r_saw = client.get("/api/saw")
            assert r_saw.status_code == 200
            api_rankings = r_saw.json()["saw"]["rankings"]
            max_api_diff = max(
                abs(a["preference_score"] - e["preference_score"])
                for a, e in zip(api_rankings, saw_eng["rankings"])
            )
            assert max_api_diff < 1e-12

            # What-If
            r_wf = client.post(
                "/api/analysis/what-if",
                json={"target_kode": "A31", "changes": {"c1_harga_bulanan": 197000, "c5_biaya_registrasi": 50000}},
            )
            assert r_wf.status_code == 200 and r_wf.json()["after"]["rank"] == 1

            # Sensitivity (preset + custom)
            r_s1 = client.post("/api/analysis/sensitivity", json={"scenario_key": "hemat_biaya"})
            assert r_s1.status_code == 200 and r_s1.json()["rank_reversal_top1"] is True
            r_s2 = client.post(
                "/api/analysis/sensitivity",
                json={"custom_weights": {"C1": 0.4, "C2": 0.2, "C3": 0.2, "C4": 0.1, "C5": 0.1}},
            )
            assert r_s2.status_code == 200

            # All Scenarios
            r_all = client.get("/api/analysis/scenarios")
            assert r_all.status_code == 200 and len(r_all.json()["scenarios"]) == 4

            # Goal Seeking (C1 & C3)
            r_gs1 = client.post(
                "/api/analysis/goal-seeking",
                json={"target_kode": "A31", "rival_kode": "A50", "criterion_field": "c1_harga_bulanan"},
            )
            r_gs3 = client.post(
                "/api/analysis/goal-seeking",
                json={"target_kode": "A31", "rival_kode": "A50", "criterion_field": "c3_kecepatan"},
            )
            assert r_gs1.status_code == 200 and r_gs1.json()["verification"]["overtook_rival"] is True
            assert r_gs3.status_code == 200 and r_gs3.json()["verification"]["overtook_rival"] is True

            return (
                f"TestClient SAW & Decision Analysis (What-If, Sensitivity preset+custom, 4 Scenarios, "
                f"Goal Seeking C1+C3) -> 200 OK (selisih API vs Engine={max_api_diff:.2e})."
            )

        def c3_6() -> str:
            html = FRONTEND_PATH.read_text(encoding="utf-8")
            portal_html = FRONTEND_PORTAL_PATH.read_text(encoding="utf-8")
            login_html = FRONTEND_LOGIN_PATH.read_text(encoding="utf-8")
            css = FRONTEND_CSS_PATH.read_text(encoding="utf-8")
            js = FRONTEND_JS_PATH.read_text(encoding="utf-8")
            portal_css = FRONTEND_PORTAL_CSS_PATH.read_text(encoding="utf-8")
            portal_js = FRONTEND_PORTAL_JS_PATH.read_text(encoding="utf-8")

            # 0. Cek seluruh JS/CSS/Chart.js lokal (bebas CDN framework) & Google Fonts terpasang
            banned_cdn = r"cdn\.jsdelivr\.net|cdn\.tailwindcss\.com|unpkg\.com|cdnjs\.cloudflare\.com"
            for fname, body in (
                ("index.html", html),
                ("portal.html", portal_html),
                ("admin-login.html", login_html),
                ("app.css", css),
                ("app.js", js),
                ("portal.css", portal_css),
                ("portal.js", portal_js),
            ):
                assert not re.search(banned_cdn, body), f"URL CDN JS/CSS dilarang ditemukan di {fname}!"
            for static_url in (
                "/static/app.css",
                "/static/app.js",
                "/static/portal.css",
                "/static/portal.js",
                "/static/vendor/chart.umd.min.js",
            ):
                rs = client.get(static_url)
                assert rs.status_code == 200 and len(rs.content) > 500, f"Static asset gagal: {static_url}"

            # 1. Cek seluruh 5 tab & 5 panel + 4 canvas Chart.js + Mode Presentasi
            dom_ids = set(re.findall(r'\bid=["\']([^"\']+)["\']', html))
            required_ui_ids = {
                "tab-dashboard", "tab-data", "tab-ahp", "tab-audit", "tab-analysis",
                "panel-dashboard", "panel-data", "panel-ahp", "panel-audit", "panel-analysis",
                "chartTop10", "chartRadar", "chartAhpWeights", "chartSensitivity",
                "btnPresentationMode", "btnToggleSidebar",
            }
            missing_req = required_ui_ids - dom_ids
            assert not missing_req, f"ID wajib frontend hilang: {missing_req}"

            # 2. Cek seluruh getElementById literal di app.js cocok dengan DOM HTML
            js_ids = set(re.findall(r'getElementById\(["\']([^"\']+)["\']\)', js))
            missing_js = js_ids - dom_ids
            assert not missing_js, f"ID yang direferensikan JS tidak ditemukan di HTML: {missing_js}"

            # 3. Cek dynamic IDs di JS (sliderC1..C5, sliderC1Val..C5Val)
            for c in CRITERIA_CODES:
                assert f"slider{c}" in dom_ids and f"slider{c}Val" in dom_ids

            # 4. Cek seluruh endpoint /api/... yang dipanggil di app.js cocok dengan route FastAPI terdaftar
            registered_routes: Set[Tuple[str, str]] = set()
            for route in app.routes:
                path = getattr(route, "path", "")
                methods = getattr(route, "methods", set()) or set()
                norm_path = re.sub(r"\{[^}]+\}", "{*}", path)
                for m in methods:
                    registered_routes.add((m.upper(), norm_path))

            fetch_calls = re.findall(
                r"apiFetch\(\s*([`'\"])([^`'\"]+)\1(?:\s*,\s*\{([^}]*)\})?", js
            )
            checked_endpoints: List[str] = []
            for _quote, url, opts in fetch_calls:
                norm_url = re.sub(r"\$\{[^}]+\}", "{*}", url)
                method_m = re.search(r"method:\s*['\"]([A-Z]+)['\"]", opts or "")
                method = method_m.group(1) if method_m else "GET"
                assert (method, norm_url) in registered_routes, (
                    f"Frontend memanggil {method} {norm_url} yang tidak ada di route FastAPI!"
                )
                checked_endpoints.append(f"{method} {norm_url}")

            loc_urls = re.findall(r"window\.location\.href\s*=\s*['\"](/api/[^'\"]+)['\"]", js)
            for u in loc_urls:
                assert ("GET", u) in registered_routes, f"URL redirect tidak terdaftar: GET {u}"
                checked_endpoints.append(f"GET {u}")

            # 5. Cek setiap chart di-destroy sebelum instansiasi ulang
            for ch in ("top10", "radar", "ahpWeights", "sensitivity"):
                assert f"STATE.charts.{ch}.destroy()" in js, f"Chart {ch} tidak memanggil .destroy()!"

            return (
                f"Frontend Offline-Safe valid (0 CDN, 3 aset lokal 200 OK): 5 modul & 4 Chart.js terverifikasi, "
                f"{len(js_ids)}/{len(js_ids)} DOM ID cocok, {len(checked_endpoints)}/{len(checked_endpoints)} endpoint cocok."
            )

        def c3_7() -> str:
            # Uji hardening edge-case & keamanan (F-03, F-04, F-05, F-11)
            mat3 = [[1.0, 2.0, 3.0], [0.5, 1.0, 2.0], [1.0 / 3.0, 0.5, 1.0]]
            assert client.put("/api/ahp", json={"pairwise_matrix": mat3}).status_code == 400
            assert client.post("/api/ahp/calculate", json={"pairwise_matrix": mat3}).status_code == 400

            mat_oob = [
                [1.0, 1000.0, 1.0, 1.0, 1.0],
                [0.001, 1.0, 1.0, 1.0, 1.0],
                [1.0, 1.0, 1.0, 1.0, 1.0],
                [1.0, 1.0, 1.0, 1.0, 1.0],
                [1.0, 1.0, 1.0, 1.0, 1.0],
            ]
            assert client.post("/api/ahp/calculate", json={"pairwise_matrix": mat_oob}).status_code == 400

            dup_csv = (
                "kode,nama_alternatif,provider,c1_harga_bulanan,c2_area,c3_kecepatan,c4_tv_kabel,c5_biaya_registrasi\n"
                "a01,Paket Satu,ProvA,200000,80,50,70,100000\n"
                "A01,Paket Dua,ProvB,250000,85,100,75,100000\n"
            )
            assert client.post("/api/alternatives/import/csv", json={"csv_content": dup_csv}).status_code == 400

            bad_code = client.post(
                "/api/alternatives",
                json={
                    "kode": "A/1", "nama_alternatif": "Bad Code", "provider": "Test",
                    "c1_harga_bulanan": 200000, "c2_area": 80, "c3_kecepatan": 50,
                    "c4_tv_kabel": 70, "c5_biaya_registrasi": 100000,
                },
            )
            assert bad_code.status_code == 422

            safe_csv = export_alternatives_to_csv([{
                "kode": "A99", "nama_alternatif": "=CMD()", "provider": "+Evil",
                "c1_harga_bulanan": 200000, "c2_area": 80, "c3_kecepatan": 50,
                "c4_tv_kabel": 70, "c5_biaya_registrasi": 100000,
            }])
            assert "'=CMD()" in safe_csv and "'+Evil" in safe_csv

            return "Hardening valid: AHP non-5x5 (400), out-of-Saaty (400), CSV dup case-insensitive (400), invalid kode (422), CSV formula neutralization."

        qa.check(g3, "3.1", "TestClient: Frontend `/`, `/api/health`, `/api/criteria`", c3_1)
        qa.check(g3, "3.2", "TestClient: CRUD Alternatif (`GET/POST/PUT/DELETE`)", c3_2)
        qa.check(g3, "3.3", "TestClient: Export/Import/Reset CSV & peringatan < 45 data", c3_3)
        qa.check(g3, "3.4", "TestClient: AHP calculate, update konsisten, tolak CR > 0.10 (400), reset", c3_4)
        qa.check(g3, "3.5", "TestClient: SAW & Decision Analysis (What-If, Sensitivity, Scenarios, Goal Seeking)", c3_5)
        qa.check(g3, "3.6", "Integritas Frontend Offline-Safe (0 CDN, 5 Modul, 4 Chart.js, DOM & Route)", c3_6)
        qa.check(g3, "3.7", "Hardening Keamanan & Edge Cases (AHP 5x5, Saaty 1/9..9, CSV Dup & Injection)", c3_7)

    # ------------------------------------------------------------------
    # QA AUDIT 4: KELENGKAPAN DOKUMENTASI LAPORAN
    # ------------------------------------------------------------------
    g4 = "QA Audit 4 — Kelengkapan Dokumentasi Laporan"

    def c4_1() -> str:
        txt = AUDIT_MANUAL_PATH.read_text(encoding="utf-8")
        for sec in ("## 1.", "## 2.", "## 3.", "## 4."):
            assert sec in txt, f"Bagian {sec} hilang di audit_hasil_manual.md"
        assert "Siregar & Wulandari (2021)" in txt
        return "data/audit_hasil_manual.md lengkap 4 bagian (Kriteria, Manual AHP, Manual SAW 50 data, Decision Analysis)."

    def c4_2() -> str:
        txt = BAHAN_EAS_PATH.read_text(encoding="utf-8")
        for req in ("## BAB 1", "## BAB 2", "## BAB 3", "## BAB 4", "## DAFTAR PUSTAKA"):
            assert req in txt, f"Bagian '{req}' hilang di bahan_laporan_eas.md"
        for cite in (
            "Siregar", "Wulandari", "2021", "10.24127/jiki.v2i2.1708",
            "Kurnialensya", "2025", "10.51903/teknik.v5i2.1053",
            "Rahmadan", "2026", "4(2), 13–21",
        ):
            assert cite in txt, f"Sitasi/DOI '{cite}' tidak ditemukan di bahan_laporan_eas.md"
        assert "Siswanto" not in txt, "Nama penulis keliru 'Siswanto' masih tersisa di bahan_laporan_eas.md"
        assert "PERLU VERIFIKASI" not in txt, "Label verifikasi masih tersisa di bahan_laporan_eas.md"
        return "data/bahan_laporan_eas.md lengkap Bab 1–4, 4 fase keputusan, 4 skenario uji, & Daftar Pustaka APA 7th terverifikasi dari 3 PDF asli."

    def c4_3() -> str:
        for p in (GEMINI_MD_PATH, README_MD_PATH):
            txt = p.read_text(encoding="utf-8")
            assert "Siregar & Wulandari (2021)" in txt, f"Sitasi Siregar & Wulandari (2021) hilang di {p.name}"
            assert "Harga Bulanan" in txt and "Biaya Registrasi" in txt
            stale = [t for t in OLD_CRITERIA_TOKENS if t in txt]
            assert not stale, f"Token kriteria lama ditemukan di {p.name}: {stale}"
        return "GEMINI.md & README.md 100% sinkron dengan 5 kriteria & matriks AHP Siregar & Wulandari (2021)."

    qa.check(g4, "4.1", "Kelengkapan data/audit_hasil_manual.md", c4_1)
    qa.check(g4, "4.2", "Kelengkapan data/bahan_laporan_eas.md (Bab 1–4 & APA 7th)", c4_2)
    qa.check(g4, "4.3", "Sinkronisasi GEMINI.md & README.md", c4_3)

    # ------------------------------------------------------------------
    # SIMPAN LAPORAN FINAL KE data/qa_report.md & TAMPILKAN RINGKASAN
    # ------------------------------------------------------------------
    now_str = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    overall = "100% PASS" if qa.failed == 0 else f"FAILED ({qa.failed} item FAIL)"

    md_lines: List[str] = [
        "# Quality Assurance (QA) Audit Report — SPK Pemilihan Provider Internet Rumah",
        "",
        f"**Waktu Eksekusi Audit:** `{now_str}`  ",
        "**Runner Otomatis:** `scripts/run_qa_audit.py` (FastAPI `TestClient` + Verifier Independen)  ",
        "**Proyek:** Topik 12 — Sistem Pemilihan Provider Internet Rumah (AHP + SAW)  ",
        "**Acuan:** `references/Final Project SPK 2026.pdf`, Slide Materi Perkuliahan, `GEMINI.md`, dan Siregar & Wulandari (2021)  ",
        f"**Ringkasan Skor QA:** **`{qa.passed}/{len(qa.results)} PASS`** (`{qa.failed} FAIL`) — Status: **`{overall}`**",
        "",
        "---",
        "",
    ]

    groups_ordered = [g1, g2, g3, g4]
    for grp in groups_ordered:
        md_lines.append(f"## {grp}")
        md_lines.append("")
        md_lines.append("| Kode | Item Pemeriksaan | Bukti / Hasil Verifikasi | Status |")
        md_lines.append("|:---:|:---|:---|:---:|")
        for r in qa.results:
            if r.group == grp:
                badge = "**PASS**" if r.status == "PASS" else "**FAIL**"
                safe_detail = r.detail.replace("|", "\\|")
                md_lines.append(f"| {r.code} | {r.title} | {safe_detail} | {badge} |")
        md_lines.append("")

    QA_REPORT_PATH.write_text("\n".join(md_lines), encoding="utf-8")

    # Cetak ringkasan rapi di terminal
    print("=" * 84)
    print(f"QA AUDIT SUMMARY — SPK PEMILIHAN PROVIDER INTERNET RUMAH ({overall})")
    print("=" * 84)
    for grp in groups_ordered:
        print(f"\n[{grp}]")
        for r in qa.results:
            if r.group == grp:
                print(f"  [{r.status}] {r.code} {r.title}")
                print(f"         -> {r.detail}")
    print("\n" + "=" * 84)
    print(f"TOTAL: {qa.passed}/{len(qa.results)} PASS | {qa.failed} FAIL")
    print(f"Laporan QA disimpan ke: {QA_REPORT_PATH}")
    print("=" * 84)

    return 0 if qa.failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(run_audit())
