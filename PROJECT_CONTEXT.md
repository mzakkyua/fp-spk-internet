# PROJECT_CONTEXT.md — Ringkasan Status & Handoff Proyek

> **Cara memakai file ini di sesi chat baru:** Cukup ketik *"Baca `PROJECT_CONTEXT.md` dan `GEMINI.md` sebagai konteks terakhir proyek, lalu lanjutkan tugas berikut: ..."* agar hemat token dan tidak perlu mengulang penjelasan dari awal.

---

## 1. Identitas & Status Proyek

- **Nama Proyek:** Sistem Pendukung Keputusan (SPK) Pemilihan Provider Internet Rumah (Topik 12 — Final Project SPK 2026)
- **Direktori Workspace:** `/home/cycoel/Projects/fp-spk-internet`
- **Metode Terkunci (Eksklusif):** **AHP** (pembobotan kriteria + uji konsistensi $\text{CR} \le 0,10$) + **SAW** (normalisasi Cost/Benefit + perankingan $V_i$) + **Decision Analysis** (*What-If*, *Sensitivity/Scenario Analysis* dengan *Spearman's Rho*, *Goal Seeking*).
  - **DILARANG:** TOPSIS, WP, Entropy, ROC, BWM, ARIMA, SARIMA, atau Machine Learning.
- **Status Saat Ini:** **SELESAI END-TO-END & LULUS QA 100% (`19/19 PASS`, `0 FAIL`)** pada 26 November 2026.

---

## 2. Acuan Akademik Terkunci (Siregar & Wulandari, 2021)

- **Sitasi Utama Kriteria & Matriks AHP (PDF asli di `references/`):**
  Siregar, G. Y. K. S., & Wulandari, I. A. (2021). Penentuan provider internet tepat di lingkungan pemukiman padat penduduk menggunakan Analytical Hierarchy Process. *Jurnal Ilmu Komputer dan Informatika (JIKI)*, 2(2), 177–186. `https://doi.org/10.24127/jiki.v2i2.1708`
- **Sitasi Pendukung SAW ISP Rumah (PDF asli di `references/`):**
  - Kurnialensya, T. (2025). Penerapan metode SAW (Simple Additive Weight) dalam sistem pendukung keputusan pemilihan Internet Service Provider. *Teknik: Jurnal Ilmu Teknik dan Informatika*, 5(2), 195–207. `https://doi.org/10.51903/teknik.v5i2.1053`
  - Rahmadan, R. A., Akmal, D. T., Hasibuan, B. W., & Siregar, K. A. S. (2026). Sistem pendukung keputusan pemilihan penyedia jasa (ISP) Wifi rumah menggunakan metode (SAW). *Jurnal Komprehensif*, 4(2), 13–21. `https://ejournal.edutechjaya.com/index.php/komprehensif`
- **5 Kriteria Terkunci (2 Cost, 3 Benefit):**
  - `C1` (`c1_harga_bulanan`): Harga Bulanan | **Cost** | Rupiah/bulan (Rp) | Bobot `0.33435`
  - `C2` (`c2_area`): Area yang Didukung | **Benefit** | Skor Cakupan Wilayah (1–100) | Bobot `0.29655`
  - `C3` (`c3_kecepatan`): Kecepatan Internet | **Benefit** | Mbps | Bobot `0.21628`
  - `C4` (`c4_tv_kabel`): Ketersediaan TV Kabel | **Benefit** | Skor Layanan TV Kabel (1–100) | Bobot `0.07202`
  - `C5` (`c5_biaya_registrasi`): Biaya Registrasi | **Cost** | Rupiah (Rp, wajib `> 0`, rentang Rp 50.000–500.000) | Bobot `0.08080`
- **Hasil Uji Konsistensi AHP Default (Tabel 2 Siregar & Wulandari, 2021):**
  - $\sum w_j = 1.00000$, $\lambda_{\text{maks}} = 5.2825$, $\text{CI} = 0.0706$, $\text{RI} (n=5) = 1.12$, **$\text{CR} = 0.0631 \le 0.10$ (`KONSISTEN`)**.

---

## 3. Peta File Proyek (Semua Sudah Dibangun & Terverifikasi)

| File | Peran & Isi Utama |
|:---|:---|
| `GEMINI.md` | Aturan akademik, spesifikasi 5 kriteria & matriks AHP Siregar & Wulandari (2021), dan Protokol QA. |
| `README.md` | Dokumentasi proyek, ringkasan fitur, tabel kriteria, dan cara menjalankan aplikasi. |
| `data/isp_alternatives.csv` | **50 data alternatif** (`A01`–`A50`, 10 provider: IndiHome, Biznet, MyRepublic, First Media, Oxygen.id, CBN Fiber, ICONNET, MNC Play, XL Satu, Indosat HiFi). Bebas NaN/nol/negatif. |
| `data/spk_isp.db` | Database SQLite otomatis ter-seed dari CSV & matriks AHP default. |
| `backend/madm_engine.py` | Subsistem Manajemen Model: AHP, SAW, What-If, Sensitivity/Scenario (4 preset + custom + Spearman's $\rho$), dan Goal Seeking (menangani Rezim 1 & Rezim 2 global min/max + verifikasi aktual). |
| `backend/database.py` | Subsistem Manajemen Data: koneksi SQLite, seeding otomatis, CRUD alternatif, Import/Export/Reset CSV, simpan/reset konfigurasi AHP (tolak jika `CR > 0.10`). |
| `backend/main.py` | FastAPI REST API lengkap (`/`, `/api/health`, `/api/criteria`, CRUD `/api/alternatives`, CSV import/export/reset, `/api/ahp*`, `/api/saw`, `/api/analysis/*`) + peringatan `< 45` data. |
| `frontend/index.html` & `frontend/static/` | UI Web Executive/SaaS 100% Offline-Safe (Sidebar collapsible, Mode Presentasi tombol `P`, CSS lokal `app.css`, JS modular `app.js`, Chart.js v4.4.4 lokal `vendor/chart.umd.min.js`) dengan **5 Modul** dan **4 grafik Chart.js** berlabel angka langsung. |
| `scripts/verify_calculations.py` | Verifikasi matematis independen vs engine & generator `data/audit_hasil_manual.md`. |
| `scripts/test_scenarios.py` | Pengujian 4 skenario end-to-end terhadap server Uvicorn live + sinkronisasi API vs engine (`0.00e+00`). |
| `scripts/run_qa_audit.py` | Audit QA otomatis penuh (19 cek dengan FastAPI `TestClient` + cross-check dokumen 4 desimal + cek 90/90 DOM ID & 15/15 fetch route) & generator `data/qa_report.md`. |
| `data/audit_hasil_manual.md` | Tabel perhitungan manual lengkap AHP + 50 baris Matriks $X$, $R$, $V_i$, dan Decision Analysis. |
| `data/bahan_laporan_eas.md` | Bahan laporan kelompok siap pakai: Bab 1, Bab 2, Bab 3, Bab 4, dan Daftar Pustaka APA 7th Edition. |
| `data/qa_report.md` | Laporan hasil QA final (**19/19 PASS**, **0 FAIL**). |
| `CATATAN_BELAJAR.md` | **Living Study Guide & Panduan Demo:** Rangkuman mudah dipahami untuk persiapan demo/tanya-jawab dosen + **Bagian 7 (Log Tanya-Jawab Belajarku)** yang wajib di-update setiap kali user menanyakan pertanyaan belajar baru. |

> **Aturan Handoff Belajar:** Setiap kali user bertanya hal baru untuk memahami konsep/kode/demo proyek ini di sesi mana pun, jelaskan dengan bahasa yang mudah dipahami **dan langsung tambahkan Q&A tersebut ke Bagian 7 (`Log Tanya-Jawab Belajarku`) di `CATATAN_BELAJAR.md`**.

---

## 4. Ringkasan Angka Kunci Terverifikasi (Baseline & 4 Skenario)

- **Top 5 Ranking SAW (Baseline AHP):**
  1. `#1 A50` — Indosat HiFi 300 Mbps (`V = 0.6977`)
  2. `#2 A31` — ICONNET 20 Mbps (`V = 0.6761`)
  3. `#3 A06` — Biznet Home Internet 0D 65 Mbps (`V = 0.6698`)
  4. `#4 A15` — MyRepublic MyGamer 250 Mbps (`V = 0.6544`)
  5. `#5 A01` — IndiHome JITU 1P 30 Mbps (`V = 0.6519`)
- **Skenario 2 (Sensitivity & Scenario Analysis):**
  - *Mode Hemat Biaya / Mahasiswa* (`C1=0.52, C5=0.18`): **Rank Reversal** → `#1 A31` ICONNET 20 Mbps (`V = 0.7182`), Spearman $\rho = 0.5365$.
  - *Mode Kecepatan Tinggi / WFH* (`C3=0.48`): `#1 A50` (`V = 0.8191`), Spearman $\rho = 0.2881$.
  - *Mode Jangkauan Luas & TV Keluarga* (`C4=0.30, C2=0.25`): **Rank Reversal** → `#1 A30` CBN Fiber 300 Mbps (`V = 0.7429`), Spearman $\rho = 0.2732$.
- **Skenario 3 (What-If Promo pada `A31`):**
  - `C1: Rp 219.000 -> Rp 197.000`, `C5: Rp 250.000 -> Rp 50.000` (admin minimal promo bebas instalasi, bukan 0 agar valid untuk normalisasi Cost SAW) → `A31` naik dari `#2 (0.6761)` ke **`#1 (0.7407)`**.
- **Skenario 4 (Goal Seeking `A31` menyalip `A50`):**
  - Jalur `C1` (Harga Bulanan): `Rp 219.000 -> Rp 181.300` (impas `Rp 181.504`) → Verifikasi SAW: `#1 (0.6761 > 0.6760)`.
  - Jalur `C3` (Kecepatan): `20.0 Mbps -> 50.2 Mbps` (impas `50.03 Mbps`) → Verifikasi SAW: `#1 (0.6979 > 0.6977)`.

---

## 5. Environment & Perintah Cepat

- **Virtual Environment:** `./venv/bin/python` (Python 3.12.3; dependensi tercantum di `requirements.txt`: `fastapi`, `uvicorn`, `numpy`, `httpx` untuk FastAPI `TestClient`).
- **Jalankan Aplikasi Web:**
  ```bash
  ./venv/bin/uvicorn backend.main:app --reload --port 8000
  # Akses di http://localhost:8000
  ```
- **Jalankan Verifikasi, Uji Skenario & QA Penuh:**
  ```bash
  ./venv/bin/python scripts/verify_calculations.py
  ./venv/bin/python scripts/test_scenarios.py
  ./venv/bin/python scripts/run_qa_audit.py
  ```

---

## 6. Progres Belajar Terakhir (Handoff Sesi Berikutnya)

- **Terakhir diperbarui:** 27 November 2026
- **Materi yang sudah dipelajari & dicatat di `CATATAN_BELAJAR.md` (Bagian 7):**
  - `Q1` — Gambaran besar final project SPK (AHP + SAW + Decision Analysis) dan seluruh komponen yang sudah dibangun.
  - `Q2` — Konsep dasar AHP, Skala Saaty 1–9, sifat diagonal/resiprokal, arti angka desimal dari *geometric mean* Siregar & Wulandari (2021), dan fungsi Tabel *Random Index* (RI) Saaty (`RI = 1.12` untuk `n = 5`).
  - `Q3` — Alasan Skala Saaty memakai `1, 3, 5, 7, 9` sebagai patokan utama + `2, 4, 6, 8` sebagai nilai tengah (Hukum Miller $7 \pm 2$), tabel lengkap matriks 5×5 ($A$ & Normalisasi), serta rincian penuh perkalian 5 baris uji konsistensi ($\text{WS}_1$–$\text{WS}_5$, $\text{CV}_1$–$\text{CV}_5$, $\lambda_{\text{maks}} = 5.28254$, $\text{CI} = 0.07063$, $\text{CR} = 0.0631 \le 0.10$).
  - `Q4` — Bedah lengkap hitungan **SAW** (4 langkah dari Matriks $X$, pencarian ekstrem Min/Max, normalisasi Cost $\min/x$ vs Benefit $x/\max$, perkalian bobot AHP $V_i = \sum w_j r_{ij}$) + bedah duel head-to-head kenapa `#1 A50` (`0.6977`) menang tipis `+0.0216` atas `#2 A31` (`0.6761`) dan `#3 A06` (`0.6698`).
- **Rekomendasi lanjutan belajar di sesi berikutnya:**
  1. Bedah 3 fitur **Decision Analysis** (*What-If*, *Sensitivity/Rank Reversal/Spearman's $\rho$*, *Goal Seeking*).
  2. Bedah alur kode (`database.py`, `madm_engine.py`, `main.py`, `index.html`).
  3. Latihan simulasi tanya-jawab ala dosen penguji.
