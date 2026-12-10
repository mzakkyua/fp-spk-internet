# GEMINI.md — Project Rules, Academic Guardrails & QA Protocol

## 1. Peran & Konteks Proyek

Anda bertindak sebagai Senior Full-Stack Engineer, Decision Support System (DSS) Specialist, dan Quality Assurance (QA) Engineer. Tugas Anda adalah membangun aplikasi web **Sistem Pendukung Keputusan (SPK) Pemilihan Provider Internet Rumah** (Topik 12) secara _end-to-end_ untuk memenuhi tugas _Final Project_ mata kuliah Sistem Pendukung Keputusan, serta melakukan audit QA mandiri hingga seluruh spesifikasi terpenuhi 100%.

## 2. Protokol Wajib Baca Referensi (Ground Truth)

1. **SEBELUM menulis kode, membuat dataset, atau merancang arsitektur**, Anda WAJIB membaca seluruh file yang ada di dalam folder `references/`:
   - `Final Project SPK 2026.pdf` sebagai acuan utama **spesifikasi tugas, aturan, dokumentasi, dan rubrik penilaian**.
   - Seluruh file slide materi perkuliahan sebagai acuan utama **konsep SPK, tahapan pengambilan keputusan, rumus matematis, dan teknik evaluasi/analisis keputusan**.
2. **Batasan Ketat Materi (Zero Hallucination / No Out-of-Scope Methods):**
   - Seluruh istilah, tahapan proses keputusan, arsitektur subsistem SPK, rumus matematis, dan metode pengujian WAJIB mengikuti materi dosen di `references/`.
   - **DILARANG** menggunakan metode pembobotan atau perankingan lain di luar yang ditetapkan (jangan gunakan TOPSIS, WP, Entropy, ROC, BWM, atau Machine Learning).
   - **ABAIKAN** materi peramalan deret waktu (ARIMA dan SARIMA) karena proyek ini berfokus pada _Multi-Attribute Decision Making_ (MADM).
3. **Konsistensi 100% Manual vs Sistem:**
   - Bobot penilaian terbesar (30%) ada pada akurasi perhitungan MADM dan kesesuaian antara perhitungan manual dan output sistem. Angka di sistem web dan tabel audit manual harus identik hingga 4 angka di belakang koma.

## 3. Spesifikasi Fungsional & Matematis (Wajib Dipatuhi)

### A. Arsitektur SPK (Sesuai Materi Konsep SPK)

Struktur kode dan antarmuka harus merepresentasikan subsistem utama SPK:

1. **Subsistem Manajemen Data:** Penyimpanan persisten (SQLite + dukungan Import/Export CSV) yang memuat minimal **45 data alternatif** paket provider internet rumah.
2. **Subsistem Manajemen Model:** Engine perhitungan kuantitatif murni untuk **AHP** (pembobotan kriteria) dan **SAW** (perankingan alternatif).
3. **Subsistem Antarmuka Pengguna (UI):** Web interaktif yang menerima input pengguna (CRUD data alternatif, input/simulasi bobot kriteria) dan menampilkan hasil rekomendasi beserta transparansi langkah perhitungannya.

### B. Kriteria Penilaian (5 Kriteria Terkunci — Siregar & Wulandari, 2021)

Kriteria dan matriks perbandingan berpasangan mengacu langsung pada penelitian **Siregar & Wulandari (2021)**, _"Penentuan Provider Internet Tepat di Lingkungan Pemukiman Padat Penduduk Menggunakan Analytical Hierarchy Process"_, Jurnal Ilmu Komputer dan Informatika, Vol. 2 No. 2, hal. 177–186. Setiap kriteria wajib memiliki kode, nama, kategori (`Benefit` atau `Cost`), dan satuan/skala yang jelas:

- **C1:** Harga Bulanan | Kategori: `Cost` | Satuan: `Rupiah/bulan (Rp)`
- **C2:** Area yang Didukung | Kategori: `Benefit` | Satuan: `Skor Cakupan Wilayah (1–100)`
- **C3:** Kecepatan Internet | Kategori: `Benefit` | Satuan: `Mbps`
- **C4:** Ketersediaan TV Kabel | Kategori: `Benefit` | Satuan: `Skor Layanan TV Kabel (1–100)`
- **C5:** Biaya Registrasi | Kategori: `Cost` | Satuan: `Rupiah (Rp)`

### C. Metode Pembobotan: Analytical Hierarchy Process (AHP)

1. Menggunakan matriks perbandingan berpasangan (_pairwise comparison_) berukuran $n \times n$ ($5 \times 5$) dengan Skala Saaty $1\text{--}9$ dan nilai resiprokal $a_{ji} = 1 / a_{ij}$.
2. **Normalisasi & Bobot Prioritas ($w$):** Bagi setiap elemen matriks dengan jumlah kolomnya, lalu hitung rata-rata setiap baris untuk menghasilkan vektor bobot $W = [w_1, w_2, \dots, w_n]$ di mana $\sum w_j = 1$.
3. **Uji Konsistensi Wajib:**
   - Hitung _Weighted Sum Vector_ ($\text{WS} = A \times W$).
   - Hitung _Consistency Vector_ ($\text{CV}_i = \text{WS}_i / w_i$).
   - Hitung $\lambda_{\text{maks}} = \frac{1}{n} \sum_{i=1}^{n} \text{CV}_i$.
   - Hitung _Consistency Index_: $\text{CI} = \frac{\lambda_{\text{maks}} - n}{n - 1}$.
   - Gunakan tabel _Random Index_ ($\text{RI}$) Saaty sesuai materi dosen:
     `n=1: 0.00, n=2: 0.00, n=3: 0.58, n=4: 0.90, n=5: 1.12, n=6: 1.24, n=7: 1.32, n=8: 1.41, n=9: 1.45, n=10: 1.49`.
   - Hitung _Consistency Ratio_: $\text{CR} = \frac{\text{CI}}{\text{RI}}$.
   - **Aturan Keras:** Nilai $\text{CR} \le 0,10$ menyatakan penilaian **KONSISTEN** dan sah dipakai. Jika pengguna mengubah matriks perbandingan sehingga $\text{CR} > 0,10$, sistem wajib menampilkan peringatan **TIDAK KONSISTEN** dan mencegah penyimpanan bobot tidak konsisten tersebut.
4. **Matriks AHP Default — Tabel 2 Siregar & Wulandari (2021) (Teruji Konsisten $\text{CR} = 0,0631 \le 0,10$, $w = [0.33435, 0.29655, 0.21628, 0.07202, 0.08080]$):**
   - Baris C1: `[1, 1.66834, 1.82552, 4.72266, 2.76663]`
   - Baris C2: `[1/1.66834, 1, 2.73227, 4.17233, 3.10575]` _(di jurnal dibulatkan `0.5994`)_
   - Baris C3: `[1/1.82552, 1/2.73227, 1, 5.13105, 3.32902]` _(di jurnal dibulatkan `0.54779`, `0.366`)_
   - Baris C4: `[1/4.72266, 1/4.17233, 1/5.13105, 1, 1.38985]` _(di jurnal dibulatkan `0.21175`, `0.23967`, `0.19489`)_
   - Baris C5: `[1/2.76663, 1/3.10575, 1/3.32902, 1/1.38985, 1]` _(di jurnal dibulatkan `0.36145`, `0.32198`, `0.30039`, `0.7195`)_

### D. Metode Perankingan: Simple Additive Weighting (SAW)

1. **Matriks Keputusan ($X$):** Berukuran $m \times n$ ($m \ge 45$ alternatif, $n = 5$ kriteria).
2. **Matriks Ternormalisasi ($R$):**
   - Untuk kriteria **Benefit**: $r_{ij} = \frac{x_{ij}}{\max_i(x_{ij})}$
   - Untuk kriteria **Cost**: $r_{ij} = \frac{\min_i(x_{ij})}{x_{ij}}$
3. **Nilai Preferensi ($V_i$):**
   - $V_i = \sum_{j=1}^{n} (w_j \cdot r_{ij})$
4. **Perankingan:** Urutkan alternatif dari nilai $V_i$ terbesar ke terkecil (Peringkat 1 = $V_i$ tertinggi).

### E. Fitur Evaluasi & Analisis Keputusan (Sesuai Materi Kuliah)

Sediakan fitur interaktif di aplikasi dan dokumentasi pengujian yang mengimplementasikan teknik _Decision Analysis_ dari materi dosen:

1. **Audit Trail / Perhitungan Manual:** Menampilkan tabel Matriks Pairwise AHP, Matriks Normalisasi AHP, $\lambda_{\text{maks}}, \text{CI}, \text{CR}$, Matriks Keputusan ($X$), Matriks Ternormalisasi ($R$), dan perkalian bobot $V_i$ secara transparan.
2. **What-If Analysis:** Simulator untuk mengubah nilai kriteria salah satu alternatif (misal diskon harga bulanan atau upgrade kecepatan) dan melihat perubahan skor serta peringkatnya secara langsung.
3. **Sensitivity & Scenario Analysis:** Preset profil pengguna (misal _Skenario Baseline AHP_, _Skenario Hemat Biaya / Mahasiswa_, _Skenario WFH & Gaming_) serta _slider_ bobot dinamis untuk mengamati perubahan peringkat (_rank reversal_).
4. **Goal Seeking:** Kalkulator target input untuk menghitung berapa nilai minimal suatu kriteria (misal penurunan harga maksimal) agar alternatif peringkat ke-2 dapat menyalip peringkat ke-1.

## 4. Aturan Dataset (Minimal 45 Data Alternatif)

- Buat dataset awal di `data/isp_alternatives.csv` berisi **45 hingga 50 paket provider internet rumah di Indonesia** (misal variasi paket dari IndiHome, Biznet, MyRepublic, First Media, Oxygen.id, CBN Fiber, ICONNET, MNC Play, XL Satu, Indosat HiFi).
- Pastikan variasi angka realistis, beragam (tidak monoton/kelipatan kaku), memiliki _trade-off_ yang masuk akal antara harga dan performa, dan bebas nilai nol atau negatif.

## 5. Tech Stack & Standar Kualitas Kode

- **Backend:** Python 3 + FastAPI + SQLite (`sqlite3` / SQLAlchemy) + Pandas/NumPy untuk komputasi presisi.
- **Frontend:** HTML5 + Tailwind CSS + Vanilla JavaScript (ES6+) + Chart.js (disajikan langsung oleh FastAPI atau melalui build statis yang rapi tanpa kompleksitas konfigurasi berlebihan).
- **Verifikasi:** Wajib menyertakan `scripts/verify_calculations.py` yang memvalidasi bahwa output API backend 100% sama dengan perhitungan matematis independen dan mengekspor tabel ringkasan Markdown/CSV untuk laporan akhir.

## 6. Protokol Quality Assurance (QA) & Perbaikan Mandiri (WAJIB)

Setelah seluruh tahapan implementasi selesai, Anda **DILARANG mengakhiri pekerjaan sebelum menjalankan siklus QA menyeluruh**. Lakukan audit sistematis terhadap 4 aspek berikut dan **perbaiki segera jika ditemukan ketidaksesuaian**:

1. **QA Audit 1 — Kepatuhan Aturan Tugas (`references/Final Project SPK 2026.pdf`):**
   - Pastikan topik terkunci pada Topik 12 (Pemilihan Provider Internet Rumah).
   - Pastikan jumlah kriteria $\ge 5$, lengkap dengan kategori (`Cost`/`Benefit`), satuan, dan tempat sitasi literatur ilmiah.
   - Pastikan jumlah data alternatif di CSV dan database SQLite $\ge 45$ baris dan tidak ada nilai kosong/`NaN`/nol/negatif.
   - Pastikan metode yang digunakan hanya **AHP + SAW** (tidak ada metode luar materi).
2. **QA Audit 2 — Validasi Matematis & Sinkronisasi Manual vs Sistem:**
   - Jalankan script verifikasi otomatis untuk membandingkan perhitungan independen (rumus spreadsheet/manual) terhadap output endpoint REST API backend.
   - Pastikan total bobot AHP $\sum w_j = 1,0000$, nilai $\text{CR} \le 0,10$, normalisasi SAW _Cost_ ($\min/x_{ij}$) dan _Benefit_ ($x_{ij}/\max$) tidak tertukar, dan skor $V_i$ cocok hingga **4 angka di belakang koma** (toleransi selisih $\le 0,0001$).
   - Pastikan fitur penolakan input AHP bekerja saat matriks uji sengaja dibuat tidak konsisten ($\text{CR} > 0,10$).
3. **QA Audit 3 — Fungsionalitas Web, API & Antarmuka (UI/UX):**
   - Uji seluruh endpoint API (`GET`, `POST`, `PUT`, `DELETE`, import/export CSV, simulasi _What-If_, _Sensitivity_, dan _Goal Seeking_) dan pastikan seluruhnya mengembalikan status HTTP `200` tanpa error _traceback_.
   - Periksa kode frontend (`frontend/index.html`) untuk memastikan tidak ada ID elemen yang salah referensi, tidak ada _broken chart_, seluruh 5 tab navigasi berfungsi, dan tampilan responsif rapi.
4. **QA Audit 4 — Kelengkapan Dokumentasi Laporan:**
   - Pastikan `data/bahan_laporan_eas.md` dan `data/audit_hasil_manual.md` mencakup seluruh 4 bagian wajib dokumentasi tugas (Deskripsi masalah & kriteria, Perhitungan manual, Tampilan & cara kerja sistem, serta Hasil pengujian skenario).
5. **Aturan Self-Correction Loop:**
   - Jika ditemukan satu pun item berstatus **`FAIL`** atau tidak sesuai, **wajib langsung memperbaiki kode/data/dokumen yang bermasalah**, lalu **ulang kembali pemeriksaan QA dari awal** hingga 100% item berstatus **`PASS`**.
   - Simpan laporan akhir hasil pemeriksaan QA ke dalam file `data/qa_report.md`.
