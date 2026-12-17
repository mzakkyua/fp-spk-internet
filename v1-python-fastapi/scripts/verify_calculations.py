#!/usr/bin/env python3
"""
Script Verifikasi Independen & Generator Audit Perhitungan Manual
SPK Pemilihan Provider Internet Rumah (AHP + SAW)

Referensi Kriteria & Matriks AHP:
Siregar & Wulandari (2021), "Penentuan Provider Internet Tepat di Lingkungan
Pemukiman Padat Penduduk Menggunakan Analytical Hierarchy Process",
Jurnal Ilmu Komputer dan Informatika, Vol. 2 No. 2, hal. 177-186.

Fungsi utama:
1. Validasi dataset data/isp_alternatives.csv (>= 45 alternatif, bebas NaN/0/negatif).
2. Perhitungan independen (rumus spreadsheet/manual) AHP & SAW tanpa bergantung pada engine.
3. Cross-check 100% antara perhitungan independen vs backend/madm_engine.py (toleransi <= 0.0001)
   serta validasi kesesuaian bobot prioritas terhadap jurnal Siregar & Wulandari (2021).
4. Pengujian matriks AHP tidak konsisten (CR > 0.10) dan fungsi Decision Analysis
   (What-If, Sensitivity/Scenario Analysis, Goal Seeking).
5. Ekspor tabel audit perhitungan lengkap ke data/audit_hasil_manual.md.
"""

from __future__ import annotations

import csv
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.madm_engine import (  # noqa: E402
    CRITERIA,
    CRITERIA_CODES,
    CRITERIA_FIELDS,
    DEFAULT_AHP_MATRIX,
    LITERATURE_REFERENCE,
    SAATY_RI,
    calculate_ahp,
    calculate_saw,
    run_all_scenarios,
    run_goal_seeking,
    run_what_if_analysis,
)


REPO_ROOT = ROOT_DIR.parent
CSV_PATH = REPO_ROOT / "data" / "isp_alternatives.csv"
AUDIT_MD_PATH = REPO_ROOT / "data" / "audit_hasil_manual.md"

# Matriks Tabel 2 Siregar & Wulandari (2021) versi pembulatan jurnal untuk uji konsistensi resiprokal
JOURNAL_ROUNDED_MATRIX: List[List[float]] = [
    [1.0, 1.66834, 1.82552, 4.72266, 2.76663],
    [0.5994, 1.0, 2.73227, 4.17233, 3.10575],
    [0.54779, 0.366, 1.0, 5.13105, 3.32902],
    [0.21175, 0.23967, 0.19489, 1.0, 1.38985],
    [0.36145, 0.32198, 0.30039, 0.7195, 1.0],
]

# Bobot prioritas acuan dari Siregar & Wulandari (2021)
EXPECTED_JOURNAL_WEIGHTS: List[float] = [0.33435, 0.29655, 0.21628, 0.07202, 0.08080]


def load_csv_alternatives(path: Path) -> List[Dict[str, Any]]:
    """Memuat dataset alternatif dari CSV."""
    rows: List[Dict[str, Any]] = []
    with path.open("r", encoding="utf-8", newline="") as fp:
        reader = csv.DictReader(fp)
        expected_cols = [
            "kode",
            "nama_alternatif",
            "provider",
            "c1_harga_bulanan",
            "c2_area",
            "c3_kecepatan",
            "c4_tv_kabel",
            "c5_biaya_registrasi",
        ]
        if reader.fieldnames != expected_cols:
            raise AssertionError(
                f"Header CSV tidak sesuai! Diharapkan {expected_cols}, ditemukan {reader.fieldnames}"
            )
        for row in reader:
            rows.append(
                {
                    "kode": row["kode"].strip(),
                    "nama_alternatif": row["nama_alternatif"].strip(),
                    "provider": row["provider"].strip(),
                    "c1_harga_bulanan": float(row["c1_harga_bulanan"]),
                    "c2_area": float(row["c2_area"]),
                    "c3_kecepatan": float(row["c3_kecepatan"]),
                    "c4_tv_kabel": float(row["c4_tv_kabel"]),
                    "c5_biaya_registrasi": float(row["c5_biaya_registrasi"]),
                }
            )
    return rows


# ==============================================================================
# PERHITUNGAN INDEPENDEN (PURE PYTHON — SIMULASI RUMUS MANUAL/SPREADSHEET)
# ==============================================================================

def independent_ahp(matrix: List[List[float]]) -> Dict[str, Any]:
    """Perhitungan AHP independen dengan pure Python (tanpa NumPy / madm_engine)."""
    n = len(matrix)
    col_sums = [sum(matrix[i][j] for i in range(n)) for j in range(n)]
    norm = [[matrix[i][j] / col_sums[j] for j in range(n)] for i in range(n)]
    weights = [sum(norm[i][j] for j in range(n)) / n for i in range(n)]
    ws = [sum(matrix[i][j] * weights[j] for j in range(n)) for i in range(n)]
    cv = [ws[i] / weights[i] for i in range(n)]
    lambda_max = sum(cv) / n
    ci = (lambda_max - n) / (n - 1) if n > 1 else 0.0
    ri = SAATY_RI[n]
    cr = ci / ri if ri > 0 else 0.0
    return {
        "col_sums": col_sums,
        "norm": norm,
        "weights": weights,
        "ws": ws,
        "cv": cv,
        "lambda_max": lambda_max,
        "ci": ci,
        "ri": ri,
        "cr": cr,
    }


def independent_saw(
    alternatives: List[Dict[str, Any]], weights: List[float]
) -> Tuple[Dict[str, float], List[Dict[str, Any]]]:
    """
    Perhitungan SAW independen dengan pure Python (tanpa NumPy / madm_engine):
    - C1 (Harga Bulanan)       : Cost    -> min(C1) / x_i1
    - C2 (Area yang Didukung)  : Benefit -> x_i2 / max(C2)
    - C3 (Kecepatan Internet)  : Benefit -> x_i3 / max(C3)
    - C4 (Ketersediaan TV)     : Benefit -> x_i4 / max(C4)
    - C5 (Biaya Registrasi)    : Cost    -> min(C5) / x_i5
    """
    min_c1 = min(a["c1_harga_bulanan"] for a in alternatives)
    max_c2 = max(a["c2_area"] for a in alternatives)
    max_c3 = max(a["c3_kecepatan"] for a in alternatives)
    max_c4 = max(a["c4_tv_kabel"] for a in alternatives)
    min_c5 = min(a["c5_biaya_registrasi"] for a in alternatives)

    extremes = {
        "C1": min_c1,
        "C2": max_c2,
        "C3": max_c3,
        "C4": max_c4,
        "C5": min_c5,
    }

    results = []
    for a in alternatives:
        r1 = min_c1 / a["c1_harga_bulanan"]       # Cost
        r2 = a["c2_area"] / max_c2                 # Benefit
        r3 = a["c3_kecepatan"] / max_c3            # Benefit
        r4 = a["c4_tv_kabel"] / max_c4             # Benefit
        r5 = min_c5 / a["c5_biaya_registrasi"]     # Cost
        v = (
            weights[0] * r1
            + weights[1] * r2
            + weights[2] * r3
            + weights[3] * r4
            + weights[4] * r5
        )
        results.append(
            {
                "kode": a["kode"],
                "nama_alternatif": a["nama_alternatif"],
                "provider": a["provider"],
                "r": [r1, r2, r3, r4, r5],
                "v": v,
            }
        )

    results.sort(key=lambda x: (-x["v"], x["kode"]))
    for idx, item in enumerate(results, start=1):
        item["rank"] = idx
    return extremes, results


# ==============================================================================
# GENERATOR DOKUMEN AUDIT PERHITUNGAN MANUAL (MARKDOWN)
# ==============================================================================

def format_rp(val: float) -> str:
    return f"Rp {int(round(val)):,}".replace(",", ".")


def generate_audit_markdown(
    alternatives: List[Dict[str, Any]],
    ahp_res: Dict[str, Any],
    saw_res: Dict[str, Any],
    what_if_res: Dict[str, Any],
    scenarios_res: Dict[str, Dict[str, Any]],
    goal_cost_res: Dict[str, Any],
    goal_speed_res: Dict[str, Any],
    max_diff_ahp: float,
    max_diff_saw: float,
) -> str:
    """Menyusun laporan lengkap audit perhitungan manual ke format Markdown."""
    lines: List[str] = []
    lines.append("# Audit Perhitungan Manual & Verifikasi Sistem (AHP + SAW)")
    lines.append("")
    lines.append("**Topik:** Topik 12 — Sistem Pemilihan Provider Internet Rumah  ")
    lines.append(f"**Referensi Ilmiah Kriteria & Matriks AHP:** {LITERATURE_REFERENCE}  ")
    lines.append(f"**Jumlah Alternatif:** {len(alternatives)} Paket Provider Internet Rumah (10 Provider)  ")
    lines.append("**Metode:** Analytical Hierarchy Process (AHP) + Simple Additive Weighting (SAW)  ")
    lines.append(
        f"**Status Sinkronisasi Manual vs Engine:** **100% IDENTIK** "
        f"(Selisih maks AHP = `{max_diff_ahp:.2e}`, Selisih maks SAW = `{max_diff_saw:.2e}`, toleransi `<= 0,0001`)"
    )
    lines.append("")
    lines.append("---")
    lines.append("")

    # 1. Kriteria Penilaian
    lines.append("## 1. Kriteria Penilaian (Mengacu pada Siregar & Wulandari, 2021)")
    lines.append("")
    lines.append("| Kode | Nama Kriteria | Kategori | Satuan / Skala | Rumus Normalisasi SAW |")
    lines.append("|:---:|:---|:---:|:---|:---|")
    for c in CRITERIA:
        formula = (
            "$r_{ij} = \\min_i(x_{ij}) / x_{ij}$"
            if c["category"] == "Cost"
            else "$r_{ij} = x_{ij} / \\max_i(x_{ij})$"
        )
        lines.append(f"| **{c['code']}** | {c['name']} | {c['category']} | {c['unit']} | {formula} |")
    lines.append("")

    # 2. Perhitungan Manual AHP
    lines.append("## 2. Perhitungan Manual Pembobotan Kriteria (AHP — Tabel 2 Siregar & Wulandari, 2021)")
    lines.append("")
    lines.append("### 2.1 Matriks Perbandingan Berpasangan (_Pairwise Comparison Matrix_ $A$)")
    lines.append("")
    lines.append("| Kriteria | " + " | ".join(CRITERIA_CODES) + " |")
    lines.append("|:---:|" + "|".join([":---:"] * len(CRITERIA_CODES)) + "|")
    for i, code in enumerate(CRITERIA_CODES):
        row_str = " | ".join(f"{val:.5f}" for val in ahp_res["pairwise_matrix"][i])
        lines.append(f"| **{code}** | {row_str} |")
    sum_str = " | ".join(f"**{val:.5f}**" for val in ahp_res["column_sums"])
    lines.append(f"| **Jumlah Kolom** | {sum_str} |")
    lines.append("")

    lines.append("### 2.2 Matriks Normalisasi Kolom & Vektor Bobot Prioritas ($w$)")
    lines.append("")
    lines.append(
        "| Kriteria | "
        + " | ".join(CRITERIA_CODES)
        + " | **Bobot Prioritas ($w_i$)** | **Persentase** |"
    )
    lines.append("|:---:|" + "|".join([":---:"] * len(CRITERIA_CODES)) + "|:---:|:---:|")
    for i, code in enumerate(CRITERIA_CODES):
        row_str = " | ".join(f"{val:.5f}" for val in ahp_res["normalized_matrix"][i])
        w = ahp_res["weights"][i]
        lines.append(f"| **{code}** | {row_str} | **{w:.5f}** (`{w:.4f}`) | {w * 100:.2f}% |")
    lines.append(
        f"| **Total** | "
        + " | ".join(["1.00000"] * len(CRITERIA_CODES))
        + f" | **{ahp_res['weight_sum']:.5f}** (`1.0000`) | **100.00%** |"
    )
    lines.append("")

    lines.append(
        "### 2.3 Uji Konsistensi AHP (_Weighted Sum_, _Consistency Vector_, "
        "$\\lambda_{\\text{maks}}, \\text{CI}, \\text{CR}$)"
    )
    lines.append("")
    lines.append(
        "| Kriteria | Bobot ($w_i$) | Weighted Sum ($\\text{WS}_i = (A \\times W)_i$) | "
        "Consistency Vector ($\\text{CV}_i = \\text{WS}_i / w_i$) |"
    )
    lines.append("|:---:|:---:|:---:|:---:|")
    for item in ahp_res["criteria_details"]:
        lines.append(
            f"| **{item['code']}** ({item['name']}) | {item['weight']:.5f} | "
            f"{item['weighted_sum']:.5f} | {item['consistency_vector']:.5f} |"
        )
    lines.append("")
    lines.append("**Ringkasan Parameter Uji Konsistensi:**")
    lines.append("")
    lines.append(f"- Jumlah Kriteria ($n$): `{ahp_res['n']}`")
    lines.append(
        f"- Eigenvalue Maksimum ($\\lambda_{{\\text{{maks}}}} = \\frac{{1}}{{5}} \\sum \\text{{CV}}_i$): "
        f"**`{ahp_res['lambda_max']:.4f}`**"
    )
    lines.append(
        f"- Consistency Index ($\\text{{CI}} = \\frac{{\\lambda_{{\\text{{maks}}}} - n}}{{n - 1}}$): "
        f"**`{ahp_res['ci']:.4f}`**"
    )
    lines.append(f"- Random Index Saaty ($\\text{{RI}}$ untuk $n = 5$): **`{ahp_res['ri']:.2f}`**")
    lines.append(f"- Consistency Ratio ($\\text{{CR}} = \\frac{{\\text{{CI}}}}{{\\text{{RI}}}}$): **`{ahp_res['cr']:.4f}`**")
    lines.append(f"- Keputusan Uji Konsistensi ($\\text{{CR}} \\le 0,10$): **`{ahp_res['status']}`**")
    lines.append("")

    # 3. Perhitungan Manual SAW
    lines.append("## 3. Perhitungan Manual Perankingan Alternatif (SAW)")
    lines.append("")
    lines.append("### 3.1 Nilai Ekstrem Normalisasi ($\\min$ untuk Cost C1 & C5, $\\max$ untuk Benefit C2, C3 & C4)")
    lines.append("")
    lines.append("| Kode | Kriteria | Kategori | Nilai Minimum | Nilai Maksimum | Acuan Normalisasi |")
    lines.append("|:---:|:---|:---:|:---:|:---:|:---|")
    for code in CRITERIA_CODES:
        ex = saw_res["extreme_values"][code]
        is_rp = code in ("C1", "C5")
        min_s = format_rp(ex["min"]) if is_rp else f"{ex['min']:.0f}"
        max_s = format_rp(ex["max"]) if is_rp else f"{ex['max']:.0f}"
        ref_s = f"**min = {min_s}**" if ex["reference_type"] == "min" else f"**max = {max_s}**"
        lines.append(f"| **{code}** | {ex['name']} | {ex['category']} | {min_s} | {max_s} | {ref_s} |")
    lines.append("")

    # Contoh langkah manual rinci Top 3
    lines.append("### 3.2 Contoh Langkah Perhitungan Manual Rinci (Top 3 Alternatif)")
    lines.append("")
    w = saw_res["weights"]
    ex_vals = saw_res["extreme_values"]
    for item in saw_res["rankings"][:3]:
        raw = item["raw_values"]
        norm = item["normalized_values"]
        wt = item["weighted_values"]
        lines.append(f"**Peringkat #{item['rank']} — {item['kode']} ({item['nama_alternatif']})**")
        lines.append("")
        lines.append(
            f"- Normalisasi: "
            f"$r_{{C1}} = \\frac{{{ex_vals['C1']['min']:.0f}}}{{{raw['C1']:.0f}}} = {norm['C1']:.4f}$, "
            f"$r_{{C2}} = \\frac{{{raw['C2']:.0f}}}{{{ex_vals['C2']['max']:.0f}}} = {norm['C2']:.4f}$, "
            f"$r_{{C3}} = \\frac{{{raw['C3']:.0f}}}{{{ex_vals['C3']['max']:.0f}}} = {norm['C3']:.4f}$, "
            f"$r_{{C4}} = \\frac{{{raw['C4']:.0f}}}{{{ex_vals['C4']['max']:.0f}}} = {norm['C4']:.4f}$, "
            f"$r_{{C5}} = \\frac{{{ex_vals['C5']['min']:.0f}}}{{{raw['C5']:.0f}}} = {norm['C5']:.4f}$"
        )
        lines.append(
            f"- Preferensi: "
            f"$V_{{{item['kode']}}} = ({w[0]:.5f} \\times {norm['C1']:.4f}) + "
            f"({w[1]:.5f} \\times {norm['C2']:.4f}) + "
            f"({w[2]:.5f} \\times {norm['C3']:.4f}) + "
            f"({w[3]:.5f} \\times {norm['C4']:.4f}) + "
            f"({w[4]:.5f} \\times {norm['C5']:.4f}) = "
            f"{wt['C1']:.4f} + {wt['C2']:.4f} + {wt['C3']:.4f} + {wt['C4']:.4f} + {wt['C5']:.4f} =$ "
            f"**{item['preference_score']:.4f}**"
        )
        lines.append("")

    # Tabel Top 10 Ringkas
    lines.append("### 3.3 Ringkasan Top 10 Peringkat SAW (Baseline AHP)")
    lines.append("")
    lines.append(
        "| Rank | Kode | Nama Paket Alternatif | Provider | C1 Harga (Rp) | "
        "C2 Area | C3 Speed (Mbps) | C4 TV Kabel | C5 Registrasi (Rp) | Skor $V_i$ |"
    )
    lines.append("|:---:|:---:|:---|:---|---:|---:|---:|---:|---:|---:|")
    for item in saw_res["rankings"][:10]:
        lines.append(
            f"| **{item['rank']}** | {item['kode']} | {item['nama_alternatif']} | {item['provider']} | "
            f"{format_rp(item['c1_harga_bulanan'])} | {item['c2_area']:.0f} | {item['c3_kecepatan']:.0f} | "
            f"{item['c4_tv_kabel']:.0f} | {format_rp(item['c5_biaya_registrasi'])} | "
            f"**{item['preference_score']:.4f}** |"
        )
    lines.append("")

    # Tabel Lengkap 50 Alternatif: Matriks Keputusan (X)
    lines.append("### 3.4 Matriks Keputusan ($X$) — Seluruh 50 Alternatif")
    lines.append("")
    lines.append(
        "| Kode | Nama Alternatif | Provider | C1 Harga (Rp) | C2 Area | "
        "C3 Speed (Mbps) | C4 TV Kabel | C5 Registrasi (Rp) |"
    )
    lines.append("|:---:|:---|:---|---:|---:|---:|---:|---:|")
    for row in saw_res["decision_rows"]:
        lines.append(
            f"| {row['kode']} | {row['nama_alternatif']} | {row['provider']} | "
            f"{int(round(row['c1_harga_bulanan'])):,} | {row['c2_area']:.0f} | "
            f"{row['c3_kecepatan']:.0f} | {row['c4_tv_kabel']:.0f} | "
            f"{int(round(row['c5_biaya_registrasi'])):,} |"
        )
    lines.append("")

    # Tabel Lengkap 50 Alternatif: Matriks Ternormalisasi (R) & Nilai Preferensi (Vi)
    lines.append("### 3.5 Matriks Ternormalisasi ($R$), Nilai Preferensi ($V_i$) & Peringkat — Seluruh 50 Alternatif")
    lines.append("")
    lines.append(
        "| Rank | Kode | Nama Alternatif | $r_{i1}$ (C1) | $r_{i2}$ (C2) | $r_{i3}$ (C3) | "
        "$r_{i4}$ (C4) | $r_{i5}$ (C5) | Skor $V_i$ |"
    )
    lines.append("|:---:|:---:|:---|---:|---:|---:|---:|---:|---:|")
    for item in saw_res["rankings"]:
        n_v = item["normalized_values"]
        lines.append(
            f"| {item['rank']} | {item['kode']} | {item['nama_alternatif']} | "
            f"{n_v['C1']:.4f} | {n_v['C2']:.4f} | {n_v['C3']:.4f} | {n_v['C4']:.4f} | {n_v['C5']:.4f} | "
            f"**{item['preference_score']:.4f}** |"
        )
    lines.append("")

    # 4. Ringkasan Evaluasi & Decision Analysis
    lines.append("## 4. Hasil Pengujian Evaluasi & Analisis Keputusan (_Decision Analysis_)")
    lines.append("")
    lines.append("### 4.1 Sensitivity & Scenario Analysis")
    lines.append("")
    lines.append(
        "| Skenario | Bobot (C1, C2, C3, C4, C5) | Rekomendasi Peringkat #1 | Skor $V_1$ | "
        "Rank Reversal? | Spearman $\\rho$ | Interpretasi Konsistensi |"
    )
    lines.append("|:---|:---|:---|---:|:---:|---:|:---|")
    for key, s_res in scenarios_res.items():
        sw = s_res["scenario_weights"]
        w_txt = f"{sw['C1']:.2f}, {sw['C2']:.2f}, {sw['C3']:.2f}, {sw['C4']:.2f}, {sw['C5']:.2f}"
        top1 = s_res["top_1_scenario"]
        rev = "Ya" if s_res["rank_reversal_top1"] else "Tidak"
        lines.append(
            f"| {s_res['scenario_name']} | `{w_txt}` | {top1['kode']} — {top1['nama_alternatif']} | "
            f"{top1['preference_score']:.4f} | {rev} | {s_res['spearman']['rho']:.4f} | "
            f"{s_res['spearman']['interpretation']} |"
        )
    lines.append("")

    lines.append("### 4.2 What-If Analysis (Simulasi Promo Diskon Harga & Biaya Registrasi Runner-Up)")
    lines.append("")
    lines.append(f"- **Target Alternatif:** {what_if_res['target_kode']} — {what_if_res['nama_alternatif']}")
    for ch in what_if_res["changes"]:
        lines.append(
            f"- **Perubahan {ch['code']} ({ch['name']}):** "
            f"`{ch['before']:,.2f}` $\\rightarrow$ `{ch['after']:,.2f}` ({ch['delta']:+,.2f})"
        )
    lines.append(
        f"- **Hasil:** Skor berubah dari `{what_if_res['before']['preference_score']:.4f}` "
        f"(Rank #{what_if_res['before']['rank']}) menjadi `{what_if_res['after']['preference_score']:.4f}` "
        f"(Rank #{what_if_res['after']['rank']}), selisih `{what_if_res['score_delta']:+.4f}`."
    )
    lines.append(f"- **Kesimpulan:** {what_if_res['interpretation']}")
    lines.append("")

    lines.append("### 4.3 Goal Seeking (Pencarian Target Input Runner-Up Menyalip Peringkat #1)")
    lines.append("")
    lines.append("1. **Target Kriteria C1 (Harga Bulanan — Cost):**")
    lines.append(f"   - Status Kelayakan: `{'LAYAK (Feasible)' if goal_cost_res['feasible'] else 'TIDAK LAYAK'}`")
    lines.append(f"   - Ringkasan: {goal_cost_res['interpretation']}")
    lines.append("2. **Target Kriteria C3 (Kecepatan Internet — Benefit):**")
    lines.append(f"   - Status Kelayakan: `{'LAYAK (Feasible)' if goal_speed_res['feasible'] else 'TIDAK LAYAK'}`")
    lines.append(f"   - Ringkasan: {goal_speed_res['interpretation']}")
    lines.append("")

    return "\n".join(lines)


def main() -> int:
    print("=" * 78)
    print("VERIFIKASI PERHITUNGAN MADM (AHP + SAW) — SIREGAR & WULANDARI (2021)")
    print("=" * 78)

    # 1. Validasi dataset CSV
    alternatives = load_csv_alternatives(CSV_PATH)
    providers = sorted({a["provider"] for a in alternatives})
    print(f"[1] Dataset CSV: {len(alternatives)} alternatif dari {len(providers)} provider.")
    assert len(alternatives) >= 45, f"Jumlah alternatif < 45 ({len(alternatives)})"
    assert len(providers) == 10, f"Jumlah provider diharapkan 10, ditemukan {len(providers)}"
    for a in alternatives:
        for field in CRITERIA_FIELDS:
            val = a[field]
            assert val is not None and not math.isnan(val) and val > 0, (
                f"Data tidak valid pada {a['kode']}.{field}: {val}"
            )
        assert 50000 <= a["c5_biaya_registrasi"] <= 500000, (
            f"Biaya registrasi di luar rentang 50.000-500.000 pada {a['kode']}: {a['c5_biaya_registrasi']}"
        )
    print("    -> PASS: 50 alternatif, 10 provider, seluruh nilai > 0, biaya registrasi Rp 50rb-500rb.")

    # 2. Perhitungan AHP: Engine vs Independen + Uji kesesuaian dengan Jurnal Siregar & Wulandari (2021)
    ahp_engine = calculate_ahp(DEFAULT_AHP_MATRIX)
    ahp_indep = independent_ahp(DEFAULT_AHP_MATRIX)
    ahp_journal_rounded = calculate_ahp(JOURNAL_ROUNDED_MATRIX)

    ahp_diffs = (
        [abs(ahp_engine["weights"][i] - ahp_indep["weights"][i]) for i in range(5)]
        + [abs(ahp_engine["weighted_sum_vector"][i] - ahp_indep["ws"][i]) for i in range(5)]
        + [abs(ahp_engine["consistency_vector"][i] - ahp_indep["cv"][i]) for i in range(5)]
        + [
            abs(ahp_engine["lambda_max"] - ahp_indep["lambda_max"]),
            abs(ahp_engine["ci"] - ahp_indep["ci"]),
            abs(ahp_engine["cr"] - ahp_indep["cr"]),
        ]
    )
    max_diff_ahp = max(ahp_diffs)
    max_diff_journal_w = max(
        abs(ahp_engine["weights"][i] - EXPECTED_JOURNAL_WEIGHTS[i]) for i in range(5)
    )
    max_diff_rounded_mat_w = max(
        abs(ahp_engine["weights"][i] - ahp_journal_rounded["weights"][i]) for i in range(5)
    )

    assert abs(ahp_engine["weight_sum"] - 1.0) < 1e-9, "Total bobot AHP != 1.0"
    assert max_diff_ahp < 1e-9, f"Selisih AHP engine vs manual terlalu besar: {max_diff_ahp}"
    assert max_diff_journal_w < 1e-4, (
        f"Selisih bobot AHP vs Siregar & Wulandari (2021) terlalu besar: {max_diff_journal_w}"
    )
    assert max_diff_rounded_mat_w < 1e-4, (
        f"Selisih matriks resiprokal eksak vs pembulatan jurnal terlalu besar: {max_diff_rounded_mat_w}"
    )
    assert ahp_engine["is_consistent"] and ahp_engine["cr"] <= 0.10, "CR AHP baseline > 0.10!"

    print("[2] Verifikasi AHP Default (Tabel 2 Siregar & Wulandari, 2021):")
    print(
        "    -> Bobot Prioritas (w): "
        + ", ".join(f"{c}={ahp_engine['weights_dict'][c]:.5f}" for c in CRITERIA_CODES)
    )
    print(f"    -> Total Bobot        : {ahp_engine['weight_sum']:.5f}")
    print(f"    -> Lambda Maks        : {ahp_engine['lambda_max']:.4f}")
    print(f"    -> Consistency Index  : {ahp_engine['ci']:.4f}")
    print(f"    -> Random Index (n=5) : {ahp_engine['ri']:.2f}")
    print(f"    -> Consistency Ratio  : {ahp_engine['cr']:.4f} <= 0.10 ({ahp_engine['status']})")
    print(f"    -> Selisih Engine vs Manual       : {max_diff_ahp:.2e} (PASS <= 0.0001)")
    print(f"    -> Selisih Bobot vs Jurnal (5d)   : {max_diff_journal_w:.2e} (PASS <= 0.0001)")
    print(
        f"    -> Uji Matriks Pembulatan Jurnal  : CR={ahp_journal_rounded['cr']:.4f}, "
        f"selisih w={max_diff_rounded_mat_w:.2e} (PASS)"
    )

    # 3. Uji penolakan matriks AHP tidak konsisten (CR > 0.10)
    inconsistent_matrix = [
        [1.0, 7.0, 1.0 / 5.0, 5.0, 3.0],
        [1.0 / 7.0, 1.0, 9.0, 1.0 / 3.0, 5.0],
        [5.0, 1.0 / 9.0, 1.0, 7.0, 1.0 / 5.0],
        [1.0 / 5.0, 3.0, 1.0 / 7.0, 1.0, 9.0],
        [1.0 / 3.0, 1.0 / 5.0, 5.0, 1.0 / 9.0, 1.0],
    ]
    ahp_bad = calculate_ahp(inconsistent_matrix)
    assert not ahp_bad["is_consistent"] and ahp_bad["cr"] > 0.10, (
        "Matriks tidak konsisten gagal terdeteksi!"
    )
    print(
        f"[3] Uji Matriks AHP Tidak Konsisten: CR = {ahp_bad['cr']:.4f} > 0.10 "
        f"-> Status '{ahp_bad['status']}' (PASS)"
    )

    # 4. Perhitungan SAW: Engine vs Independen
    saw_engine = calculate_saw(alternatives, ahp_engine["weights"])
    _, saw_indep = independent_saw(alternatives, ahp_indep["weights"])

    assert len(saw_engine["rankings"]) == len(saw_indep) == len(alternatives)
    saw_diffs = []
    for eng_row, ind_row in zip(saw_engine["rankings"], saw_indep):
        assert eng_row["kode"] == ind_row["kode"], (
            f"Urutan ranking tidak sama: engine={eng_row['kode']} vs manual={ind_row['kode']}"
        )
        assert eng_row["rank"] == ind_row["rank"]
        saw_diffs.append(abs(eng_row["preference_score"] - ind_row["v"]))
        for j, code in enumerate(CRITERIA_CODES):
            saw_diffs.append(abs(eng_row["normalized_values"][code] - ind_row["r"][j]))
    max_diff_saw = max(saw_diffs)
    assert max_diff_saw <= 1e-9, f"Selisih SAW engine vs manual: {max_diff_saw}"

    print(f"[4] Verifikasi SAW (50 Alternatif): Selisih Maks = {max_diff_saw:.2e} (PASS <= 0.0001)")
    print("")
    print("    TOP 10 RANKING SAW (BASELINE AHP — SIREGAR & WULANDARI, 2021):")
    print("    " + "-" * 106)
    print(
        f"    {'Rank':<5} {'Kode':<5} {'Nama Paket Alternatif':<35} {'Provider':<13} "
        f"{'Harga/Bln':>10} {'Area':>5} {'Mbps':>5} {'TV':>4} {'Reg (Rp)':>10} {'Skor Vi':>8}"
    )
    print("    " + "-" * 106)
    for item in saw_engine["rankings"][:10]:
        print(
            f"    #{item['rank']:<4} {item['kode']:<5} {item['nama_alternatif']:<35} "
            f"{item['provider']:<13} {int(item['c1_harga_bulanan']):>10,} "
            f"{int(item['c2_area']):>5} {int(item['c3_kecepatan']):>5} "
            f"{int(item['c4_tv_kabel']):>4} {int(item['c5_biaya_registrasi']):>10,} "
            f"{item['preference_score']:>8.4f}"
        )
    print("    " + "-" * 106)

    # 5. Pengujian Decision Analysis (What-If, Sensitivity/Scenario, Goal Seeking)
    runner_up = saw_engine["rankings"][1]
    promo_changes = {
        "c1_harga_bulanan": 197000.0,
        "c5_biaya_registrasi": 50000.0,
    }
    what_if_res = run_what_if_analysis(
        alternatives=alternatives,
        weights=ahp_engine["weights"],
        target_kode=runner_up["kode"],
        changes=promo_changes,
    )
    scenarios_res = run_all_scenarios(alternatives, ahp_engine["weights"])
    goal_cost_res = run_goal_seeking(
        alternatives=alternatives,
        weights=ahp_engine["weights"],
        target_kode=runner_up["kode"],
        criterion_field="c1_harga_bulanan",
    )
    goal_speed_res = run_goal_seeking(
        alternatives=alternatives,
        weights=ahp_engine["weights"],
        target_kode=runner_up["kode"],
        criterion_field="c3_kecepatan",
    )

    print("")
    print("[5] Pengujian Decision Analysis:")
    print(
        f"    -> What-If ({runner_up['kode']} promo C1->{format_rp(promo_changes['c1_harga_bulanan'])}, "
        f"C5->{format_rp(promo_changes['c5_biaya_registrasi'])}):"
    )
    print(
        f"       Rank #{what_if_res['before']['rank']} ({what_if_res['before']['preference_score']:.4f}) "
        f"-> Rank #{what_if_res['after']['rank']} ({what_if_res['after']['preference_score']:.4f})"
    )
    print("    -> Sensitivity & Scenario Analysis:")
    for key, s_res in scenarios_res.items():
        t1 = s_res["top_1_scenario"]
        print(
            f"       - {s_res['scenario_name']:<48}: Top #1 = {t1['kode']} "
            f"({t1['nama_alternatif']}, V={t1['preference_score']:.4f}) | "
            f"Reversal={s_res['rank_reversal_top1']} | Spearman rho={s_res['spearman']['rho']:.4f}"
        )
    print(f"    -> Goal Seeking C1 (Harga Bulanan) untuk {runner_up['kode']} menyalip #1:")
    if goal_cost_res["feasible"]:
        ver = goal_cost_res["verification"]
        assert ver and ver["overtook_rival"], "Verifikasi Goal Seeking C1 gagal menyalip rival!"
        print(
            f"       Harga {format_rp(goal_cost_res['current_value'])} -> "
            f"{format_rp(goal_cost_res['recommended_value'])} "
            f"(Verifikasi: Rank #{ver['target_rank_after']}, V={ver['target_score_after']:.4f} "
            f"> rival V={ver['rival_score_after']:.4f}) [PASS]"
        )
    else:
        print(f"       Infeasible: {goal_cost_res['reason_infeasible']}")

    print(f"    -> Goal Seeking C3 (Kecepatan Internet) untuk {runner_up['kode']} menyalip #1:")
    if goal_speed_res["feasible"]:
        ver = goal_speed_res["verification"]
        assert ver and ver["overtook_rival"], "Verifikasi Goal Seeking C3 gagal menyalip rival!"
        print(
            f"       Kecepatan {goal_speed_res['current_value']:.1f} Mbps -> "
            f"{goal_speed_res['recommended_value']:.1f} Mbps "
            f"(Verifikasi: Rank #{ver['target_rank_after']}, V={ver['target_score_after']:.4f} "
            f"> rival V={ver['rival_score_after']:.4f}) [PASS]"
        )
    else:
        print(f"       Infeasible: {goal_speed_res['reason_infeasible']}")

    # 6. Ekspor Audit Perhitungan Manual ke data/audit_hasil_manual.md
    md_content = generate_audit_markdown(
        alternatives=alternatives,
        ahp_res=ahp_engine,
        saw_res=saw_engine,
        what_if_res=what_if_res,
        scenarios_res=scenarios_res,
        goal_cost_res=goal_cost_res,
        goal_speed_res=goal_speed_res,
        max_diff_ahp=max_diff_ahp,
        max_diff_saw=max_diff_saw,
    )
    AUDIT_MD_PATH.write_text(md_content, encoding="utf-8")
    print("")
    print(f"[6] Audit perhitungan manual tersimpan ke: {AUDIT_MD_PATH}")
    print("=" * 78)
    print("SELURUH VERIFIKASI PEMBARUAN TAHAP 1 BERHASIL (100% PASS)")
    print("=" * 78)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
