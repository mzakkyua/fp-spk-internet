# Quality Assurance (QA) Audit Report — SPK Pemilihan Provider Internet Rumah

**Waktu Eksekusi Audit:** `2026-12-17 10:44:34`  
**Runner Otomatis:** `scripts/run_qa_audit.py` (FastAPI `TestClient` + Verifier Independen)  
**Proyek:** Topik 12 — Sistem Pemilihan Provider Internet Rumah (AHP + SAW)  
**Acuan:** `references/Final Project SPK 2026.pdf`, Slide Materi Perkuliahan, `GEMINI.md`, dan Siregar & Wulandari (2021)  
**Ringkasan Skor QA:** **`20/20 PASS`** (`0 FAIL`) — Status: **`100% PASS`**

---

## QA Audit 1 — Kepatuhan Aturan Tugas

| Kode | Item Pemeriksaan | Bukti / Hasil Verifikasi | Status |
|:---:|:---|:---|:---:|
| 1.1 | Kelengkapan struktur file proyek & referensi Topik 12 | Seluruh 20 file inti & referensi proyek tersedia (Topik 12). | **PASS** |
| 1.2 | 5 Kriteria Siregar & Wulandari (2021) lengkap (Cost/Benefit & satuan) | 5 kriteria Siregar & Wulandari (2021) lengkap (2 Cost: C1, C5; 3 Benefit: C2, C3, C4). | **PASS** |
| 1.3 | Dataset CSV >= 45 baris valid (bebas kosong/NaN/nol/negatif) | CSV valid: 50 baris (>= 45), 10 provider, 0 NaN/nol/negatif. | **PASS** |
| 1.4 | Database SQLite >= 45 baris valid & sinkron dengan CSV | SQLite valid: 50 baris (>= 45), sinkron 100% dengan CSV, 0 nilai kosong/<=0. | **PASS** |
| 1.5 | Kepatuhan metode eksklusif AHP + SAW (Zero Out-of-Scope) | Eksklusif AHP + SAW + Decision Analysis materi dosen; bebas metode luar & token lama. | **PASS** |

## QA Audit 2 — Validasi Matematis & Sinkronisasi Manual vs Sistem

| Kode | Item Pemeriksaan | Bukti / Hasil Verifikasi | Status |
|:---:|:---|:---|:---:|
| 2.1 | Akurasi AHP (sum w=1.0000, lambda_maks, CI, RI=1.12, CR <= 0.10) | sum(w)=1.0000, lambda_maks=5.2825, CI=0.0706, RI=1.12, CR=0.0631 <= 0.10 (KONSISTEN); selisih vs manual=5.55e-17, vs jurnal=4.65e-06. | **PASS** |
| 2.2 | Deteksi otomatis matriks AHP tidak konsisten (CR > 0.10) | Matriks uji tidak konsisten terdeteksi otomatis: CR=1.7631 > 0.10 (TIDAK KONSISTEN). | **PASS** |
| 2.3 | Akurasi SAW (Cost min/x & Benefit x/max) 50 alternatif <= 0.0001 | Seluruh 50 alternatif SAW (Cost C1,C5 & Benefit C2,C3,C4) identik manual vs engine (selisih maks=1.11e-16 <= 0.0001; Top #1=A50 V=0.6977). | **PASS** |
| 2.4 | Sinkronisasi 100% (4 desimal) Engine vs data/audit_hasil_manual.md | Seluruh 50 baris ranking & skor Vi + parameter AHP di audit_hasil_manual.md cocok 100% (selisih=0.0000). | **PASS** |
| 2.5 | Sinkronisasi 100% (4 desimal) Engine vs data/bahan_laporan_eas.md | Seluruh angka AHP (termasuk WS & CV), Top 10 SAW, Spearman rho, What-If, Goal Seeking di bahan_laporan_eas.md & CATATAN_BELAJAR.md cocok 100%. | **PASS** |

## QA Audit 3 — Fungsionalitas Web, API (TestClient) & Frontend

| Kode | Item Pemeriksaan | Bukti / Hasil Verifikasi | Status |
|:---:|:---|:---|:---:|
| 3.1 | TestClient: Frontend `/`, `/api/health`, `/api/criteria` | TestClient Dual-Portal (/, /api/recommend, /admin auth, /api/health, /api/criteria) -> PASS (50 alternatif, CR=0.0631). | **PASS** |
| 3.2 | TestClient: CRUD Alternatif (`GET/POST/PUT/DELETE`) | TestClient CRUD alternatif (GET/POST/PUT/DELETE) -> 200 OK, state kembali 50 data. | **PASS** |
| 3.3 | TestClient: Export/Import/Reset CSV & peringatan < 45 data | TestClient Export/Import/Reset CSV -> 200 OK; peringatan < 45 data aktif & reset kembali 50 data. | **PASS** |
| 3.4 | TestClient: AHP calculate, update konsisten, tolak CR > 0.10 (400), reset | TestClient AHP (GET/calculate/PUT konsisten 200/PUT CR>0.10 ditolak 400/reset 200) -> PASS. | **PASS** |
| 3.5 | TestClient: SAW & Decision Analysis (What-If, Sensitivity, Scenarios, Goal Seeking) | TestClient SAW & Decision Analysis (What-If, Sensitivity preset+custom, 4 Scenarios, Goal Seeking C1+C3) -> 200 OK (selisih API vs Engine=0.00e+00). | **PASS** |
| 3.6 | Integritas Frontend Offline-Safe (0 CDN, 5 Modul, 4 Chart.js, DOM & Route) | Frontend Offline-Safe valid (0 CDN, 3 aset lokal 200 OK): 5 modul & 4 Chart.js terverifikasi, 106/106 DOM ID cocok, 15/15 endpoint cocok. | **PASS** |
| 3.7 | Hardening Keamanan & Edge Cases (AHP 5x5, Saaty 1/9..9, CSV Dup & Injection) | Hardening valid: AHP non-5x5 (400), out-of-Saaty (400), CSV dup case-insensitive (400), invalid kode (422), CSV formula neutralization. | **PASS** |

## QA Audit 4 — Kelengkapan Dokumentasi Laporan

| Kode | Item Pemeriksaan | Bukti / Hasil Verifikasi | Status |
|:---:|:---|:---|:---:|
| 4.1 | Kelengkapan data/audit_hasil_manual.md | data/audit_hasil_manual.md lengkap 4 bagian (Kriteria, Manual AHP, Manual SAW 50 data, Decision Analysis). | **PASS** |
| 4.2 | Kelengkapan data/bahan_laporan_eas.md (Bab 1–4 & APA 7th) | data/bahan_laporan_eas.md lengkap Bab 1–4, 4 fase keputusan, 4 skenario uji, & Daftar Pustaka APA 7th terverifikasi dari 3 PDF asli. | **PASS** |
| 4.3 | Sinkronisasi GEMINI.md & README.md | GEMINI.md & README.md 100% sinkron dengan 5 kriteria & matriks AHP Siregar & Wulandari (2021). | **PASS** |
