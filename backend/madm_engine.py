"""
Subsistem Manajemen Model (MADM Engine)
SPK Pemilihan Provider Internet Rumah (Topik 12)

Kriteria dan Matriks Pairwise Comparison AHP mengacu langsung pada literatur ilmiah:
Siregar & Wulandari (2021), "Penentuan Provider Internet Tepat di Lingkungan
Pemukiman Padat Penduduk Menggunakan Analytical Hierarchy Process",
Jurnal Ilmu Komputer dan Informatika, Vol. 2 No. 2, hal. 177-186.

Mengimplementasikan metode sesuai materi perkuliahan SPK:
1. Analytical Hierarchy Process (AHP) — Pembobotan kriteria & uji konsistensi (CR <= 0.10)
2. Simple Additive Weighting (SAW) — Normalisasi Benefit/Cost & perankingan alternatif
3. Decision Analysis — What-If Analysis, Sensitivity & Scenario Analysis (dengan Spearman's Rho),
   dan Goal Seeking.
"""

from __future__ import annotations

import copy
import math
import re
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np


# ==============================================================================
# KONFIGURASI KRITERIA TERKUNCI (SIREGAR & WULANDARI, 2021) & TABEL SAATY
# ==============================================================================

LITERATURE_REFERENCE: str = (
    'Siregar & Wulandari (2021), "Penentuan Provider Internet Tepat di Lingkungan '
    'Pemukiman Padat Penduduk Menggunakan Analytical Hierarchy Process", '
    "Jurnal Ilmu Komputer dan Informatika, Vol. 2 No. 2, hal. 177-186."
)

CRITERIA: List[Dict[str, Any]] = [
    {
        "code": "C1",
        "field": "c1_harga_bulanan",
        "name": "Harga Bulanan",
        "category": "Cost",
        "unit": "Rupiah/bulan (Rp)",
        "min_domain": 1.0,
        "max_domain": None,
    },
    {
        "code": "C2",
        "field": "c2_area",
        "name": "Area yang Didukung",
        "category": "Benefit",
        "unit": "Skor Cakupan Wilayah (1-100)",
        "min_domain": 1.0,
        "max_domain": 100.0,
    },
    {
        "code": "C3",
        "field": "c3_kecepatan",
        "name": "Kecepatan Internet",
        "category": "Benefit",
        "unit": "Mbps",
        "min_domain": 1.0,
        "max_domain": None,
    },
    {
        "code": "C4",
        "field": "c4_tv_kabel",
        "name": "Ketersediaan TV Kabel",
        "category": "Benefit",
        "unit": "Skor Layanan TV Kabel (1-100)",
        "min_domain": 1.0,
        "max_domain": 100.0,
    },
    {
        "code": "C5",
        "field": "c5_biaya_registrasi",
        "name": "Biaya Registrasi",
        "category": "Cost",
        "unit": "Rupiah (Rp)",
        "min_domain": 1.0,
        "max_domain": None,
    },
]

CRITERIA_BY_CODE: Dict[str, Dict[str, Any]] = {c["code"]: c for c in CRITERIA}
CRITERIA_BY_FIELD: Dict[str, Dict[str, Any]] = {c["field"]: c for c in CRITERIA}
CRITERIA_CODES: List[str] = [c["code"] for c in CRITERIA]
CRITERIA_FIELDS: List[str] = [c["field"] for c in CRITERIA]

# Tabel Random Index (RI) Saaty sesuai materi dosen (03-06-MCDM.pdf)
SAATY_RI: Dict[int, float] = {
    1: 0.00,
    2: 0.00,
    3: 0.58,
    4: 0.90,
    5: 1.12,
    6: 1.24,
    7: 1.32,
    8: 1.41,
    9: 1.45,
    10: 1.49,
}

CR_THRESHOLD: float = 0.10

# Matriks Pairwise Comparison Default — Tabel 2 Siregar & Wulandari (2021)
# Menggunakan nilai resiprokal eksak 1/a_ij untuk segitiga bawah agar konsisten matematis
DEFAULT_AHP_MATRIX: List[List[float]] = [
    [1.0, 1.66834, 1.82552, 4.72266, 2.76663],
    [1.0 / 1.66834, 1.0, 2.73227, 4.17233, 3.10575],
    [1.0 / 1.82552, 1.0 / 2.73227, 1.0, 5.13105, 3.32902],
    [1.0 / 4.72266, 1.0 / 4.17233, 1.0 / 5.13105, 1.0, 1.38985],
    [1.0 / 2.76663, 1.0 / 3.10575, 1.0 / 3.32902, 1.0 / 1.38985, 1.0],
]

# Preset Skenario Analisis Sensitivitas & Kondisi Pengguna
SCENARIO_PRESETS: Dict[str, Dict[str, Any]] = {
    "baseline": {
        "key": "baseline",
        "name": "Skenario Baseline AHP (Siregar & Wulandari, 2021)",
        "description": (
            "Kondisi rumah tangga umum menggunakan bobot prioritas hasil perhitungan "
            "matriks perbandingan berpasangan Tabel 2 Siregar & Wulandari (2021) "
            "(konsisten CR <= 0,10)."
        ),
        "weights": None,  # Dihitung dinamis dari DEFAULT_AHP_MATRIX
    },
    "hemat_biaya": {
        "key": "hemat_biaya",
        "name": "Skenario Hemat Biaya / Mahasiswa",
        "description": (
            "Prioritas utama pada efisiensi harga langganan bulanan (C1 = 52%) dan "
            "biaya registrasi terjangkau (C5 = 18%), dengan cakupan area dan kecepatan memadai."
        ),
        "weights": {
            "C1": 0.52,
            "C2": 0.15,
            "C3": 0.12,
            "C4": 0.03,
            "C5": 0.18,
        },
    },
    "wfh_gaming": {
        "key": "wfh_gaming",
        "name": "Mode Kecepatan Tinggi / WFH",
        "description": (
            "Fokus tinggi pada kecepatan internet maksimal (C3 = 48%) serta dukungan "
            "area jaringan yang baik (C2 = 22%) untuk rapat daring dan gim online."
        ),
        "weights": {
            "C1": 0.18,
            "C2": 0.22,
            "C3": 0.48,
            "C4": 0.05,
            "C5": 0.07,
        },
    },
    "hiburan_keluarga": {
        "key": "hiburan_keluarga",
        "name": "Mode Jangkauan Luas & TV Keluarga",
        "description": (
            "Memprioritaskan ketersediaan layanan TV kabel berkualitas (C4 = 30%), "
            "jangkauan area luas (C2 = 25%), dan keseimbangan harga-kecepatan (C1 = 20%, C3 = 20%)."
        ),
        "weights": {
            "C1": 0.20,
            "C2": 0.25,
            "C3": 0.20,
            "C4": 0.30,
            "C5": 0.05,
        },
    },
}


# ==============================================================================
# UTILITAS VALIDASI
# ==============================================================================

def _round4(val: float) -> float:
    return round(float(val), 4)


def _round5(val: float) -> float:
    return round(float(val), 5)


def _normalize_weights_input(weights: Sequence[float] | Dict[str, float]) -> List[float]:
    """Konversi input bobot (list 5 float atau dict C1..C5 / field) menjadi list 5 float."""
    if isinstance(weights, dict):
        if all(code in weights for code in CRITERIA_CODES):
            w_list = [float(weights[code]) for code in CRITERIA_CODES]
        elif all(field in weights for field in CRITERIA_FIELDS):
            w_list = [float(weights[field]) for field in CRITERIA_FIELDS]
        else:
            raise ValueError(
                f"Dict bobot harus memuat seluruh kunci {CRITERIA_CODES} atau {CRITERIA_FIELDS}."
            )
    else:
        w_list = [float(x) for x in weights]
        if len(w_list) != len(CRITERIA):
            raise ValueError(f"Jumlah bobot harus tepat {len(CRITERIA)}, diterima {len(w_list)}.")

    if any(math.isnan(w) or math.isinf(w) or w < 0 for w in w_list):
        raise ValueError("Seluruh nilai bobot harus berupa angka valid >= 0.")

    total = sum(w_list)
    if total <= 0:
        raise ValueError("Total bobot harus lebih besar dari 0.")

    if abs(total - 1.0) > 0.01:
        raise ValueError(f"Total bobot harus berjumlah 1.0 (100%), saat ini {total:.6f}.")

    if abs(total - 1.0) > 1e-12:
        w_list = [w / total for w in w_list]

    return w_list


def validate_alternatives(alternatives: List[Dict[str, Any]]) -> None:
    """Validasi dataset alternatif agar bebas kosong, NaN, nol, atau negatif."""
    if not alternatives:
        raise ValueError("Daftar alternatif tidak boleh kosong.")

    seen_codes = set()
    for idx, alt in enumerate(alternatives):
        for req_str in ("kode", "nama_alternatif", "provider"):
            val = alt.get(req_str)
            if val is None or str(val).strip() == "":
                raise ValueError(f"Baris ke-{idx + 1}: kolom '{req_str}' tidak boleh kosong.")
        kode = str(alt["kode"]).strip().upper()
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,20}", kode):
            raise ValueError(
                f"Baris ke-{idx + 1}: kode '{alt['kode']}' hanya boleh berisi huruf, angka, '-' atau '_' (1-20 karakter)."
            )
        if kode in seen_codes:
            raise ValueError(f"Kode alternatif duplikat terdeteksi: '{kode}'.")
        seen_codes.add(kode)

        for crit in CRITERIA:
            field = crit["field"]
            raw = alt.get(field)
            if raw is None:
                raise ValueError(f"Alternatif '{kode}': kolom '{field}' bernilai kosong.")
            try:
                num = float(raw)
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    f"Alternatif '{kode}': kolom '{field}' bukan angka valid ({raw})."
                ) from exc
            if math.isnan(num) or math.isinf(num) or num <= 0:
                raise ValueError(
                    f"Alternatif '{kode}': kolom '{field}' harus lebih besar dari 0 (ditemukan {num})."
                )
            if crit["max_domain"] is not None and num > crit["max_domain"]:
                raise ValueError(
                    f"Alternatif '{kode}': kolom '{field}' melebihi batas maksimum {crit['max_domain']} ({num})."
                )


# ==============================================================================
# 1. METODE PEMBOBOTAN: ANALYTICAL HIERARCHY PROCESS (AHP)
# ==============================================================================

def build_reciprocal_matrix(upper_values: Dict[Tuple[int, int], float], n: int = 5) -> List[List[float]]:
    """
    Membangun matriks pairwise comparison resiprokal n x n dari nilai segitiga atas (i < j).
    a_ii = 1, a_ji = 1 / a_ij.
    """
    mat = [[1.0 for _ in range(n)] for _ in range(n)]
    for (i, j), val in upper_values.items():
        if not (0 <= i < n and 0 <= j < n) or i == j:
            raise ValueError(f"Indeks pasangan tidak valid: ({i}, {j}).")
        v = float(val)
        if v <= 0 or math.isnan(v) or math.isinf(v):
            raise ValueError(f"Nilai perbandingan ({i}, {j}) harus positif (> 0).")
        mat[i][j] = v
        mat[j][i] = 1.0 / v
    return mat


SAATY_MIN: float = 1.0 / 9.0
SAATY_MAX: float = 9.0


def validate_pairwise_matrix(
    pairwise_matrix: Sequence[Sequence[float]],
    expected_n: Optional[int] = None,
) -> np.ndarray:
    """Validasi matriks pairwise comparison n x n (Skala Saaty 1/9..9, diagonal = 1, resiprokal)."""
    arr = np.array(pairwise_matrix, dtype=float)
    if arr.ndim != 2 or arr.shape[0] != arr.shape[1]:
        raise ValueError("Matriks pairwise comparison harus berbentuk persegi (n x n).")

    n = arr.shape[0]
    if expected_n is not None and n != expected_n:
        raise ValueError(f"Ordo matriks AHP harus tepat {expected_n}x{expected_n}, diterima {n}x{n}.")
    if n < 1 or n > 10:
        raise ValueError("Ordo matriks AHP harus antara 1 hingga 10 sesuai tabel RI Saaty.")

    if np.any(np.isnan(arr)) or np.any(np.isinf(arr)) or np.any(arr <= 0):
        raise ValueError("Seluruh elemen matriks pairwise harus berupa bilangan positif (> 0).")

    if np.any(arr < SAATY_MIN - 1e-4) or np.any(arr > SAATY_MAX + 1e-4):
        raise ValueError(
            "Seluruh elemen matriks pairwise harus berada dalam rentang Skala Saaty (1/9 hingga 9)."
        )

    for i in range(n):
        if abs(arr[i, i] - 1.0) > 1e-4:
            raise ValueError(f"Elemen diagonal a[{i+1},{i+1}] harus bernilai 1, ditemukan {arr[i, i]}.")
        for j in range(i + 1, n):
            prod = arr[i, j] * arr[j, i]
            if abs(prod - 1.0) > 1e-3:
                raise ValueError(
                    f"Matriks tidak resiprokal pada pasangan ({i+1},{j+1}): "
                    f"a_ij={arr[i, j]}, a_ji={arr[j, i]}, a_ij*a_ji={prod:.6f} != 1."
                )
    return arr


def calculate_ahp(
    pairwise_matrix: Optional[Sequence[Sequence[float]]] = None,
    criteria_codes: Optional[List[str]] = None,
    expected_n: Optional[int] = None,
) -> Dict[str, Any]:
    """
    Menghitung bobot prioritas dan uji konsistensi AHP sesuai prosedur materi kuliah:
    1. Jumlah kolom matriks pairwise A.
    2. Normalisasi kolom: a_norm[i,j] = a[i,j] / col_sum[j].
    3. Bobot prioritas (w): rata-rata setiap baris matriks ternormalisasi.
    4. Weighted Sum Vector: WS = A x W.
    5. Consistency Vector: CV[i] = WS[i] / w[i].
    6. lambda_max = rata-rata(CV).
    7. CI = (lambda_max - n) / (n - 1).
    8. CR = CI / RI[n].
    9. Konsisten jika CR <= 0.10.
    """
    if pairwise_matrix is None:
        pairwise_matrix = DEFAULT_AHP_MATRIX

    A = validate_pairwise_matrix(pairwise_matrix, expected_n=expected_n)
    n = A.shape[0]

    if criteria_codes is None:
        codes = CRITERIA_CODES[:n] if n <= len(CRITERIA_CODES) else [f"C{i+1}" for i in range(n)]
    else:
        if len(criteria_codes) != n:
            raise ValueError("Panjang criteria_codes harus sama dengan ordo matriks.")
        codes = list(criteria_codes)

    # Langkah 1: Jumlah kolom
    col_sums = A.sum(axis=0)

    # Langkah 2: Normalisasi kolom
    norm_matrix = A / col_sums

    # Langkah 3: Bobot prioritas (rata-rata baris)
    weights = norm_matrix.mean(axis=1)
    weight_sum = float(weights.sum())

    # Langkah 4: Weighted Sum Vector (WS = A x W)
    weighted_sum_vector = A @ weights

    # Langkah 5: Consistency Vector (CV_i = WS_i / w_i)
    consistency_vector = weighted_sum_vector / weights

    # Langkah 6: Eigenvalue maksimum (lambda_maks)
    lambda_max = float(consistency_vector.mean())

    # Langkah 7: Consistency Index (CI)
    ci = 0.0 if n <= 1 else float((lambda_max - n) / (n - 1))

    # Langkah 8: Random Index (RI) & Consistency Ratio (CR)
    ri = SAATY_RI[n]
    cr = 0.0 if ri == 0.0 else float(ci / ri)

    # Langkah 9: Evaluasi Konsistensi (CR <= 0.10)
    is_consistent = bool(cr <= CR_THRESHOLD)
    status = "KONSISTEN" if is_consistent else "TIDAK KONSISTEN"
    message = (
        f"Penilaian pairwise comparison KONSISTEN (CR = {cr:.4f} <= {CR_THRESHOLD:.2f}) "
        "dan bobot prioritas sah digunakan untuk perankingan SAW."
        if is_consistent
        else (
            f"Penilaian pairwise comparison TIDAK KONSISTEN (CR = {cr:.4f} > {CR_THRESHOLD:.2f}). "
            "Harap perbaiki nilai perbandingan berpasangan sebelum menyimpan bobot."
        )
    )

    weights_dict = {codes[i]: float(weights[i]) for i in range(n)}
    weights_rounded_dict = {codes[i]: _round4(weights[i]) for i in range(n)}

    criteria_details = []
    for i in range(n):
        meta = CRITERIA_BY_CODE.get(codes[i], {})
        criteria_details.append(
            {
                "code": codes[i],
                "field": meta.get("field", codes[i].lower()),
                "name": meta.get("name", codes[i]),
                "category": meta.get("category", "Benefit"),
                "unit": meta.get("unit", "-"),
                "weight": float(weights[i]),
                "weight_rounded": _round4(weights[i]),
                "weight_5d": _round5(weights[i]),
                "weight_percent": round(float(weights[i]) * 100.0, 2),
                "weighted_sum": float(weighted_sum_vector[i]),
                "weighted_sum_rounded": _round4(weighted_sum_vector[i]),
                "consistency_vector": float(consistency_vector[i]),
                "consistency_vector_rounded": _round4(consistency_vector[i]),
            }
        )

    return {
        "n": n,
        "reference": LITERATURE_REFERENCE,
        "criteria_codes": codes,
        "pairwise_matrix": [[float(x) for x in row] for row in A.tolist()],
        "column_sums": [float(x) for x in col_sums.tolist()],
        "normalized_matrix": [[float(x) for x in row] for row in norm_matrix.tolist()],
        "weights": [float(x) for x in weights.tolist()],
        "weights_dict": weights_dict,
        "weights_rounded_dict": weights_rounded_dict,
        "weight_sum": weight_sum,
        "weighted_sum_vector": [float(x) for x in weighted_sum_vector.tolist()],
        "consistency_vector": [float(x) for x in consistency_vector.tolist()],
        "lambda_max": lambda_max,
        "lambda_max_rounded": _round4(lambda_max),
        "ci": ci,
        "ci_rounded": _round4(ci),
        "ri": ri,
        "cr": cr,
        "cr_rounded": _round4(cr),
        "cr_threshold": CR_THRESHOLD,
        "is_consistent": is_consistent,
        "status": status,
        "message": message,
        "criteria_details": criteria_details,
    }


def get_default_ahp_weights() -> List[float]:
    """Mengembalikan vektor bobot prioritas dari matriks AHP default (Siregar & Wulandari, 2021)."""
    return calculate_ahp(DEFAULT_AHP_MATRIX)["weights"]


# ==============================================================================
# 2. METODE PERANKINGAN: SIMPLE ADDITIVE WEIGHTING (SAW)
# ==============================================================================

def calculate_saw(
    alternatives: List[Dict[str, Any]],
    weights: Optional[Sequence[float] | Dict[str, float]] = None,
) -> Dict[str, Any]:
    """
    Menghitung perankingan alternatif menggunakan metode SAW:
    1. Matriks Keputusan X (m x 5).
    2. Normalisasi R:
       - Benefit (C2, C3, C4): r_ij = x_ij / max_i(x_ij)
       - Cost (C1, C5):        r_ij = min_i(x_ij) / x_ij
    3. Nilai Preferensi V_i = sum_j (w_j * r_ij).
    4. Perankingan dari V_i terbesar ke terkecil.
    """
    validate_alternatives(alternatives)

    if weights is None:
        w_list = get_default_ahp_weights()
    else:
        w_list = _normalize_weights_input(weights)

    w_arr = np.array(w_list, dtype=float)
    m = len(alternatives)
    n = len(CRITERIA)

    # Susun Matriks Keputusan X
    X = np.zeros((m, n), dtype=float)
    for i, alt in enumerate(alternatives):
        for j, crit in enumerate(CRITERIA):
            X[i, j] = float(alt[crit["field"]])

    # Hitung nilai ekstrem (min untuk Cost, max untuk Benefit) dan Matriks Ternormalisasi R
    R = np.zeros((m, n), dtype=float)
    extreme_values: Dict[str, Dict[str, Any]] = {}
    for j, crit in enumerate(CRITERIA):
        col = X[:, j]
        col_min = float(col.min())
        col_max = float(col.max())
        if crit["category"] == "Cost":
            R[:, j] = col_min / col
            ref_type = "min"
            ref_val = col_min
        else:
            R[:, j] = col / col_max
            ref_type = "max"
            ref_val = col_max

        extreme_values[crit["code"]] = {
            "code": crit["code"],
            "field": crit["field"],
            "name": crit["name"],
            "category": crit["category"],
            "unit": crit["unit"],
            "min": col_min,
            "max": col_max,
            "reference_type": ref_type,
            "reference_value": ref_val,
        }

    # Matriks Terbobot (w_j * r_ij) & Nilai Preferensi V_i
    weighted_R = R * w_arr
    V = weighted_R.sum(axis=1)

    rows: List[Dict[str, Any]] = []
    for i, alt in enumerate(alternatives):
        raw_vals = {CRITERIA[j]["code"]: float(X[i, j]) for j in range(n)}
        raw_fields = {CRITERIA[j]["field"]: float(X[i, j]) for j in range(n)}
        norm_vals = {CRITERIA[j]["code"]: float(R[i, j]) for j in range(n)}
        weighted_vals = {CRITERIA[j]["code"]: float(weighted_R[i, j]) for j in range(n)}
        rows.append(
            {
                "kode": str(alt["kode"]).strip(),
                "nama_alternatif": str(alt["nama_alternatif"]).strip(),
                "provider": str(alt["provider"]).strip(),
                **raw_fields,
                "raw_values": raw_vals,
                "normalized_values": norm_vals,
                "normalized_rounded": {k: _round4(v) for k, v in norm_vals.items()},
                "weighted_values": weighted_vals,
                "weighted_rounded": {k: _round4(v) for k, v in weighted_vals.items()},
                "preference_score": float(V[i]),
                "preference_score_rounded": _round4(V[i]),
            }
        )

    rankings = sorted(rows, key=lambda r: (-r["preference_score"], r["kode"]))
    for rank_idx, item in enumerate(rankings, start=1):
        item["rank"] = rank_idx

    rank_by_kode = {item["kode"]: item["rank"] for item in rankings}
    decision_rows = []
    for row in rows:
        row_copy = dict(row)
        row_copy["rank"] = rank_by_kode[row["kode"]]
        decision_rows.append(row_copy)

    top_alt = rankings[0]
    runner_up = rankings[1] if len(rankings) > 1 else None
    score_gap = (
        float(top_alt["preference_score"] - runner_up["preference_score"])
        if runner_up is not None
        else 0.0
    )

    return {
        "weights": w_list,
        "weights_dict": {CRITERIA[j]["code"]: float(w_list[j]) for j in range(n)},
        "weights_rounded_dict": {CRITERIA[j]["code"]: _round4(w_list[j]) for j in range(n)},
        "criteria_meta": CRITERIA,
        "extreme_values": extreme_values,
        "decision_rows": decision_rows,
        "rankings": rankings,
        "summary": {
            "total_alternatives": m,
            "top_alternative": {
                "kode": top_alt["kode"],
                "nama_alternatif": top_alt["nama_alternatif"],
                "provider": top_alt["provider"],
                "preference_score": top_alt["preference_score"],
                "preference_score_rounded": top_alt["preference_score_rounded"],
            },
            "runner_up": (
                {
                    "kode": runner_up["kode"],
                    "nama_alternatif": runner_up["nama_alternatif"],
                    "provider": runner_up["provider"],
                    "preference_score": runner_up["preference_score"],
                    "preference_score_rounded": runner_up["preference_score_rounded"],
                }
                if runner_up is not None
                else None
            ),
            "score_gap_top2": score_gap,
            "score_gap_top2_rounded": _round4(score_gap),
        },
    }


# ==============================================================================
# 3. DECISION ANALYSIS (WHAT-IF, SENSITIVITY & SCENARIO, GOAL SEEKING)
# ==============================================================================

def calculate_spearman_rho(
    baseline_rankings: List[Dict[str, Any]],
    comparison_rankings: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """
    Menghitung korelasi peringkat Spearman's Rho sesuai materi dosen
    (07-Evaluasi dan Analisis Keputusan.pptx, Slide 16-18):
    rho = 1 - (6 * sum(d_i^2)) / (n * (n^2 - 1))
    """
    base_map = {r["kode"]: r["rank"] for r in baseline_rankings}
    comp_map = {r["kode"]: r["rank"] for r in comparison_rankings}

    common_codes = sorted(set(base_map.keys()) & set(comp_map.keys()))
    n = len(common_codes)
    if n < 2:
        raise ValueError("Minimal 2 alternatif diperlukan untuk menghitung Spearman's Rho.")

    diffs = []
    sum_d2 = 0
    for kode in common_codes:
        r1 = base_map[kode]
        r2 = comp_map[kode]
        d = r1 - r2
        d2 = d * d
        sum_d2 += d2
        diffs.append({"kode": kode, "rank_baseline": r1, "rank_comparison": r2, "d": d, "d_squared": d2})

    rho = 1.0 - (6.0 * sum_d2) / (n * (n * n - 1))

    if abs(rho - 1.0) < 1e-12:
        interpretation = "Ranking identik (konsistensi sempurna)"
    elif rho >= 0.80:
        interpretation = "Konsistensi sangat kuat"
    elif rho >= 0.60:
        interpretation = "Konsistensi kuat"
    elif rho >= 0.40:
        interpretation = "Konsistensi sedang"
    elif rho >= 0.20:
        interpretation = "Konsistensi lemah"
    elif rho >= 0.0:
        interpretation = "Hampir tidak ada konsistensi"
    else:
        interpretation = "Ranking berlawanan"

    return {
        "n": n,
        "sum_d_squared": sum_d2,
        "rho": float(rho),
        "rho_rounded": _round4(rho),
        "interpretation": interpretation,
        "details": diffs,
    }


def run_what_if_analysis(
    alternatives: List[Dict[str, Any]],
    weights: Optional[Sequence[float] | Dict[str, float]],
    target_kode: str,
    changes: Dict[str, float],
) -> Dict[str, Any]:
    """
    What-If Analysis (Analisis 'Bagaimana Jika'):
    Mengubah nilai satu atau beberapa kriteria pada satu alternatif target dan menghitung
    dampak perubahan skor preferensi SAW serta pergeseran peringkat secara keseluruhan.
    """
    if not changes:
        raise ValueError("Parameter 'changes' tidak boleh kosong.")

    normalized_changes: Dict[str, float] = {}
    for key, val in changes.items():
        if key in CRITERIA_BY_FIELD:
            field = key
        elif key in CRITERIA_BY_CODE:
            field = CRITERIA_BY_CODE[key]["field"]
        else:
            raise ValueError(f"Kriteria '{key}' tidak dikenali.")
        num = float(val)
        crit = CRITERIA_BY_FIELD[field]
        if math.isnan(num) or math.isinf(num) or num <= 0:
            raise ValueError(f"Nilai baru untuk {field} harus > 0.")
        if crit["max_domain"] is not None and num > crit["max_domain"]:
            raise ValueError(f"Nilai baru untuk {field} melebihi batas maksimum {crit['max_domain']}.")
        normalized_changes[field] = num

    baseline_res = calculate_saw(alternatives, weights)
    base_by_kode = {r["kode"]: r for r in baseline_res["rankings"]}

    if target_kode not in base_by_kode:
        raise ValueError(f"Alternatif dengan kode '{target_kode}' tidak ditemukan.")

    modified_alts = copy.deepcopy(alternatives)
    target_before_raw: Dict[str, float] = {}
    for alt in modified_alts:
        if str(alt["kode"]).strip() == target_kode:
            for field, new_val in normalized_changes.items():
                target_before_raw[field] = float(alt[field])
                alt[field] = new_val
            break

    after_res = calculate_saw(modified_alts, weights)
    after_by_kode = {r["kode"]: r for r in after_res["rankings"]}

    before_item = base_by_kode[target_kode]
    after_item = after_by_kode[target_kode]

    score_delta = float(after_item["preference_score"] - before_item["preference_score"])
    rank_improvement = int(before_item["rank"] - after_item["rank"])

    extreme_changed = {}
    for code in CRITERIA_CODES:
        b_ref = baseline_res["extreme_values"][code]["reference_value"]
        a_ref = after_res["extreme_values"][code]["reference_value"]
        if abs(b_ref - a_ref) > 1e-9:
            extreme_changed[code] = {"before": b_ref, "after": a_ref}

    change_summary = [
        {
            "code": CRITERIA_BY_FIELD[f]["code"],
            "field": f,
            "name": CRITERIA_BY_FIELD[f]["name"],
            "unit": CRITERIA_BY_FIELD[f]["unit"],
            "before": target_before_raw[f],
            "after": normalized_changes[f],
            "delta": normalized_changes[f] - target_before_raw[f],
        }
        for f in normalized_changes
    ]

    if rank_improvement > 0:
        rank_text = f"naik {rank_improvement} posisi (Peringkat #{before_item['rank']} -> #{after_item['rank']})"
    elif rank_improvement < 0:
        rank_text = f"turun {abs(rank_improvement)} posisi (Peringkat #{before_item['rank']} -> #{after_item['rank']})"
    else:
        rank_text = f"tetap di Peringkat #{after_item['rank']}"

    interpretation = (
        f"Setelah perubahan kriteria pada {before_item['nama_alternatif']} ({target_kode}), "
        f"skor preferensi SAW berubah dari {before_item['preference_score']:.4f} menjadi "
        f"{after_item['preference_score']:.4f} (selisih {score_delta:+.4f}) dan posisi "
        f"peringkat {rank_text}. Peringkat #1 saat ini adalah "
        f"{after_res['rankings'][0]['nama_alternatif']} ({after_res['rankings'][0]['kode']}) "
        f"dengan skor {after_res['rankings'][0]['preference_score']:.4f}."
    )

    return {
        "target_kode": target_kode,
        "nama_alternatif": before_item["nama_alternatif"],
        "provider": before_item["provider"],
        "changes": change_summary,
        "before": {
            "rank": before_item["rank"],
            "preference_score": before_item["preference_score"],
            "preference_score_rounded": before_item["preference_score_rounded"],
            "raw_values": before_item["raw_values"],
            "normalized_values": before_item["normalized_rounded"],
        },
        "after": {
            "rank": after_item["rank"],
            "preference_score": after_item["preference_score"],
            "preference_score_rounded": after_item["preference_score_rounded"],
            "raw_values": after_item["raw_values"],
            "normalized_values": after_item["normalized_rounded"],
        },
        "score_delta": score_delta,
        "score_delta_rounded": _round4(score_delta),
        "rank_improvement": rank_improvement,
        "extreme_changed": extreme_changed,
        "top_1_before": baseline_res["summary"]["top_alternative"],
        "top_1_after": after_res["summary"]["top_alternative"],
        "top_10_after": after_res["rankings"][:10],
        "rankings_after": after_res["rankings"],
        "interpretation": interpretation,
    }


def get_scenario_weights(
    scenario_key: str,
    baseline_weights: Optional[Sequence[float] | Dict[str, float]] = None,
) -> Dict[str, Any]:
    """Mengambil metadata dan vektor bobot untuk preset skenario tertentu."""
    if scenario_key not in SCENARIO_PRESETS:
        raise ValueError(
            f"Skenario '{scenario_key}' tidak ditemukan. Pilihan valid: {list(SCENARIO_PRESETS.keys())}."
        )
    preset = copy.deepcopy(SCENARIO_PRESETS[scenario_key])
    if preset["weights"] is None:
        base_w = (
            _normalize_weights_input(baseline_weights)
            if baseline_weights is not None
            else get_default_ahp_weights()
        )
        preset["weights"] = {CRITERIA_CODES[i]: float(base_w[i]) for i in range(len(CRITERIA_CODES))}
    return preset


def run_sensitivity_analysis(
    alternatives: List[Dict[str, Any]],
    custom_weights: Optional[Sequence[float] | Dict[str, float]] = None,
    scenario_key: Optional[str] = None,
    baseline_weights: Optional[Sequence[float] | Dict[str, float]] = None,
) -> Dict[str, Any]:
    """
    Sensitivity & Scenario Analysis:
    Menguji perubahan bobot kriteria (via preset skenario atau slider bobot dinamis)
    terhadap ranking baseline, mendeteksi rank reversal, dan menghitung Spearman's Rho.
    """
    base_w = (
        _normalize_weights_input(baseline_weights)
        if baseline_weights is not None
        else get_default_ahp_weights()
    )
    baseline_res = calculate_saw(alternatives, base_w)

    if scenario_key is not None:
        preset = get_scenario_weights(scenario_key, base_w)
        scenario_name = preset["name"]
        scenario_desc = preset["description"]
        scen_w = _normalize_weights_input(preset["weights"])
    elif custom_weights is not None:
        scenario_name = "Simulasi Bobot Dinamis (Custom)"
        scenario_desc = "Pengujian sensitivitas dengan bobot kriteria yang diatur pengguna secara langsung."
        scen_w = _normalize_weights_input(custom_weights)
    else:
        preset = get_scenario_weights("baseline", base_w)
        scenario_name = preset["name"]
        scenario_desc = preset["description"]
        scen_w = base_w

    scenario_res = calculate_saw(alternatives, scen_w)
    spearman = calculate_spearman_rho(baseline_res["rankings"], scenario_res["rankings"])

    base_map = {r["kode"]: r for r in baseline_res["rankings"]}
    comparison_rows = []
    for item in scenario_res["rankings"]:
        b = base_map[item["kode"]]
        comparison_rows.append(
            {
                "kode": item["kode"],
                "nama_alternatif": item["nama_alternatif"],
                "provider": item["provider"],
                "baseline_rank": b["rank"],
                "scenario_rank": item["rank"],
                "rank_shift": b["rank"] - item["rank"],
                "baseline_score": b["preference_score"],
                "baseline_score_rounded": b["preference_score_rounded"],
                "scenario_score": item["preference_score"],
                "scenario_score_rounded": item["preference_score_rounded"],
                "score_delta": float(item["preference_score"] - b["preference_score"]),
                "score_delta_rounded": _round4(item["preference_score"] - b["preference_score"]),
            }
        )

    top1_base = baseline_res["rankings"][0]
    top1_scen = scenario_res["rankings"][0]
    rank_reversal_top1 = top1_base["kode"] != top1_scen["kode"]

    top5_base_codes = [r["kode"] for r in baseline_res["rankings"][:5]]
    top5_scen_codes = [r["kode"] for r in scenario_res["rankings"][:5]]
    rank_reversal_top5 = top5_base_codes != top5_scen_codes

    if rank_reversal_top1:
        interpretation = (
            f"Terjadi RANK REVERSAL pada Peringkat #1! Pada {scenario_name}, "
            f"{top1_scen['nama_alternatif']} ({top1_scen['kode']}, skor {top1_scen['preference_score']:.4f}) "
            f"menggeser {top1_base['nama_alternatif']} ({top1_base['kode']}, kini peringkat "
            f"#{next(r['scenario_rank'] for r in comparison_rows if r['kode'] == top1_base['kode'])}). "
            f"Korelasi peringkat Spearman rho = {spearman['rho']:.4f} ({spearman['interpretation']})."
        )
    else:
        interpretation = (
            f"Peringkat #1 TETAP ROBUST pada {scenario_name}: "
            f"{top1_scen['nama_alternatif']} ({top1_scen['kode']}) tetap unggul dengan skor "
            f"{top1_scen['preference_score']:.4f}. "
            f"Korelasi peringkat Spearman rho = {spearman['rho']:.4f} ({spearman['interpretation']})."
        )

    return {
        "scenario_key": scenario_key or "custom",
        "scenario_name": scenario_name,
        "scenario_description": scenario_desc,
        "baseline_weights": {CRITERIA_CODES[i]: float(base_w[i]) for i in range(len(CRITERIA_CODES))},
        "scenario_weights": {CRITERIA_CODES[i]: float(scen_w[i]) for i in range(len(CRITERIA_CODES))},
        "rank_reversal_top1": rank_reversal_top1,
        "rank_reversal_top5": rank_reversal_top5,
        "spearman": {
            "rho": spearman["rho"],
            "rho_rounded": spearman["rho_rounded"],
            "sum_d_squared": spearman["sum_d_squared"],
            "interpretation": spearman["interpretation"],
        },
        "top_1_baseline": baseline_res["summary"]["top_alternative"],
        "top_1_scenario": scenario_res["summary"]["top_alternative"],
        "top_10_comparison": comparison_rows[:10],
        "all_comparison": comparison_rows,
        "interpretation": interpretation,
    }


def run_all_scenarios(
    alternatives: List[Dict[str, Any]],
    baseline_weights: Optional[Sequence[float] | Dict[str, float]] = None,
) -> Dict[str, Dict[str, Any]]:
    """Menjalankan seluruh preset skenario sekaligus untuk laporan & perbandingan."""
    results = {}
    for key in SCENARIO_PRESETS:
        results[key] = run_sensitivity_analysis(
            alternatives=alternatives,
            scenario_key=key,
            baseline_weights=baseline_weights,
        )
    return results


def run_goal_seeking(
    alternatives: List[Dict[str, Any]],
    weights: Optional[Sequence[float] | Dict[str, float]] = None,
    target_kode: Optional[str] = None,
    criterion_field: str = "c1_harga_bulanan",
    rival_kode: Optional[str] = None,
    win_margin: float = 0.0001,
) -> Dict[str, Any]:
    """
    Goal Seeking (Pencarian Target Input) sesuai materi dosen
    (07-Evaluasi dan Analisis Keputusan.pptx, Slide 28-29):
    Menghitung nilai target suatu kriteria pada alternatif 'target_kode' (default: Peringkat #2)
    agar skor preferensi SAW-nya menyamai / melampaui 'rival_kode' (default: Peringkat #1)
    tanpa mengubah bobot kriteria.

    Menangani secara eksak dua rezim matematis SAW untuk kriteria Cost (C1, C5)
    maupun Benefit (C2, C3, C4):
    - Rezim 1: Nilai target masih berada dalam rentang [min, max] global saat ini.
    - Rezim 2: Nilai target menembus min (Cost) atau max (Benefit) global sehingga
               nilai normalisasi rival ikut bergeser secara proporsional.
    """
    if criterion_field in CRITERIA_BY_FIELD:
        crit = CRITERIA_BY_FIELD[criterion_field]
    elif criterion_field in CRITERIA_BY_CODE:
        crit = CRITERIA_BY_CODE[criterion_field]
    else:
        raise ValueError(f"Kriteria '{criterion_field}' tidak dikenali.")

    field = crit["field"]
    code = crit["code"]
    category = crit["category"]

    saw_res = calculate_saw(alternatives, weights)
    rankings = saw_res["rankings"]
    by_kode = {r["kode"]: r for r in rankings}

    if rival_kode is None:
        rival = rankings[0]
        rival_kode = rival["kode"]
    else:
        if rival_kode not in by_kode:
            raise ValueError(f"Alternatif rival '{rival_kode}' tidak ditemukan.")
        rival = by_kode[rival_kode]

    if target_kode is None:
        if len(rankings) < 2:
            raise ValueError("Minimal 2 alternatif diperlukan untuk Goal Seeking.")
        target = rankings[1] if rankings[0]["kode"] == rival_kode else rankings[0]
        target_kode = target["kode"]
    else:
        if target_kode not in by_kode:
            raise ValueError(f"Alternatif target '{target_kode}' tidak ditemukan.")
        target = by_kode[target_kode]

    if target_kode == rival_kode:
        raise ValueError("Alternatif target dan rival tidak boleh sama.")

    w_k = saw_res["weights_dict"][code]
    if w_k <= 0:
        raise ValueError(f"Bobot kriteria {code} bernilai 0, tidak dapat digunakan untuk Goal Seeking.")

    v_target = target["preference_score"]
    v_rival = rival["preference_score"]
    delta_v = v_rival - v_target

    x_target_curr = target["raw_values"][code]
    x_rival_curr = rival["raw_values"][code]
    r_target_curr = target["normalized_values"][code]

    if delta_v < 0:
        return {
            "feasible": True,
            "already_ahead": True,
            "target_kode": target_kode,
            "target_nama": target["nama_alternatif"],
            "target_rank_before": target["rank"],
            "rival_kode": rival_kode,
            "rival_nama": rival["nama_alternatif"],
            "rival_rank_before": rival["rank"],
            "criterion": crit,
            "weight_k": w_k,
            "current_value": x_target_curr,
            "breakeven_value": x_target_curr,
            "recommended_value": x_target_curr,
            "delta_value": 0.0,
            "delta_percent": 0.0,
            "score_gap_needed": 0.0,
            "normalized_needed": r_target_curr,
            "regime": "already_ahead",
            "verification": None,
            "interpretation": (
                f"{target['nama_alternatif']} ({target_kode}, skor {v_target:.4f}) "
                f"sudah memiliki skor lebih tinggi dibanding {rival['nama_alternatif']} "
                f"({rival_kode}, skor {v_rival:.4f})."
            ),
        }

    other_target = v_target - w_k * r_target_curr
    other_rival = v_rival - w_k * rival["normalized_values"][code]

    other_col_vals = [float(a[field]) for a in alternatives if str(a["kode"]).strip() != target_kode]
    global_min_curr = saw_res["extreme_values"][code]["min"]
    global_max_curr = saw_res["extreme_values"][code]["max"]
    other_min = min(other_col_vals) if other_col_vals else x_target_curr
    other_max = max(other_col_vals) if other_col_vals else x_target_curr

    r_needed_breakeven = r_target_curr + (delta_v / w_k)
    r_needed_win = r_target_curr + ((delta_v + win_margin) / w_k)

    feasible = True
    reason_infeasible = ""
    regime = "within_bounds"
    breakeven_val: Optional[float] = None
    recommended_val: Optional[float] = None

    if category == "Cost":
        if r_needed_breakeven <= 1.0:
            if x_target_curr <= other_min + 1e-12:
                regime = "exceeds_global_extreme"
            else:
                regime = "within_bounds"
                breakeven_val = global_min_curr / r_needed_breakeven
                if r_needed_win <= 1.0:
                    recommended_val = global_min_curr / r_needed_win
                else:
                    gap_other = other_rival - other_target
                    if gap_other + win_margin >= w_k:
                        feasible = False
                        reason_infeasible = (
                            f"Selisih skor kriteria lain ({gap_other:.4f}) terlalu besar untuk ditutup "
                            f"hanya dengan menurunkan {crit['name']}."
                        )
                    else:
                        recommended_val = x_rival_curr * (1.0 - (gap_other + win_margin) / w_k)
        else:
            regime = "exceeds_global_extreme"

        if regime == "exceeds_global_extreme":
            gap_other = other_rival - other_target
            if gap_other >= w_k:
                feasible = False
                reason_infeasible = (
                    f"Tidak mungkin menyalip hanya lewat {crit['name']} (bobot {w_k:.4f}): "
                    f"defisit skor pada kriteria lain ({gap_other:.4f}) melebihi bobot maksimum {code}."
                )
            else:
                breakeven_val = x_rival_curr * (1.0 - gap_other / w_k)
                if gap_other + win_margin < w_k:
                    recommended_val = x_rival_curr * (1.0 - (gap_other + win_margin) / w_k)
                else:
                    recommended_val = breakeven_val * 0.995

        if feasible and breakeven_val is not None:
            if breakeven_val <= 0 or (recommended_val is not None and recommended_val <= 0):
                feasible = False
                reason_infeasible = f"Nilai target {crit['name']} harus <= 0 (tidak realistis secara fisik)."

    else:
        if r_needed_breakeven <= 1.0:
            if x_target_curr >= other_max - 1e-12:
                regime = "exceeds_global_extreme"
            else:
                regime = "within_bounds"
                breakeven_val = r_needed_breakeven * global_max_curr
                if r_needed_win <= 1.0:
                    recommended_val = r_needed_win * global_max_curr
                else:
                    gap_other = other_rival - other_target
                    denom = w_k - (gap_other + win_margin)
                    if denom <= 0:
                        feasible = False
                        reason_infeasible = (
                            f"Selisih skor kriteria lain terlalu besar untuk ditutup lewat {crit['name']}."
                        )
                    else:
                        recommended_val = (w_k * x_rival_curr) / denom
        else:
            regime = "exceeds_global_extreme"

        if regime == "exceeds_global_extreme":
            gap_other = other_rival - other_target
            denom_be = w_k - gap_other
            if denom_be <= 0:
                feasible = False
                reason_infeasible = (
                    f"Tidak mungkin menyalip hanya lewat {crit['name']} (bobot {w_k:.4f}): "
                    f"defisit skor pada kriteria lain ({gap_other:.4f}) >= bobot {code}."
                )
            else:
                breakeven_val = (w_k * x_rival_curr) / denom_be
                denom_win = w_k - (gap_other + win_margin)
                recommended_val = (
                    (w_k * x_rival_curr) / denom_win if denom_win > 0 else breakeven_val * 1.01
                )

        if feasible and crit["max_domain"] is not None and breakeven_val is not None:
            if breakeven_val > crit["max_domain"]:
                feasible = False
                reason_infeasible = (
                    f"Nilai {crit['name']} yang dibutuhkan ({breakeven_val:.2f}) melebihi batas "
                    f"maksimum domain ({crit['max_domain']} {crit['unit']})."
                )
            elif recommended_val is not None and recommended_val > crit["max_domain"]:
                recommended_val = min(crit["max_domain"], (breakeven_val + crit["max_domain"]) / 2.0)

    verification = None
    if feasible and recommended_val is not None and breakeven_val is not None:
        if field in ("c1_harga_bulanan", "c5_biaya_registrasi"):
            rec_clean = math.floor(recommended_val / 100.0) * 100.0
            if rec_clean <= 0:
                rec_clean = math.floor(recommended_val)
            recommended_val = float(rec_clean)
        elif field == "c3_kecepatan":
            recommended_val = round(math.ceil(recommended_val * 10.0) / 10.0, 1)
        elif field in ("c2_area", "c4_tv_kabel"):
            recommended_val = min(100.0, round(math.ceil(recommended_val * 10.0) / 10.0, 1))

        sim = run_what_if_analysis(
            alternatives=alternatives,
            weights=weights,
            target_kode=target_kode,
            changes={field: recommended_val},
        )
        sim_by_kode = {r["kode"]: r for r in sim["rankings_after"]}
        target_after = sim_by_kode[target_kode]
        rival_after = sim_by_kode[rival_kode]
        overtook = target_after["preference_score"] > rival_after["preference_score"]

        verification = {
            "target_rank_after": target_after["rank"],
            "target_score_after": target_after["preference_score"],
            "target_score_after_rounded": target_after["preference_score_rounded"],
            "rival_rank_after": rival_after["rank"],
            "rival_score_after": rival_after["preference_score"],
            "rival_score_after_rounded": rival_after["preference_score_rounded"],
            "overtook_rival": overtook,
            "new_rank_1": sim["top_1_after"],
        }

        delta_val = recommended_val - x_target_curr
        delta_pct = (delta_val / x_target_curr) * 100.0
        arah = "diturunkan" if category == "Cost" else "dinaikkan"
        interpretation = (
            f"Agar {target['nama_alternatif']} ({target_kode}, Peringkat #{target['rank']}, "
            f"skor {v_target:.4f}) melampaui {rival['nama_alternatif']} ({rival_kode}, "
            f"Peringkat #{rival['rank']}, skor {v_rival:.4f}), nilai {crit['name']} ({code}) "
            f"harus {arah} dari {x_target_curr:,.2f} menjadi {recommended_val:,.2f} "
            f"(titik impas: {breakeven_val:,.2f}, perubahan {delta_val:+,.2f} atau {delta_pct:+.2f}%). "
            f"Verifikasi simulasi SAW: skor baru {target_kode} = {target_after['preference_score']:.4f} "
            f"(Peringkat #{target_after['rank']}) vs {rival_kode} = {rival_after['preference_score']:.4f} "
            f"(Peringkat #{rival_after['rank']})."
        )
    else:
        delta_val = None
        delta_pct = None
        interpretation = (
            f"Target Goal Seeking tidak layak dicapai hanya dengan mengubah {crit['name']} ({code}): "
            f"{reason_infeasible}"
        )

    return {
        "feasible": feasible,
        "already_ahead": False,
        "reason_infeasible": reason_infeasible if not feasible else None,
        "target_kode": target_kode,
        "target_nama": target["nama_alternatif"],
        "target_rank_before": target["rank"],
        "target_score_before": v_target,
        "target_score_before_rounded": _round4(v_target),
        "rival_kode": rival_kode,
        "rival_nama": rival["nama_alternatif"],
        "rival_rank_before": rival["rank"],
        "rival_score_before": v_rival,
        "rival_score_before_rounded": _round4(v_rival),
        "criterion": crit,
        "weight_k": w_k,
        "weight_k_rounded": _round4(w_k),
        "score_gap_needed": float(delta_v),
        "score_gap_needed_rounded": _round4(delta_v),
        "normalized_current": r_target_curr,
        "normalized_needed": float(r_needed_breakeven),
        "current_value": x_target_curr,
        "breakeven_value": float(breakeven_val) if breakeven_val is not None else None,
        "recommended_value": float(recommended_val) if recommended_val is not None else None,
        "delta_value": float(delta_val) if delta_val is not None else None,
        "delta_percent": round(float(delta_pct), 2) if delta_pct is not None else None,
        "regime": regime,
        "verification": verification,
        "interpretation": interpretation,
    }
