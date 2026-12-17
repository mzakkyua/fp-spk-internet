//! Subsistem Manajemen Model (MADM Engine) — Rust f64
//! SPK Pemilihan Provider Internet Rumah (Topik 12)
//!
//! Kriteria & Matriks Pairwise Comparison default mengacu pada:
//! Siregar & Wulandari (2021), Jurnal Ilmu Komputer dan Informatika, Vol. 2 No. 2, hal. 177-186.
//!
//! Metode eksklusif sesuai rubrik EAS SPK:
//! 1. Analytical Hierarchy Process (AHP) — pembobotan 5x5 & uji konsistensi CR <= 0.10
//! 2. Simple Additive Weighting (SAW) — normalisasi Benefit/Cost & perankingan
//! 3. Decision Analysis — What-If, Sensitivity/Scenario (Spearman's Rho), dan Goal Seeking

use serde::{Deserialize, Serialize};
use std::collections::{BTreeMap, HashMap, HashSet};

pub const LITERATURE_REFERENCE: &str =
    "Siregar & Wulandari (2021), \"Penentuan Provider Internet Tepat di Lingkungan \
     Pemukiman Padat Penduduk Menggunakan Analytical Hierarchy Process\", \
     Jurnal Ilmu Komputer dan Informatika, Vol. 2 No. 2, hal. 177-186.";

pub const CR_THRESHOLD: f64 = 0.10;
pub const SAATY_MIN: f64 = 1.0 / 9.0;
pub const SAATY_MAX: f64 = 9.0;

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CriterionMeta {
    pub code: String,
    pub field: String,
    pub name: String,
    pub category: String, // "Cost" | "Benefit"
    pub unit: String,
    pub min_domain: f64,
    pub max_domain: Option<f64>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Alternative {
    pub kode: String,
    pub nama_alternatif: String,
    pub provider: String,
    pub c1_harga_bulanan: f64,
    pub c2_area: f64,
    pub c3_kecepatan: f64,
    pub c4_tv_kabel: f64,
    pub c5_biaya_registrasi: f64,
}

impl Alternative {
    pub fn value_by_index(&self, idx: usize) -> f64 {
        match idx {
            0 => self.c1_harga_bulanan,
            1 => self.c2_area,
            2 => self.c3_kecepatan,
            3 => self.c4_tv_kabel,
            4 => self.c5_biaya_registrasi,
            _ => 0.0,
        }
    }

    pub fn set_by_index(&mut self, idx: usize, val: f64) {
        match idx {
            0 => self.c1_harga_bulanan = val,
            1 => self.c2_area = val,
            2 => self.c3_kecepatan = val,
            3 => self.c4_tv_kabel = val,
            4 => self.c5_biaya_registrasi = val,
            _ => {}
        }
    }
}

pub fn criteria_list() -> Vec<CriterionMeta> {
    vec![
        CriterionMeta {
            code: "C1".into(),
            field: "c1_harga_bulanan".into(),
            name: "Harga Bulanan".into(),
            category: "Cost".into(),
            unit: "Rupiah/bulan (Rp)".into(),
            min_domain: 1.0,
            max_domain: None,
        },
        CriterionMeta {
            code: "C2".into(),
            field: "c2_area".into(),
            name: "Area yang Didukung".into(),
            category: "Benefit".into(),
            unit: "Skor Cakupan Wilayah (1-100)".into(),
            min_domain: 1.0,
            max_domain: Some(100.0),
        },
        CriterionMeta {
            code: "C3".into(),
            field: "c3_kecepatan".into(),
            name: "Kecepatan Internet".into(),
            category: "Benefit".into(),
            unit: "Mbps".into(),
            min_domain: 1.0,
            max_domain: None,
        },
        CriterionMeta {
            code: "C4".into(),
            field: "c4_tv_kabel".into(),
            name: "Ketersediaan TV Kabel".into(),
            category: "Benefit".into(),
            unit: "Skor Layanan TV Kabel (1-100)".into(),
            min_domain: 1.0,
            max_domain: Some(100.0),
        },
        CriterionMeta {
            code: "C5".into(),
            field: "c5_biaya_registrasi".into(),
            name: "Biaya Registrasi".into(),
            category: "Cost".into(),
            unit: "Rupiah (Rp)".into(),
            min_domain: 1.0,
            max_domain: None,
        },
    ]
}

pub fn saaty_ri(n: usize) -> Option<f64> {
    match n {
        1 => Some(0.00),
        2 => Some(0.00),
        3 => Some(0.58),
        4 => Some(0.90),
        5 => Some(1.12),
        6 => Some(1.24),
        7 => Some(1.32),
        8 => Some(1.41),
        9 => Some(1.45),
        10 => Some(1.49),
        _ => None,
    }
}

pub fn default_ahp_matrix() -> Vec<Vec<f64>> {
    vec![
        vec![1.0, 1.66834, 1.82552, 4.72266, 2.76663],
        vec![1.0 / 1.66834, 1.0, 2.73227, 4.17233, 3.10575],
        vec![1.0 / 1.82552, 1.0 / 2.73227, 1.0, 5.13105, 3.32902],
        vec![1.0 / 4.72266, 1.0 / 4.17233, 1.0 / 5.13105, 1.0, 1.38985],
        vec![1.0 / 2.76663, 1.0 / 3.10575, 1.0 / 3.32902, 1.0 / 1.38985, 1.0],
    ]
}

fn round_n(val: f64, decimals: i32) -> f64 {
    let factor = 10_f64.powi(decimals);
    (val * factor).round() / factor
}

fn round4(val: f64) -> f64 {
    round_n(val, 4)
}

fn round5(val: f64) -> f64 {
    round_n(val, 5)
}

fn criterion_index(key: &str) -> Result<usize, String> {
    match key {
        "C1" | "c1_harga_bulanan" => Ok(0),
        "C2" | "c2_area" => Ok(1),
        "C3" | "c3_kecepatan" => Ok(2),
        "C4" | "c4_tv_kabel" => Ok(3),
        "C5" | "c5_biaya_registrasi" => Ok(4),
        _ => Err(format!("Kriteria '{}' tidak dikenali.", key)),
    }
}

fn format_comma_2(val: f64) -> String {
    let sign = if val < 0.0 { "-" } else { "" };
    let abs = val.abs();
    let s = format!("{:.2}", abs);
    let mut parts = s.split('.');
    let int_part = parts.next().unwrap_or("0");
    let frac_part = parts.next().unwrap_or("00");
    let chars: Vec<char> = int_part.chars().collect();
    let mut grouped = String::new();
    for (i, ch) in chars.iter().enumerate() {
        if i > 0 && (chars.len() - i) % 3 == 0 {
            grouped.push(',');
        }
        grouped.push(*ch);
    }
    format!("{}{}.{}", sign, grouped, frac_part)
}

pub fn normalize_weights(weights: &[f64]) -> Result<Vec<f64>, String> {
    if weights.len() != 5 {
        return Err(format!(
            "Jumlah bobot harus tepat 5, diterima {}.",
            weights.len()
        ));
    }
    for &w in weights {
        if w.is_nan() || w.is_infinite() || w < 0.0 {
            return Err("Seluruh nilai bobot harus berupa angka valid >= 0.".into());
        }
    }
    let total: f64 = weights.iter().sum();
    if total <= 0.0 {
        return Err("Total bobot harus lebih besar dari 0.".into());
    }
    if (total - 1.0).abs() > 0.01 {
        return Err(format!(
            "Total bobot harus berjumlah 1.0 (100%), saat ini {:.6}.",
            total
        ));
    }
    if (total - 1.0).abs() > 1e-12 {
        Ok(weights.iter().map(|w| w / total).collect())
    } else {
        Ok(weights.to_vec())
    }
}

pub fn validate_alternatives(alternatives: &[Alternative]) -> Result<(), String> {
    if alternatives.is_empty() {
        return Err("Daftar alternatif tidak boleh kosong.".into());
    }
    let crits = criteria_list();
    let mut seen: HashSet<String> = HashSet::new();
    for (idx, alt) in alternatives.iter().enumerate() {
        let kode = alt.kode.trim().to_uppercase();
        if kode.is_empty() || kode.len() > 20 || !kode.chars().all(|c| c.is_ascii_alphanumeric() || c == '-' || c == '_') {
            return Err(format!(
                "Baris ke-{}: kode '{}' hanya boleh berisi huruf, angka, '-' atau '_' (1-20 karakter).",
                idx + 1,
                alt.kode
            ));
        }
        if alt.nama_alternatif.trim().is_empty() {
            return Err(format!("Baris ke-{}: nama_alternatif tidak boleh kosong.", idx + 1));
        }
        if alt.provider.trim().is_empty() {
            return Err(format!("Baris ke-{}: provider tidak boleh kosong.", idx + 1));
        }
        if !seen.insert(kode.clone()) {
            return Err(format!("Kode alternatif duplikat terdeteksi: '{}'.", kode));
        }
        for (j, crit) in crits.iter().enumerate() {
            let v = alt.value_by_index(j);
            if v.is_nan() || v.is_infinite() || v <= 0.0 {
                return Err(format!(
                    "Alternatif '{}': kolom '{}' harus lebih besar dari 0 (ditemukan {}).",
                    kode, crit.field, v
                ));
            }
            if let Some(max_d) = crit.max_domain {
                if v > max_d {
                    return Err(format!(
                        "Alternatif '{}': kolom '{}' melebihi batas maksimum {} ({}).",
                        kode, crit.field, max_d, v
                    ));
                }
            }
        }
    }
    Ok(())
}

// ============================================================================
// 1. ANALYTICAL HIERARCHY PROCESS (AHP)
// ============================================================================

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AhpCriterionDetail {
    pub code: String,
    pub field: String,
    pub name: String,
    pub category: String,
    pub unit: String,
    pub weight: f64,
    pub weight_rounded: f64,
    pub weight_5d: f64,
    pub weight_percent: f64,
    pub weighted_sum: f64,
    pub weighted_sum_rounded: f64,
    pub consistency_vector: f64,
    pub consistency_vector_rounded: f64,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AhpResult {
    pub n: usize,
    pub reference: String,
    pub criteria_codes: Vec<String>,
    pub pairwise_matrix: Vec<Vec<f64>>,
    pub column_sums: Vec<f64>,
    pub normalized_matrix: Vec<Vec<f64>>,
    pub weights: Vec<f64>,
    pub weights_dict: BTreeMap<String, f64>,
    pub weights_rounded_dict: BTreeMap<String, f64>,
    pub weight_sum: f64,
    pub weighted_sum_vector: Vec<f64>,
    pub consistency_vector: Vec<f64>,
    pub lambda_max: f64,
    pub lambda_max_rounded: f64,
    pub ci: f64,
    pub ci_rounded: f64,
    pub ri: f64,
    pub cr: f64,
    pub cr_rounded: f64,
    pub cr_threshold: f64,
    pub is_consistent: bool,
    pub status: String,
    pub message: String,
    pub criteria_details: Vec<AhpCriterionDetail>,
}

pub fn validate_pairwise_matrix(matrix: &[Vec<f64>], expected_n: Option<usize>) -> Result<(), String> {
    let n = matrix.len();
    if n == 0 || matrix.iter().any(|row| row.len() != n) {
        return Err("Matriks pairwise comparison harus berbentuk persegi (n x n).".into());
    }
    if let Some(exp) = expected_n {
        if n != exp {
            return Err(format!(
                "Ordo matriks AHP harus tepat {}x{}, diterima {}x{}.",
                exp, exp, n, n
            ));
        }
    }
    if !(1..=10).contains(&n) {
        return Err("Ordo matriks AHP harus antara 1 hingga 10 sesuai tabel RI Saaty.".into());
    }
    for i in 0..n {
        for j in 0..n {
            let v = matrix[i][j];
            if v.is_nan() || v.is_infinite() || v <= 0.0 {
                return Err("Seluruh elemen matriks pairwise harus berupa bilangan positif (> 0).".into());
            }
            if v < SAATY_MIN - 1e-4 || v > SAATY_MAX + 1e-4 {
                return Err(
                    "Seluruh elemen matriks pairwise harus berada dalam rentang Skala Saaty (1/9 hingga 9)."
                        .into(),
                );
            }
        }
        if (matrix[i][i] - 1.0).abs() > 1e-4 {
            return Err(format!(
                "Elemen diagonal a[{},{}] harus bernilai 1, ditemukan {}.",
                i + 1,
                i + 1,
                matrix[i][i]
            ));
        }
        for j in (i + 1)..n {
            let prod = matrix[i][j] * matrix[j][i];
            if (prod - 1.0).abs() > 1e-3 {
                return Err(format!(
                    "Matriks tidak resiprokal pada pasangan ({},{}): a_ij={}, a_ji={}, hasil kali={:.6} != 1.",
                    i + 1,
                    j + 1,
                    matrix[i][j],
                    matrix[j][i],
                    prod
                ));
            }
        }
    }
    Ok(())
}

pub fn calculate_ahp(matrix: Option<&[Vec<f64>]>, expected_n: Option<usize>) -> Result<AhpResult, String> {
    let default_m = default_ahp_matrix();
    let a = matrix.unwrap_or(&default_m);
    validate_pairwise_matrix(a, expected_n)?;
    let n = a.len();
    let crits = criteria_list();
    let codes: Vec<String> = (0..n)
        .map(|i| {
            crits
                .get(i)
                .map(|c| c.code.clone())
                .unwrap_or_else(|| format!("C{}", i + 1))
        })
        .collect();

    // 1. Jumlah kolom
    let mut col_sums = vec![0.0_f64; n];
    for j in 0..n {
        for row in a.iter().take(n) {
            col_sums[j] += row[j];
        }
    }

    // 2. Normalisasi kolom
    let mut norm_matrix = vec![vec![0.0_f64; n]; n];
    for i in 0..n {
        for j in 0..n {
            norm_matrix[i][j] = a[i][j] / col_sums[j];
        }
    }

    // 3. Bobot prioritas (rata-rata baris)
    let weights: Vec<f64> = norm_matrix
        .iter()
        .map(|row| row.iter().sum::<f64>() / (n as f64))
        .collect();
    let weight_sum: f64 = weights.iter().sum();

    // 4. Weighted Sum Vector (WS = A * W)
    let mut ws = vec![0.0_f64; n];
    for i in 0..n {
        for j in 0..n {
            ws[i] += a[i][j] * weights[j];
        }
    }

    // 5. Consistency Vector (CV_i = WS_i / w_i)
    let cv: Vec<f64> = (0..n).map(|i| ws[i] / weights[i]).collect();

    // 6. lambda_max = mean(CV)
    let lambda_max = cv.iter().sum::<f64>() / (n as f64);

    // 7. CI = (lambda_max - n) / (n - 1)
    let ci = if n <= 1 {
        0.0
    } else {
        (lambda_max - (n as f64)) / ((n - 1) as f64)
    };

    // 8. RI & CR = CI / RI
    let ri = saaty_ri(n).ok_or_else(|| format!("RI Saaty tidak tersedia untuk n={}.", n))?;
    let cr = if ri == 0.0 { 0.0 } else { ci / ri };

    // 9. Status konsistensi
    let is_consistent = cr <= CR_THRESHOLD;
    let status = if is_consistent {
        "KONSISTEN".to_string()
    } else {
        "TIDAK KONSISTEN".to_string()
    };
    let message = if is_consistent {
        format!(
            "Penilaian pairwise comparison KONSISTEN (CR = {:.4} <= {:.2}) dan bobot prioritas sah digunakan untuk perankingan SAW.",
            cr, CR_THRESHOLD
        )
    } else {
        format!(
            "Penilaian pairwise comparison TIDAK KONSISTEN (CR = {:.4} > {:.2}). Harap perbaiki nilai perbandingan berpasangan sebelum menyimpan bobot.",
            cr, CR_THRESHOLD
        )
    };

    let mut weights_dict = BTreeMap::new();
    let mut weights_rounded_dict = BTreeMap::new();
    let mut criteria_details = Vec::with_capacity(n);

    for i in 0..n {
        weights_dict.insert(codes[i].clone(), weights[i]);
        weights_rounded_dict.insert(codes[i].clone(), round4(weights[i]));
        let meta = crits.get(i);
        criteria_details.push(AhpCriterionDetail {
            code: codes[i].clone(),
            field: meta.map(|m| m.field.clone()).unwrap_or_else(|| codes[i].to_lowercase()),
            name: meta.map(|m| m.name.clone()).unwrap_or_else(|| codes[i].clone()),
            category: meta.map(|m| m.category.clone()).unwrap_or_else(|| "Benefit".into()),
            unit: meta.map(|m| m.unit.clone()).unwrap_or_else(|| "-".into()),
            weight: weights[i],
            weight_rounded: round4(weights[i]),
            weight_5d: round5(weights[i]),
            weight_percent: round_n(weights[i] * 100.0, 2),
            weighted_sum: ws[i],
            weighted_sum_rounded: round4(ws[i]),
            consistency_vector: cv[i],
            consistency_vector_rounded: round4(cv[i]),
        });
    }

    Ok(AhpResult {
        n,
        reference: LITERATURE_REFERENCE.to_string(),
        criteria_codes: codes,
        pairwise_matrix: a.to_vec(),
        column_sums: col_sums,
        normalized_matrix: norm_matrix,
        weights,
        weights_dict,
        weights_rounded_dict,
        weight_sum,
        weighted_sum_vector: ws,
        consistency_vector: cv,
        lambda_max,
        lambda_max_rounded: round4(lambda_max),
        ci,
        ci_rounded: round4(ci),
        ri,
        cr,
        cr_rounded: round4(cr),
        cr_threshold: CR_THRESHOLD,
        is_consistent,
        status,
        message,
        criteria_details,
    })
}

pub fn default_ahp_weights() -> Vec<f64> {
    calculate_ahp(None, Some(5))
        .expect("Default AHP matrix Siregar & Wulandari (2021) must be valid")
        .weights
}

// ============================================================================
// 2. SIMPLE ADDITIVE WEIGHTING (SAW)
// ============================================================================

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ExtremeValue {
    pub code: String,
    pub field: String,
    pub name: String,
    pub category: String,
    pub unit: String,
    pub min: f64,
    pub max: f64,
    pub reference_type: String,
    pub reference_value: f64,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SawRow {
    pub rank: usize,
    pub kode: String,
    pub nama_alternatif: String,
    pub provider: String,
    pub c1_harga_bulanan: f64,
    pub c2_area: f64,
    pub c3_kecepatan: f64,
    pub c4_tv_kabel: f64,
    pub c5_biaya_registrasi: f64,
    pub raw_values: BTreeMap<String, f64>,
    pub normalized_values: BTreeMap<String, f64>,
    pub normalized_rounded: BTreeMap<String, f64>,
    pub weighted_values: BTreeMap<String, f64>,
    pub weighted_rounded: BTreeMap<String, f64>,
    pub preference_score: f64,
    pub preference_score_rounded: f64,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct TopAltSummary {
    pub kode: String,
    pub nama_alternatif: String,
    pub provider: String,
    pub preference_score: f64,
    pub preference_score_rounded: f64,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SawSummary {
    pub total_alternatives: usize,
    pub top_alternative: TopAltSummary,
    pub runner_up: Option<TopAltSummary>,
    pub score_gap_top2: f64,
    pub score_gap_top2_rounded: f64,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SawResult {
    pub weights: Vec<f64>,
    pub weights_dict: BTreeMap<String, f64>,
    pub weights_rounded_dict: BTreeMap<String, f64>,
    pub criteria_meta: Vec<CriterionMeta>,
    pub extreme_values: BTreeMap<String, ExtremeValue>,
    pub decision_rows: Vec<SawRow>,
    pub rankings: Vec<SawRow>,
    pub summary: SawSummary,
}

pub fn calculate_saw(alternatives: &[Alternative], weights: Option<&[f64]>) -> Result<SawResult, String> {
    validate_alternatives(alternatives)?;
    let w = match weights {
        Some(ws) => normalize_weights(ws)?,
        None => default_ahp_weights(),
    };
    let crits = criteria_list();
    let m = alternatives.len();

    let mut mins = [f64::INFINITY; 5];
    let mut maxs = [f64::NEG_INFINITY; 5];
    for alt in alternatives {
        for j in 0..5 {
            let v = alt.value_by_index(j);
            if v < mins[j] {
                mins[j] = v;
            }
            if v > maxs[j] {
                maxs[j] = v;
            }
        }
    }

    let mut extreme_values = BTreeMap::new();
    for (j, crit) in crits.iter().enumerate() {
        let is_cost = crit.category == "Cost";
        extreme_values.insert(
            crit.code.clone(),
            ExtremeValue {
                code: crit.code.clone(),
                field: crit.field.clone(),
                name: crit.name.clone(),
                category: crit.category.clone(),
                unit: crit.unit.clone(),
                min: mins[j],
                max: maxs[j],
                reference_type: if is_cost { "min".into() } else { "max".into() },
                reference_value: if is_cost { mins[j] } else { maxs[j] },
            },
        );
    }

    let mut rows: Vec<SawRow> = Vec::with_capacity(m);
    for alt in alternatives {
        let mut raw_values = BTreeMap::new();
        let mut normalized_values = BTreeMap::new();
        let mut normalized_rounded = BTreeMap::new();
        let mut weighted_values = BTreeMap::new();
        let mut weighted_rounded = BTreeMap::new();
        let mut pref = 0.0_f64;

        for (j, crit) in crits.iter().enumerate() {
            let x = alt.value_by_index(j);
            let r = if crit.category == "Cost" {
                mins[j] / x
            } else {
                x / maxs[j]
            };
            let wr = w[j] * r;
            pref += wr;
            raw_values.insert(crit.code.clone(), x);
            normalized_values.insert(crit.code.clone(), r);
            normalized_rounded.insert(crit.code.clone(), round4(r));
            weighted_values.insert(crit.code.clone(), wr);
            weighted_rounded.insert(crit.code.clone(), round4(wr));
        }

        rows.push(SawRow {
            rank: 0,
            kode: alt.kode.trim().to_string(),
            nama_alternatif: alt.nama_alternatif.trim().to_string(),
            provider: alt.provider.trim().to_string(),
            c1_harga_bulanan: alt.c1_harga_bulanan,
            c2_area: alt.c2_area,
            c3_kecepatan: alt.c3_kecepatan,
            c4_tv_kabel: alt.c4_tv_kabel,
            c5_biaya_registrasi: alt.c5_biaya_registrasi,
            raw_values,
            normalized_values,
            normalized_rounded,
            weighted_values,
            weighted_rounded,
            preference_score: pref,
            preference_score_rounded: round4(pref),
        });
    }

    let mut rankings = rows.clone();
    rankings.sort_by(|a, b| {
        b.preference_score
            .total_cmp(&a.preference_score)
            .then_with(|| a.kode.cmp(&b.kode))
    });

    let mut rank_by_kode: HashMap<String, usize> = HashMap::with_capacity(m);
    for (idx, item) in rankings.iter_mut().enumerate() {
        item.rank = idx + 1;
        rank_by_kode.insert(item.kode.clone(), idx + 1);
    }
    for row in &mut rows {
        row.rank = *rank_by_kode.get(&row.kode).unwrap_or(&0);
    }

    let top = &rankings[0];
    let runner_up = rankings.get(1);
    let score_gap = runner_up
        .map(|ru| top.preference_score - ru.preference_score)
        .unwrap_or(0.0);

    let mut weights_dict = BTreeMap::new();
    let mut weights_rounded_dict = BTreeMap::new();
    for (j, crit) in crits.iter().enumerate() {
        weights_dict.insert(crit.code.clone(), w[j]);
        weights_rounded_dict.insert(crit.code.clone(), round4(w[j]));
    }

    Ok(SawResult {
        weights: w,
        weights_dict,
        weights_rounded_dict,
        criteria_meta: crits,
        extreme_values,
        decision_rows: rows,
        summary: SawSummary {
            total_alternatives: m,
            top_alternative: TopAltSummary {
                kode: top.kode.clone(),
                nama_alternatif: top.nama_alternatif.clone(),
                provider: top.provider.clone(),
                preference_score: top.preference_score,
                preference_score_rounded: top.preference_score_rounded,
            },
            runner_up: runner_up.map(|ru| TopAltSummary {
                kode: ru.kode.clone(),
                nama_alternatif: ru.nama_alternatif.clone(),
                provider: ru.provider.clone(),
                preference_score: ru.preference_score,
                preference_score_rounded: ru.preference_score_rounded,
            }),
            score_gap_top2: score_gap,
            score_gap_top2_rounded: round4(score_gap),
        },
        rankings,
    })
}

// ============================================================================
// 3. DECISION ANALYSIS (WHAT-IF, SENSITIVITY / SPEARMAN, GOAL SEEKING)
// ============================================================================

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SpearmanSummary {
    pub rho: f64,
    pub rho_rounded: f64,
    pub sum_d_squared: i64,
    pub interpretation: String,
}

pub fn calculate_spearman_rho(baseline: &[SawRow], comparison: &[SawRow]) -> Result<SpearmanSummary, String> {
    let base_map: HashMap<&str, usize> = baseline.iter().map(|r| (r.kode.as_str(), r.rank)).collect();
    let comp_map: HashMap<&str, usize> = comparison.iter().map(|r| (r.kode.as_str(), r.rank)).collect();

    let mut common: Vec<&str> = base_map
        .keys()
        .copied()
        .filter(|k| comp_map.contains_key(k))
        .collect();
    common.sort_unstable();
    let n = common.len();
    if n < 2 {
        return Err("Minimal 2 alternatif diperlukan untuk menghitung Spearman's Rho.".into());
    }

    let mut sum_d2: i64 = 0;
    for kode in common {
        let d = (base_map[kode] as i64) - (comp_map[kode] as i64);
        sum_d2 += d * d;
    }

    let nf = n as f64;
    let rho = 1.0 - (6.0 * (sum_d2 as f64)) / (nf * (nf * nf - 1.0));
    let interpretation = if (rho - 1.0).abs() < 1e-12 {
        "Ranking identik (konsistensi sempurna)"
    } else if rho >= 0.80 {
        "Konsistensi sangat kuat"
    } else if rho >= 0.60 {
        "Konsistensi kuat"
    } else if rho >= 0.40 {
        "Konsistensi sedang"
    } else if rho >= 0.20 {
        "Konsistensi lemah"
    } else if rho >= 0.0 {
        "Hampir tidak ada konsistensi"
    } else {
        "Ranking berlawanan"
    };

    Ok(SpearmanSummary {
        rho,
        rho_rounded: round4(rho),
        sum_d_squared: sum_d2,
        interpretation: interpretation.to_string(),
    })
}

pub fn scenario_preset(key: &str, baseline_w: &[f64]) -> Result<(&'static str, &'static str, Vec<f64>), String> {
    match key {
        "baseline" => Ok((
            "Skenario Baseline AHP (Siregar & Wulandari, 2021)",
            "Kondisi rumah tangga umum menggunakan bobot prioritas hasil perhitungan matriks perbandingan berpasangan Tabel 2 Siregar & Wulandari (2021) (konsisten CR <= 0,10).",
            baseline_w.to_vec(),
        )),
        "hemat_biaya" => Ok((
            "Skenario Hemat Biaya / Mahasiswa",
            "Prioritas utama pada efisiensi harga langganan bulanan (C1 = 52%) dan biaya registrasi terjangkau (C5 = 18%), dengan cakupan area dan kecepatan memadai.",
            vec![0.52, 0.15, 0.12, 0.03, 0.18],
        )),
        "wfh_gaming" => Ok((
            "Mode Kecepatan Tinggi / WFH",
            "Fokus tinggi pada kecepatan internet maksimal (C3 = 48%) serta dukungan area jaringan yang baik (C2 = 22%) untuk rapat daring dan gim online.",
            vec![0.18, 0.22, 0.48, 0.05, 0.07],
        )),
        "hiburan_keluarga" => Ok((
            "Mode Jangkauan Luas & TV Keluarga",
            "Memprioritaskan ketersediaan layanan TV kabel berkualitas (C4 = 30%), jangkauan area luas (C2 = 25%), dan keseimbangan harga-kecepatan (C1 = 20%, C3 = 20%).",
            vec![0.20, 0.25, 0.20, 0.30, 0.05],
        )),
        _ => Err(format!(
            "Skenario '{}' tidak ditemukan. Pilihan valid: baseline, hemat_biaya, wfh_gaming, hiburan_keluarga.",
            key
        )),
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ComparisonRow {
    pub kode: String,
    pub nama_alternatif: String,
    pub provider: String,
    pub baseline_rank: usize,
    pub scenario_rank: usize,
    pub rank_shift: i64,
    pub baseline_score: f64,
    pub baseline_score_rounded: f64,
    pub scenario_score: f64,
    pub scenario_score_rounded: f64,
    pub score_delta: f64,
    pub score_delta_rounded: f64,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SensitivityResult {
    pub scenario_key: String,
    pub scenario_name: String,
    pub scenario_description: String,
    pub baseline_weights: BTreeMap<String, f64>,
    pub scenario_weights: BTreeMap<String, f64>,
    pub rank_reversal_top1: bool,
    pub rank_reversal_top5: bool,
    pub spearman: SpearmanSummary,
    pub top_1_baseline: TopAltSummary,
    pub top_1_scenario: TopAltSummary,
    pub top_10_comparison: Vec<ComparisonRow>,
    pub all_comparison: Vec<ComparisonRow>,
    pub interpretation: String,
}

pub fn run_sensitivity_analysis(
    alternatives: &[Alternative],
    baseline_weights: Option<&[f64]>,
    scenario_key: Option<&str>,
    custom_weights: Option<&[f64]>,
) -> Result<SensitivityResult, String> {
    let base_w = match baseline_weights {
        Some(w) => normalize_weights(w)?,
        None => default_ahp_weights(),
    };
    let baseline_res = calculate_saw(alternatives, Some(&base_w))?;

    let (key_out, name, desc, scen_w) = if let Some(k) = scenario_key {
        let (n, d, w) = scenario_preset(k, &base_w)?;
        (k.to_string(), n.to_string(), d.to_string(), normalize_weights(&w)?)
    } else if let Some(cw) = custom_weights {
        (
            "custom".to_string(),
            "Simulasi Bobot Dinamis (Custom)".to_string(),
            "Pengujian sensitivitas dengan bobot kriteria yang diatur pengguna secara langsung.".to_string(),
            normalize_weights(cw)?,
        )
    } else {
        let (n, d, w) = scenario_preset("baseline", &base_w)?;
        ("baseline".to_string(), n.to_string(), d.to_string(), w)
    };

    let scenario_res = calculate_saw(alternatives, Some(&scen_w))?;
    let spearman = calculate_spearman_rho(&baseline_res.rankings, &scenario_res.rankings)?;

    let base_map: HashMap<&str, &SawRow> = baseline_res
        .rankings
        .iter()
        .map(|r| (r.kode.as_str(), r))
        .collect();

    let mut comparison_rows = Vec::with_capacity(scenario_res.rankings.len());
    for item in &scenario_res.rankings {
        let b = base_map[item.kode.as_str()];
        let delta = item.preference_score - b.preference_score;
        comparison_rows.push(ComparisonRow {
            kode: item.kode.clone(),
            nama_alternatif: item.nama_alternatif.clone(),
            provider: item.provider.clone(),
            baseline_rank: b.rank,
            scenario_rank: item.rank,
            rank_shift: (b.rank as i64) - (item.rank as i64),
            baseline_score: b.preference_score,
            baseline_score_rounded: b.preference_score_rounded,
            scenario_score: item.preference_score,
            scenario_score_rounded: item.preference_score_rounded,
            score_delta: delta,
            score_delta_rounded: round4(delta),
        });
    }

    let top1_base = &baseline_res.rankings[0];
    let top1_scen = &scenario_res.rankings[0];
    let rank_reversal_top1 = top1_base.kode != top1_scen.kode;

    let top5_base: Vec<&str> = baseline_res.rankings.iter().take(5).map(|r| r.kode.as_str()).collect();
    let top5_scen: Vec<&str> = scenario_res.rankings.iter().take(5).map(|r| r.kode.as_str()).collect();
    let rank_reversal_top5 = top5_base != top5_scen;

    let interpretation = if rank_reversal_top1 {
        let old_top_new_rank = comparison_rows
            .iter()
            .find(|r| r.kode == top1_base.kode)
            .map(|r| r.scenario_rank)
            .unwrap_or(0);
        format!(
            "Terjadi RANK REVERSAL pada Peringkat #1! Pada {}, {} ({}, skor {:.4}) menggeser {} ({}, kini peringkat #{}). Korelasi peringkat Spearman rho = {:.4} ({}).",
            name,
            top1_scen.nama_alternatif,
            top1_scen.kode,
            top1_scen.preference_score,
            top1_base.nama_alternatif,
            top1_base.kode,
            old_top_new_rank,
            spearman.rho,
            spearman.interpretation
        )
    } else {
        format!(
            "Peringkat #1 TETAP ROBUST pada {}: {} ({}) tetap unggul dengan skor {:.4}. Korelasi peringkat Spearman rho = {:.4} ({}).",
            name,
            top1_scen.nama_alternatif,
            top1_scen.kode,
            top1_scen.preference_score,
            spearman.rho,
            spearman.interpretation
        )
    };

    let crits = criteria_list();
    let mut bw_map = BTreeMap::new();
    let mut sw_map = BTreeMap::new();
    for (j, c) in crits.iter().enumerate() {
        bw_map.insert(c.code.clone(), base_w[j]);
        sw_map.insert(c.code.clone(), scen_w[j]);
    }

    let top_10_comparison = comparison_rows.iter().take(10).cloned().collect();

    Ok(SensitivityResult {
        scenario_key: key_out,
        scenario_name: name,
        scenario_description: desc,
        baseline_weights: bw_map,
        scenario_weights: sw_map,
        rank_reversal_top1,
        rank_reversal_top5,
        spearman,
        top_1_baseline: baseline_res.summary.top_alternative,
        top_1_scenario: scenario_res.summary.top_alternative,
        top_10_comparison,
        all_comparison: comparison_rows,
        interpretation,
    })
}

pub fn run_all_scenarios(
    alternatives: &[Alternative],
    baseline_weights: Option<&[f64]>,
) -> Result<BTreeMap<String, SensitivityResult>, String> {
    let mut out = BTreeMap::new();
    for key in ["baseline", "hemat_biaya", "wfh_gaming", "hiburan_keluarga"] {
        out.insert(
            key.to_string(),
            run_sensitivity_analysis(alternatives, baseline_weights, Some(key), None)?,
        );
    }
    Ok(out)
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct WhatIfChangeItem {
    pub code: String,
    pub field: String,
    pub name: String,
    pub unit: String,
    pub before: f64,
    pub after: f64,
    pub delta: f64,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct WhatIfSnapshot {
    pub rank: usize,
    pub preference_score: f64,
    pub preference_score_rounded: f64,
    pub raw_values: BTreeMap<String, f64>,
    pub normalized_values: BTreeMap<String, f64>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ExtremeDelta {
    pub before: f64,
    pub after: f64,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct WhatIfResult {
    pub target_kode: String,
    pub nama_alternatif: String,
    pub provider: String,
    pub changes: Vec<WhatIfChangeItem>,
    pub before: WhatIfSnapshot,
    pub after: WhatIfSnapshot,
    pub score_delta: f64,
    pub score_delta_rounded: f64,
    pub rank_improvement: i64,
    pub extreme_changed: BTreeMap<String, ExtremeDelta>,
    pub top_1_before: TopAltSummary,
    pub top_1_after: TopAltSummary,
    pub top_10_after: Vec<SawRow>,
    pub rankings_after: Vec<SawRow>,
    pub interpretation: String,
}

pub fn run_what_if_analysis(
    alternatives: &[Alternative],
    weights: Option<&[f64]>,
    target_kode: &str,
    changes: &BTreeMap<String, f64>,
) -> Result<WhatIfResult, String> {
    if changes.is_empty() {
        return Err("Parameter 'changes' tidak boleh kosong.".into());
    }
    let crits = criteria_list();
    let mut parsed_changes: Vec<(usize, f64)> = Vec::new();
    for (k, &v) in changes {
        let idx = criterion_index(k)?;
        let crit = &crits[idx];
        if v.is_nan() || v.is_infinite() || v <= 0.0 {
            return Err(format!("Nilai baru untuk {} harus > 0.", crit.field));
        }
        if let Some(max_d) = crit.max_domain {
            if v > max_d {
                return Err(format!(
                    "Nilai baru untuk {} melebihi batas maksimum {}.",
                    crit.field, max_d
                ));
            }
        }
        parsed_changes.push((idx, v));
    }

    let baseline_res = calculate_saw(alternatives, weights)?;
    let before_item = baseline_res
        .rankings
        .iter()
        .find(|r| r.kode == target_kode)
        .ok_or_else(|| format!("Alternatif dengan kode '{}' tidak ditemukan.", target_kode))?
        .clone();

    let mut modified = alternatives.to_vec();
    let mut change_summary = Vec::with_capacity(parsed_changes.len());
    for alt in &mut modified {
        if alt.kode.trim() == target_kode {
            for &(idx, new_val) in &parsed_changes {
                let old_val = alt.value_by_index(idx);
                alt.set_by_index(idx, new_val);
                let crit = &crits[idx];
                change_summary.push(WhatIfChangeItem {
                    code: crit.code.clone(),
                    field: crit.field.clone(),
                    name: crit.name.clone(),
                    unit: crit.unit.clone(),
                    before: old_val,
                    after: new_val,
                    delta: new_val - old_val,
                });
            }
            break;
        }
    }

    let after_res = calculate_saw(&modified, weights)?;
    let after_item = after_res
        .rankings
        .iter()
        .find(|r| r.kode == target_kode)
        .ok_or_else(|| format!("Alternatif '{}' tidak ditemukan setelah simulasi.", target_kode))?
        .clone();

    let score_delta = after_item.preference_score - before_item.preference_score;
    let rank_improvement = (before_item.rank as i64) - (after_item.rank as i64);

    let mut extreme_changed = BTreeMap::new();
    for c in &crits {
        let b_ref = baseline_res.extreme_values[&c.code].reference_value;
        let a_ref = after_res.extreme_values[&c.code].reference_value;
        if (b_ref - a_ref).abs() > 1e-9 {
            extreme_changed.insert(
                c.code.clone(),
                ExtremeDelta {
                    before: b_ref,
                    after: a_ref,
                },
            );
        }
    }

    let rank_text = if rank_improvement > 0 {
        format!(
            "naik {} posisi (Peringkat #{} -> #{})",
            rank_improvement, before_item.rank, after_item.rank
        )
    } else if rank_improvement < 0 {
        format!(
            "turun {} posisi (Peringkat #{} -> #{})",
            rank_improvement.abs(),
            before_item.rank,
            after_item.rank
        )
    } else {
        format!("tetap di Peringkat #{}", after_item.rank)
    };

    let top1_after = &after_res.rankings[0];
    let interpretation = format!(
        "Setelah perubahan kriteria pada {} ({}), skor preferensi SAW berubah dari {:.4} menjadi {:.4} (selisih {:+.4}) dan posisi peringkat {}. Peringkat #1 saat ini adalah {} ({}) dengan skor {:.4}.",
        before_item.nama_alternatif,
        target_kode,
        before_item.preference_score,
        after_item.preference_score,
        score_delta,
        rank_text,
        top1_after.nama_alternatif,
        top1_after.kode,
        top1_after.preference_score
    );

    let top_10_after = after_res.rankings.iter().take(10).cloned().collect();

    Ok(WhatIfResult {
        target_kode: target_kode.to_string(),
        nama_alternatif: before_item.nama_alternatif.clone(),
        provider: before_item.provider.clone(),
        changes: change_summary,
        before: WhatIfSnapshot {
            rank: before_item.rank,
            preference_score: before_item.preference_score,
            preference_score_rounded: before_item.preference_score_rounded,
            raw_values: before_item.raw_values,
            normalized_values: before_item.normalized_rounded,
        },
        after: WhatIfSnapshot {
            rank: after_item.rank,
            preference_score: after_item.preference_score,
            preference_score_rounded: after_item.preference_score_rounded,
            raw_values: after_item.raw_values,
            normalized_values: after_item.normalized_rounded,
        },
        score_delta,
        score_delta_rounded: round4(score_delta),
        rank_improvement,
        extreme_changed,
        top_1_before: baseline_res.summary.top_alternative,
        top_1_after: after_res.summary.top_alternative,
        top_10_after,
        rankings_after: after_res.rankings,
        interpretation,
    })
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct GoalVerification {
    pub target_rank_after: usize,
    pub target_score_after: f64,
    pub target_score_after_rounded: f64,
    pub rival_rank_after: usize,
    pub rival_score_after: f64,
    pub rival_score_after_rounded: f64,
    pub overtook_rival: bool,
    pub new_rank_1: TopAltSummary,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct GoalSeekingResult {
    pub feasible: bool,
    pub already_ahead: bool,
    pub reason_infeasible: Option<String>,
    pub target_kode: String,
    pub target_nama: String,
    pub target_rank_before: usize,
    pub target_score_before: f64,
    pub target_score_before_rounded: f64,
    pub rival_kode: String,
    pub rival_nama: String,
    pub rival_rank_before: usize,
    pub rival_score_before: f64,
    pub rival_score_before_rounded: f64,
    pub criterion: CriterionMeta,
    pub weight_k: f64,
    pub weight_k_rounded: f64,
    pub score_gap_needed: f64,
    pub score_gap_needed_rounded: f64,
    pub normalized_current: f64,
    pub normalized_needed: f64,
    pub current_value: f64,
    pub breakeven_value: Option<f64>,
    pub recommended_value: Option<f64>,
    pub delta_value: Option<f64>,
    pub delta_percent: Option<f64>,
    pub regime: String,
    pub verification: Option<GoalVerification>,
    pub interpretation: String,
}

pub fn run_goal_seeking(
    alternatives: &[Alternative],
    weights: Option<&[f64]>,
    target_kode: Option<&str>,
    rival_kode: Option<&str>,
    criterion_key: &str,
    win_margin: f64,
) -> Result<GoalSeekingResult, String> {
    let idx = criterion_index(criterion_key)?;
    let crits = criteria_list();
    let crit = crits[idx].clone();

    let saw_res = calculate_saw(alternatives, weights)?;
    if saw_res.rankings.len() < 2 {
        return Err("Minimal 2 alternatif diperlukan untuk Goal Seeking.".into());
    }

    let rival = match rival_kode {
        Some(rk) => saw_res
            .rankings
            .iter()
            .find(|r| r.kode == rk)
            .ok_or_else(|| format!("Alternatif rival '{}' tidak ditemukan.", rk))?
            .clone(),
        None => saw_res.rankings[0].clone(),
    };

    let target = match target_kode {
        Some(tk) => saw_res
            .rankings
            .iter()
            .find(|r| r.kode == tk)
            .ok_or_else(|| format!("Alternatif target '{}' tidak ditemukan.", tk))?
            .clone(),
        None => {
            if saw_res.rankings[0].kode == rival.kode {
                saw_res.rankings[1].clone()
            } else {
                saw_res.rankings[0].clone()
            }
        }
    };

    if target.kode == rival.kode {
        return Err("Alternatif target dan rival tidak boleh sama.".into());
    }

    let w_k = saw_res.weights_dict[&crit.code];
    if w_k <= 0.0 {
        return Err(format!(
            "Bobot kriteria {} bernilai 0, tidak dapat digunakan untuk Goal Seeking.",
            crit.code
        ));
    }

    let v_target = target.preference_score;
    let v_rival = rival.preference_score;
    let delta_v = v_rival - v_target;

    let x_target_curr = target.raw_values[&crit.code];
    let x_rival_curr = rival.raw_values[&crit.code];
    let r_target_curr = target.normalized_values[&crit.code];
    let r_rival_curr = rival.normalized_values[&crit.code];

    if delta_v < 0.0 {
        return Ok(GoalSeekingResult {
            feasible: true,
            already_ahead: true,
            reason_infeasible: None,
            target_kode: target.kode.clone(),
            target_nama: target.nama_alternatif.clone(),
            target_rank_before: target.rank,
            target_score_before: v_target,
            target_score_before_rounded: round4(v_target),
            rival_kode: rival.kode.clone(),
            rival_nama: rival.nama_alternatif.clone(),
            rival_rank_before: rival.rank,
            rival_score_before: v_rival,
            rival_score_before_rounded: round4(v_rival),
            criterion: crit,
            weight_k: w_k,
            weight_k_rounded: round4(w_k),
            score_gap_needed: 0.0,
            score_gap_needed_rounded: 0.0,
            normalized_current: r_target_curr,
            normalized_needed: r_target_curr,
            current_value: x_target_curr,
            breakeven_value: Some(x_target_curr),
            recommended_value: Some(x_target_curr),
            delta_value: Some(0.0),
            delta_percent: Some(0.0),
            regime: "already_ahead".into(),
            verification: None,
            interpretation: format!(
                "{} ({}, skor {:.4}) sudah memiliki skor lebih tinggi dibanding {} ({}, skor {:.4}).",
                target.nama_alternatif, target.kode, v_target, rival.nama_alternatif, rival.kode, v_rival
            ),
        });
    }

    let other_target = v_target - w_k * r_target_curr;
    let other_rival = v_rival - w_k * r_rival_curr;

    let other_vals: Vec<f64> = alternatives
        .iter()
        .filter(|a| a.kode.trim() != target.kode)
        .map(|a| a.value_by_index(idx))
        .collect();
    let global_min_curr = saw_res.extreme_values[&crit.code].min;
    let global_max_curr = saw_res.extreme_values[&crit.code].max;
    let other_min = other_vals.iter().copied().fold(f64::INFINITY, f64::min);
    let other_max = other_vals.iter().copied().fold(f64::NEG_INFINITY, f64::max);

    let r_needed_be = r_target_curr + (delta_v / w_k);
    let r_needed_win = r_target_curr + ((delta_v + win_margin) / w_k);

    let mut feasible = true;
    let mut reason_infeasible = String::new();
    let regime: String;
    let mut breakeven_val: Option<f64> = None;
    let mut recommended_val: Option<f64> = None;

    if crit.category == "Cost" {
        if r_needed_be <= 1.0 && x_target_curr > other_min + 1e-12 {
            regime = "within_bounds".into();
            breakeven_val = Some(global_min_curr / r_needed_be);
            if r_needed_win <= 1.0 {
                recommended_val = Some(global_min_curr / r_needed_win);
            } else {
                let gap_other = other_rival - other_target;
                if gap_other + win_margin >= w_k {
                    feasible = false;
                    reason_infeasible = format!(
                        "Selisih skor kriteria lain ({:.4}) terlalu besar untuk ditutup hanya dengan menurunkan {}.",
                        gap_other, crit.name
                    );
                } else {
                    recommended_val = Some(x_rival_curr * (1.0 - (gap_other + win_margin) / w_k));
                }
            }
        } else {
            regime = "exceeds_global_extreme".into();
            let gap_other = other_rival - other_target;
            if gap_other >= w_k {
                feasible = false;
                reason_infeasible = format!(
                    "Tidak mungkin menyalip hanya lewat {} (bobot {:.4}): defisit skor pada kriteria lain ({:.4}) melebihi bobot maksimum {}.",
                    crit.name, w_k, gap_other, crit.code
                );
            } else {
                let be = x_rival_curr * (1.0 - gap_other / w_k);
                breakeven_val = Some(be);
                recommended_val = Some(if gap_other + win_margin < w_k {
                    x_rival_curr * (1.0 - (gap_other + win_margin) / w_k)
                } else {
                    be * 0.995
                });
            }
        }

        if feasible {
            if let (Some(be), Some(rec)) = (breakeven_val, recommended_val) {
                if be <= 0.0 || rec <= 0.0 {
                    feasible = false;
                    reason_infeasible = format!(
                        "Nilai target {} harus <= 0 (tidak realistis secara fisik).",
                        crit.name
                    );
                }
            }
        }
    } else {
        if r_needed_be <= 1.0 && x_target_curr < other_max - 1e-12 {
            regime = "within_bounds".into();
            breakeven_val = Some(r_needed_be * global_max_curr);
            if r_needed_win <= 1.0 {
                recommended_val = Some(r_needed_win * global_max_curr);
            } else {
                let gap_other = other_rival - other_target;
                let denom = w_k - (gap_other + win_margin);
                if denom <= 0.0 {
                    feasible = false;
                    reason_infeasible = format!(
                        "Selisih skor kriteria lain terlalu besar untuk ditutup lewat {}.",
                        crit.name
                    );
                } else {
                    recommended_val = Some((w_k * x_rival_curr) / denom);
                }
            }
        } else {
            regime = "exceeds_global_extreme".into();
            let gap_other = other_rival - other_target;
            let denom_be = w_k - gap_other;
            if denom_be <= 0.0 {
                feasible = false;
                reason_infeasible = format!(
                    "Tidak mungkin menyalip hanya lewat {} (bobot {:.4}): defisit skor pada kriteria lain ({:.4}) >= bobot {}.",
                    crit.name, w_k, gap_other, crit.code
                );
            } else {
                let be = (w_k * x_rival_curr) / denom_be;
                breakeven_val = Some(be);
                let denom_win = w_k - (gap_other + win_margin);
                recommended_val = Some(if denom_win > 0.0 {
                    (w_k * x_rival_curr) / denom_win
                } else {
                    be * 1.01
                });
            }
        }

        if feasible {
            if let (Some(max_d), Some(be)) = (crit.max_domain, breakeven_val) {
                if be > max_d {
                    feasible = false;
                    reason_infeasible = format!(
                        "Nilai {} yang dibutuhkan ({:.2}) melebihi batas maksimum domain ({} {}).",
                        crit.name, be, max_d, crit.unit
                    );
                } else if let Some(rec) = recommended_val {
                    if rec > max_d {
                        recommended_val = Some(max_d.min((be + max_d) / 2.0));
                    }
                }
            }
        }
    }

    let mut verification = None;
    let mut delta_val = None;
    let mut delta_pct = None;
    let interpretation: String;

    if feasible {
        let be = breakeven_val.unwrap();
        let mut rec = recommended_val.unwrap();
        match crit.field.as_str() {
            "c1_harga_bulanan" | "c5_biaya_registrasi" => {
                let mut clean = (rec / 100.0).floor() * 100.0;
                if clean <= 0.0 {
                    clean = rec.floor();
                }
                rec = clean;
            }
            "c3_kecepatan" => {
                rec = round_n((rec * 10.0).ceil() / 10.0, 1);
            }
            "c2_area" | "c4_tv_kabel" => {
                rec = 100.0_f64.min(round_n((rec * 10.0).ceil() / 10.0, 1));
            }
            _ => {}
        }
        recommended_val = Some(rec);

        let mut changes_map = BTreeMap::new();
        changes_map.insert(crit.field.clone(), rec);
        let sim = run_what_if_analysis(alternatives, weights, &target.kode, &changes_map)?;
        let target_after = sim.rankings_after.iter().find(|r| r.kode == target.kode).unwrap();
        let rival_after = sim.rankings_after.iter().find(|r| r.kode == rival.kode).unwrap();
        let overtook = target_after.preference_score > rival_after.preference_score;

        verification = Some(GoalVerification {
            target_rank_after: target_after.rank,
            target_score_after: target_after.preference_score,
            target_score_after_rounded: target_after.preference_score_rounded,
            rival_rank_after: rival_after.rank,
            rival_score_after: rival_after.preference_score,
            rival_score_after_rounded: rival_after.preference_score_rounded,
            overtook_rival: overtook,
            new_rank_1: sim.top_1_after,
        });

        let dv = rec - x_target_curr;
        let dp = (dv / x_target_curr) * 100.0;
        delta_val = Some(dv);
        delta_pct = Some(round_n(dp, 2));

        let arah = if crit.category == "Cost" {
            "diturunkan"
        } else {
            "dinaikkan"
        };
        let dv_sign = if dv >= 0.0 { "+" } else { "" };
        interpretation = format!(
            "Agar {} ({}, Peringkat #{}, skor {:.4}) melampaui {} ({}, Peringkat #{}, skor {:.4}), nilai {} ({}) harus {} dari {} menjadi {} (titik impas: {}, perubahan {}{} atau {:+.2}%). Verifikasi simulasi SAW: skor baru {} = {:.4} (Peringkat #{}) vs {} = {:.4} (Peringkat #{}).",
            target.nama_alternatif,
            target.kode,
            target.rank,
            v_target,
            rival.nama_alternatif,
            rival.kode,
            rival.rank,
            v_rival,
            crit.name,
            crit.code,
            arah,
            format_comma_2(x_target_curr),
            format_comma_2(rec),
            format_comma_2(be),
            dv_sign,
            format_comma_2(dv),
            dp,
            target.kode,
            target_after.preference_score,
            target_after.rank,
            rival.kode,
            rival_after.preference_score,
            rival_after.rank
        );
    } else {
        interpretation = format!(
            "Target Goal Seeking tidak layak dicapai hanya dengan mengubah {} ({}): {}",
            crit.name, crit.code, reason_infeasible
        );
    }

    Ok(GoalSeekingResult {
        feasible,
        already_ahead: false,
        reason_infeasible: if feasible { None } else { Some(reason_infeasible) },
        target_kode: target.kode,
        target_nama: target.nama_alternatif,
        target_rank_before: target.rank,
        target_score_before: v_target,
        target_score_before_rounded: round4(v_target),
        rival_kode: rival.kode,
        rival_nama: rival.nama_alternatif,
        rival_rank_before: rival.rank,
        rival_score_before: v_rival,
        rival_score_before_rounded: round4(v_rival),
        criterion: crit,
        weight_k: w_k,
        weight_k_rounded: round4(w_k),
        score_gap_needed: delta_v,
        score_gap_needed_rounded: round4(delta_v),
        normalized_current: r_target_curr,
        normalized_needed: r_needed_be,
        current_value: x_target_curr,
        breakeven_value: breakeven_val,
        recommended_value: recommended_val,
        delta_value: delta_val,
        delta_percent: delta_pct,
        regime,
        verification,
        interpretation,
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::fs;
    use std::path::Path;

    fn load_50_alternatives() -> Vec<Alternative> {
        let csv_path = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../data/isp_alternatives.csv");
        let content = fs::read_to_string(&csv_path).expect("Could not read data/isp_alternatives.csv");
        let mut out = Vec::new();
        for (i, line) in content.lines().enumerate() {
            if i == 0 || line.trim().is_empty() {
                continue;
            }
            let cols: Vec<&str> = line.split(',').collect();
            assert!(cols.len() >= 8, "Invalid CSV row {}: {}", i + 1, line);
            out.push(Alternative {
                kode: cols[0].trim().to_string(),
                nama_alternatif: cols[1].trim().to_string(),
                provider: cols[2].trim().to_string(),
                c1_harga_bulanan: cols[3].trim().parse().unwrap(),
                c2_area: cols[4].trim().parse().unwrap(),
                c3_kecepatan: cols[5].trim().parse().unwrap(),
                c4_tv_kabel: cols[6].trim().parse().unwrap(),
                c5_biaya_registrasi: cols[7].trim().parse().unwrap(),
            });
        }
        assert_eq!(out.len(), 50);
        out
    }

    #[test]
    fn test_ahp_golden_oracle_parity() {
        let res = calculate_ahp(None, Some(5)).unwrap();
        assert!(res.is_consistent);
        assert_eq!(res.status, "KONSISTEN");
        assert!((res.weight_sum - 1.0).abs() < 1e-12);
        let expected_w = [0.33435, 0.29655, 0.21628, 0.07202, 0.08080];
        for (a, e) in res.weights.iter().zip(expected_w.iter()) {
            assert!((a - e).abs() <= 1e-5, "Weight mismatch: {} vs {}", a, e);
        }
        assert!((res.lambda_max - 5.28254).abs() <= 1e-4);
        assert!((res.ci - 0.07063).abs() <= 1e-4);
        assert!((res.cr - 0.06307).abs() <= 1e-4);
        assert_eq!(res.cr_rounded, 0.0631);
    }

    #[test]
    fn test_ahp_inconsistent_rejected() {
        let bad = vec![
            vec![1.0, 7.0, 1.0 / 5.0, 5.0, 3.0],
            vec![1.0 / 7.0, 1.0, 9.0, 1.0 / 3.0, 5.0],
            vec![5.0, 1.0 / 9.0, 1.0, 7.0, 1.0 / 5.0],
            vec![1.0 / 5.0, 3.0, 1.0 / 7.0, 1.0, 9.0],
            vec![1.0 / 3.0, 1.0 / 5.0, 5.0, 1.0 / 9.0, 1.0],
        ];
        let res = calculate_ahp(Some(&bad), Some(5)).unwrap();
        assert!(!res.is_consistent);
        assert_eq!(res.status, "TIDAK KONSISTEN");
        assert!(res.cr > 0.10);
        assert!((res.cr - 1.7631).abs() <= 1e-4);
    }

    #[test]
    fn test_saw_50_alternatives_golden_oracle_parity() {
        let alts = load_50_alternatives();
        let saw = calculate_saw(&alts, None).unwrap();
        assert_eq!(saw.rankings[0].kode, "A50");
        assert!((saw.rankings[0].preference_score - 0.6977).abs() <= 1e-4);
        assert_eq!(saw.rankings[1].kode, "A31");
        assert!((saw.rankings[1].preference_score - 0.6761).abs() <= 1e-4);
        assert_eq!(saw.rankings[2].kode, "A06");
        assert!((saw.rankings[2].preference_score - 0.6698).abs() <= 1e-4);
    }

    #[test]
    fn test_decision_analysis_golden_oracle_parity() {
        let alts = load_50_alternatives();
        // Sensitivity
        let hemat = run_sensitivity_analysis(&alts, None, Some("hemat_biaya"), None).unwrap();
        assert!(hemat.rank_reversal_top1);
        assert_eq!(hemat.top_1_scenario.kode, "A31");
        assert!((hemat.top_1_scenario.preference_score - 0.7182).abs() <= 1e-4);
        assert!((hemat.spearman.rho - 0.5365).abs() <= 1e-4);

        let wfh = run_sensitivity_analysis(&alts, None, Some("wfh_gaming"), None).unwrap();
        assert!(!wfh.rank_reversal_top1);
        assert_eq!(wfh.top_1_scenario.kode, "A50");
        assert!((wfh.top_1_scenario.preference_score - 0.8191).abs() <= 1e-4);
        assert!((wfh.spearman.rho - 0.2881).abs() <= 1e-4);

        let tv = run_sensitivity_analysis(&alts, None, Some("hiburan_keluarga"), None).unwrap();
        assert!(tv.rank_reversal_top1);
        assert_eq!(tv.top_1_scenario.kode, "A30");
        assert!((tv.top_1_scenario.preference_score - 0.7429).abs() <= 1e-4);
        assert!((tv.spearman.rho - 0.2732).abs() <= 1e-4);

        // What-If Promo A31
        let mut ch = BTreeMap::new();
        ch.insert("c1_harga_bulanan".into(), 197000.0);
        ch.insert("c5_biaya_registrasi".into(), 50000.0);
        let wi = run_what_if_analysis(&alts, None, "A31", &ch).unwrap();
        assert_eq!(wi.before.rank, 2);
        assert_eq!(wi.after.rank, 1);
        assert!((wi.after.preference_score - 0.7407).abs() <= 1e-4);

        // Goal Seeking A31 vs A50 (C1 & C3)
        let gs_c1 = run_goal_seeking(&alts, None, Some("A31"), Some("A50"), "c1_harga_bulanan", 0.0001).unwrap();
        assert!(gs_c1.feasible);
        assert!((gs_c1.breakeven_value.unwrap() - 181503.82).abs() <= 0.1);
        assert_eq!(gs_c1.recommended_value.unwrap(), 181300.0);
        assert!(gs_c1.verification.unwrap().overtook_rival);

        let gs_c3 = run_goal_seeking(&alts, None, Some("A31"), Some("A50"), "c3_kecepatan", 0.0001).unwrap();
        assert!(gs_c3.feasible);
        assert!((gs_c3.breakeven_value.unwrap() - 50.03).abs() <= 0.05);
        assert_eq!(gs_c3.recommended_value.unwrap(), 50.2);
        assert!(gs_c3.verification.unwrap().overtook_rival);
    }
}
