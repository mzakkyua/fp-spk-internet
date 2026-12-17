# Sistem Pendukung Keputusan (SPK) Pemilihan Provider Internet Rumah

Aplikasi web **Sistem Pendukung Keputusan (SPK)** berbasis *Multi-Attribute Decision Making* (**MADM**) untuk **Topik 12 — Pemilihan Provider Internet Rumah**, menggunakan metode **Analytical Hierarchy Process (AHP)** untuk pembobotan kriteria dan **Simple Additive Weighting (SAW)** untuk perankingan 50 paket ISP di Indonesia.

> **100% Offline-Ready & Terverifikasi:** Seluruh aset tampilan & grafik disajikan lokal tanpa internet, serta perhitungan sistem **100% identik hingga 4 angka di belakang koma** terhadap perhitungan manual (`20/20 PASS`).

---

## Peta Panduan untuk Anggota Kelompok (Mulai Baca dari Sini!)

Kalau baru clone repo ini untuk belajar materi SPK atau persiapan presentasi EAS, ikuti urutan berikut:

| Tujuan | File yang Dibuka | Keterangan |
|:---|:---|:---|
| **Pembagian Tugas 3 Orang & Cara Demo** | [`PANDUAN_KELOMPOK.md`](PANDUAN_KELOMPOK.md) | Pembagian peran **khusus materi & perhitungan SPK** (tanpa pembagian coding website), checklist paham, skrip presentasi 6 menit, & panduan lengkap tiap menu web. |
| **Belajar Visual AHP & Skala Saaty** | [`docs/belajar_visual_ahp.html`](docs/belajar_visual_ahp.html) | **Double-click langsung di browser** (tanpa server!) untuk main timbangan Skala Saaty, Heatmap Matriks 5×5 → Bobot, dan Meteran Uji CR. |
| **Belajar Konsep & Bocoran Tanya-Jawab** | [`CATATAN_BELAJAR.md`](CATATAN_BELAJAR.md) | Penjelasan bahasa santai (AHP, SAW, duel #1 vs #2, Decision Analysis) + 8 bocoran pertanyaan dosen & jawabannya. |
| **Draf Laporan Akhir (Bab 1–4 + Pustaka)** | [`data/bahan_laporan_eas.md`](data/bahan_laporan_eas.md) | Naskah lengkap Bab 1–4, 4 fase keputusan, 4 skenario uji, dan Daftar Pustaka APA 7th terverifikasi dari 3 PDF asli di `references/`. |
| **Tabel Perhitungan Manual Lengkap** | [`data/audit_hasil_manual.md`](data/audit_hasil_manual.md) | Tabel langkah demi langkah AHP + seluruh 50 baris Matriks $X$, Matriks $R$, dan skor $V_i$. |
| **Bukti Quality Assurance (QA)** | [`data/qa_report.md`](data/qa_report.md) | Hasil audit otomatis `20/20 PASS` (akurasi 4 desimal, API, keamanan, aset offline, & sinkronisasi dokumen). |

---

## Ringkasan Kriteria & Hasil Kunci (Baseline)

Lima kriteria penilaian beserta matriks perbandingan berpasangan AHP default mengacu langsung pada **Siregar & Wulandari (2021)** (*JIKI*, Vol. 2 No. 2, hal. 177–186, DOI: `10.24127/jiki.v2i2.1708`), didukung **Kurnialensya (2025)** dan **Rahmadan et al. (2026)** (seluruh PDF asli tersedia di `references/`):

| Kode | Kriteria | Kategori | Satuan / Skala | Bobot AHP ($w$) |
|:---:|:---|:---:|:---|:---:|
| **C1** | Harga Bulanan | `Cost` | Rupiah/bulan (Rp) | `0.33435` (`33.43%`) |
| **C2** | Area yang Didukung | `Benefit` | Skor Cakupan Wilayah (1–100) | `0.29655` (`29.65%`) |
| **C3** | Kecepatan Internet | `Benefit` | Mbps | `0.21628` (`21.63%`) |
| **C4** | Ketersediaan TV Kabel | `Benefit` | Skor Layanan TV Kabel (1–100) | `0.07202` (`7.20%`) |
| **C5** | Biaya Registrasi | `Cost` | Rupiah (Rp, wajib `> 0`) | `0.08080` (`8.08%`) |

* **Uji Konsistensi AHP Default:** $\lambda_{\text{maks}} = 5.2825$, $\text{CI} = 0.0706$, $\text{RI} (n=5) = 1.12$, **`CR = 0.0631 <= 0.10` (`KONSISTEN`)**.
* **Top 3 Rekomendasi SAW (dari 50 Paket, 10 Provider):**
  1. **#1 `A50` — Indosat HiFi 300 Mbps** (`V = 0.6977`)
  2. **#2 `A31` — ICONNET 20 Mbps** (`V = 0.6761`)
  3. **#3 `A06` — Biznet Home Internet 0D 65 Mbps** (`V = 0.6698`)

---

## Cara Menjalankan & Menggunakan Website

### 1. Instalasi Versi Utama (`v1-python-fastapi/`, Cukup Sekali di Laptop Masing-Masing)

```bash
git clone https://github.com/mzakkyua/fp-spk-internet.git
cd fp-spk-internet/v1-python-fastapi
```

* **Linux / macOS:**
  ```bash
  python3 -m venv venv
  source venv/bin/activate
  pip install -r requirements.txt
  ```
* **Windows (PowerShell / CMD):**
  ```powershell
  python -m venv venv
  .\venv\Scripts\activate
  pip install -r requirements.txt
  ```

### 2. Menyalakan Aplikasi Web (Dual-Portal: User Umum & Panel Admin)

```bash
cd fp-spk-internet/v1-python-fastapi
uvicorn backend.main:app --reload --port 8000
```
Buka browser ke *(tekan `Ctrl + C` di terminal untuk berhenti)*:
- **Portal Pengguna Umum (`/`):** `http://localhost:8000/` (antarmuka ramah konsumen dengan pilihan gaya pakai, filter budget/kecepatan, alasan rekomendasi bahasa Indonesia, tray bandingkan, dan modal perbandingan 2 sampai 3 paket).
- **Login Panel Admin / Analis (`/admin/login`):** `http://localhost:8000/admin/login`
  - **Email:** `admin@spk.local`
  - **Sandi:** `admin123`
- **Panel Admin / Analis (`/admin`):** `http://localhost:8000/admin` (memuat 5 modul analitis lengkap + tombol `Portal User` dan `Keluar`).

*(Ingin mencoba versi alternatif **Laravel 13 + Rust + MySQL**? Lihat panduan lengkapnya di [`v2-laravel-rust/README.md`](v2-laravel-rust/README.md).)*

### 3. Panduan Singkat 5 Menu Panel Admin
1. **Dashboard & Ranking:** Podium Top 3, grafik Top 10, Radar Chart perbandingan 2 paket, dan tabel ranking 50 paket.
2. **Data Alternatif:** Lihat, tambah, edit, hapus, Import/Export CSV, dan Reset 50 data default (peringatan otomatis jika `< 45` data).
3. **Kriteria & Bobot AHP:** Edit matriks perbandingan 5×5, uji konsistensi CR, tombol **`Demo Matriks Tidak Konsisten`** (menunjukkan penolakan `CR > 0,10`), dan **`Reset Default Jurnal (2021)`**.
4. **Audit Hitung Manual:** Tabel transparan Matriks $A$, Normalisasi AHP, `WS`/`CV`, Min/Max SAW, substitusi rumus Top 3, dan switcher 50 baris (**Matriks R / X / Terbobot**).
5. **Simulasi & Sensitivitas (*Decision Analysis*):**
   * **Sensitivity & Scenario Analysis:** 4 preset (*Baseline*, *Hemat Biaya*, *WFH*, *TV Keluarga*) + 5 slider bobot + deteksi *Rank Reversal* & *Spearman's $\rho$*.
   * **What-If Analysis:** Simulasi ubah data paket + tombol cepat **`Muat Skenario Promo A31`**.
   * **Goal Seeking:** Hitung mundur target harga/kecepatan agar runner-up menyalip peringkat #1.
* **Mode Presentasi (Tombol `P` di keyboard / kanan atas):** Menciutkan sidebar, memperbesar teks/grafik untuk layar proyektor, dan menyembunyikan tombol hapus/reset data.

### 4. Menjalankan Verifikasi & Audit QA Otomatis

```bash
cd fp-spk-internet/v1-python-fastapi
python scripts/verify_calculations.py      # Cek akurasi manual vs engine (4 desimal)
python scripts/test_scenarios.py           # Uji 4 skenario end-to-end pada server live
python scripts/run_qa_audit.py             # Audit penuh 20/20 PASS -> ../data/qa_report.md
python scripts/generate_excel_workbooks.py # Bangun ulang 2 workbook Excel di ../excel/
```

---

## Struktur Direktori

```text
fp-spk-internet/
├── v1-python-fastapi/            # Aplikasi Web Utama (Python + FastAPI + SQLite)
│   ├── backend/                  # main.py, database.py, madm_engine.py
│   ├── frontend/                 # portal.html, admin-login.html, index.html & static/
│   ├── scripts/                  # verify_calculations.py, test_scenarios.py, run_qa_audit.py, generate_excel_workbooks.py
│   ├── requirements.txt          # Dependensi Python
│   └── README.md                 # Panduan khusus versi Python/FastAPI
├── v2-laravel-rust/              # Aplikasi Web Alternatif (Laravel 13 + Rust f64 + MySQL 8)
│   ├── laravel-app/              # Dual-Portal Blade + Tailwind v4 + Vite + Eloquent
│   ├── rust-engine/              # Engine native Rust f64 (AHP + SAW + Decision Analysis)
│   ├── DESIGN.md                 # Sistem desain Editorial Riset
│   └── README.md                 # Panduan khusus versi Laravel + Rust
├── data/                         # Dataset & audit bersama (isp_alternatives.csv, spk_isp.db, audit_hasil_manual.md, bahan_laporan_eas.md, qa_report.md)
├── excel/                        # 2 Workbook Excel berumus hidup (01_Perhitungan_AHP_Saaty.xlsx & 02_Perhitungan_SAW_dan_Uji.xlsx)
├── laporan/                      # Laporan akhir Word siap kumpul (laporan_kelompok_kita.docx)
├── docs/                         # Panduan visual interaktif AHP (belajar_visual_ahp.html)
├── references/                   # Spesifikasi tugas resmi, slide kuliah & 3 PDF jurnal asli
├── README.md                     # Peta utama proyek & cara menjalankan
├── PANDUAN_KELOMPOK.md           # Pembagian peran 3 orang & alur demo 6 menit
├── CATATAN_BELAJAR.md            # Rangkuman materi mudah dipahami + bocoran Q&A dosen
├── PROJECT_CONTEXT.md            # Ringkasan konteks teknis proyek
└── GEMINI.md                     # Aturan akademik & protokol QA proyek
```
