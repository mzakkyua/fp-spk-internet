# Panduan Kerja Kelompok, Pembagian Peran & Penggunaan Aplikasi (3 Orang)

> **Fokus Utama Mata Kuliah SPK:** Pembagian tugas di bawah ini **100% berfokus pada konsep, kriteria, perhitungan matematis MADM (AHP + SAW), dan analisis keputusan**—bukan pembagian pembuatan/coding website. Aplikasi web digunakan bersama oleh seluruh anggota sebagai alat bantu hitung, verifikasi 4 desimal, dan media demo saat presentasi.

---

## 1. Pembagian Peran Kelompok (3 Orang — Murni Materi & Perhitungan SPK)

| Peran | Fokus Materi SPK yang Dikuasai | Bagian Laporan & Presentasi | File Wajib Dibaca |
|:---|:---|:---|:---|
| **Anggota 1** *(Konsep SPK, Kriteria & Data)* | • Masalah semi-terstruktur & 4 Fase Keputusan (*Intelligence → Design → Choice → Implementation*).<br>• Justifikasi **5 Kriteria (`C1–C5`)**, perbedaan `Cost` vs `Benefit`, dan 3 jurnal referensi asli.<br>• Penjelasan **50 data alternatif** (10 provider ISP, syarat minimal 45 data, alasan biaya registrasi `C5 > 0`). | • **Bab 1** Laporan Akhir<br>• **Presentasi Menit `00:00 – 01:45`**<br>• Menunjukkan Tab **Data Alternatif** | • `data/bahan_laporan_eas.md` (Bab 1 & Daftar Pustaka)<br>• `CATATAN_BELAJAR.md` (Bagian 1–2)<br>• `data/isp_alternatives.csv` |
| **Anggota 2** *(Perhitungan AHP & Uji Konsistensi)* | • Alasan kombinasi **AHP + SAW**.<br>• Konsep **Skala Saaty 1–9**, diagonal `= 1`, sifat resiprokal $1/a_{ij}$, dan sumber Matriks Pairwise Tabel 2 (*Siregar & Wulandari, 2021*).<br>• Langkah hitung manual AHP: Jumlah kolom → Normalisasi → Vektor Bobot $W$ → *Weighted Sum* ($\text{WS}$) → *Consistency Vector* ($\text{CV}$) → $\lambda_{\text{maks}} = 5.2825$, $\text{CI} = 0.0706$, $\text{RI} = 1.12$, **`CR = 0.0631 <= 0.10` (KONSISTEN)**.<br>• Penjelasan selisih `CR = 0.0631` (rumus slide dosen) vs `0.0794` (hal. 181 jurnal). | • **Bab 2.1** Laporan Akhir (Manual AHP)<br>• **Presentasi Menit `01:45 – 03:45`**<br>• Menunjukkan Tab **Kriteria & Bobot AHP** + demo penolakan `CR > 0,10` | • `docs/belajar_visual_ahp.html` *(buka langsung di browser!)*<br>• `data/bahan_laporan_eas.md` (Bab 2.1)<br>• `data/audit_hasil_manual.md` (Bagian 2)<br>• `CATATAN_BELAJAR.md` (Bagian 3A & Q2–Q3) |
| **Anggota 3** *(Perhitungan SAW & Evaluasi Keputusan)* | • Langkah hitung manual **SAW** untuk 50 paket: nilai ekstrem Min (`C1, C5`) & Max (`C2, C3, C4`), normalisasi `Cost` ($\min/x$) vs `Benefit` ($x/\max$), penjumlahan terbobot $V_i = \sum w_j \cdot r_{ij}$.<br>• Bedah duel **#1 `A50` (`0.6977`)** vs **#2 `A31` (`0.6761`)** vs **#3 `A06` (`0.6698`)**.<br>• **Evaluasi & Decision Analysis (4 Skenario):** *Sensitivity & Scenario Analysis* (*Rank Reversal* & *Spearman's $\rho$*), *What-If Analysis* (Promo A31 → `#1 0.7407`), dan *Goal Seeking* (`Rp 181.300` atau `50.2 Mbps`). | • **Bab 2.2** (Manual SAW) & **Bab 4** (Pengujian Skenario)<br>• **Presentasi Menit `03:45 – 06:00`**<br>• Menunjukkan Tab **Dashboard**, **Audit Manual (SAW)**, dan **Simulasi & Sensitivitas** | • `data/bahan_laporan_eas.md` (Bab 2.2 & Bab 4)<br>• `data/audit_hasil_manual.md` (Bagian 3–4)<br>• `CATATAN_BELAJAR.md` (Bagian 3B, 5, 6 & Q4) |

> **Aturan Kompak Kelompok:** Setiap anggota wajib hafal minimal **5 angka kunci bersama**:
> 1. Jumlah kriteria = **5** (`C1, C5` = Cost; `C2, C3, C4` = Benefit)
> 2. Jumlah data = **50 paket ISP** dari **10 provider** (minimal tugas: 45)
> 3. Consistency Ratio AHP = **`0.0631 <= 0.10` (KONSISTEN)**
> 4. Juara #1 Baseline = **`A50` Indosat HiFi 300 Mbps (`0.6977`)**, Juara #2 = **`A31` ICONNET 20 Mbps (`0.6761`)**
> 5. Selisih hitung manual vs aplikasi = **`0.0000`** (identik hingga 4 desimal)

---

## 2. Checklist Target Paham Tiap Anggota (Sebelum Sidang)

### Checklist Anggota 1 (Konsep, Kriteria & Data)
- [ ] Bisa menjelaskan kenapa pemilihan ISP rumah termasuk **masalah semi-terstruktur**.
- [ ] Hafal 4 fase pengambilan keputusan (*Intelligence, Design, Choice, Implementation*).
- [ ] Hafal 5 kriteria (`C1–C5`), tipe (`Cost`/`Benefit`), satuan, dan 3 jurnal aslinya di folder `references/`.
- [ ] Bisa menjawab kenapa `C5` (Biaya Registrasi) tidak boleh `Rp 0` (mencegah pembagian dengan nol pada rumus Cost SAW $\min/x$).

### Checklist Anggota 2 (AHP & Uji Konsistensi)
- [ ] Bisa menjelaskan **Skala Saaty 1–9** dan sifat resiprokal ($a_{ji} = 1 / a_{ij}$).
- [ ] Bisa menjelaskan 3 langkah mengubah Matriks 5×5 → Bobot $W$ (`33.43%`, `29.65%`, `21.63%`, `7.20%`, `8.08%`).
- [ ] Bisa menjelaskan arti **CR $\le 0,10$** ("tes apakah penilaian kita plin-plan") dan nilai $\text{RI} = 1,12$ untuk $n = 5$.
- [ ] Siap menjawab perbedaan `CR = 0.0631` (rumus *Consistency Vector* slide dosen) vs `0.0794` (*column-sum dot product* hal. 181 jurnal *Siregar & Wulandari, 2021*).

### Checklist Anggota 3 (SAW & Decision Analysis)
- [ ] Bisa membedakan rumus normalisasi **Cost** ($\min / x_{ij}$) vs **Benefit** ($x_{ij} / \max$).
- [ ] Bisa menjelaskan kenapa paket mahal `A50` (`Rp 579rb`) bisa mengalahkan paket termurah `A31` (`Rp 219rb`) dengan selisih tipis `+0.0216`.
- [ ] Bisa membedakan **What-If** (ubah data paket), **Sensitivity** (ubah bobot kriteria), dan **Goal Seeking** (hitung mundur target input).
- [ ] Bisa menjelaskan arti ***Rank Reversal*** dan ***Spearman's Rho* ($\rho$)** pada 4 skenario uji.

---

## 3. Alur Presentasi Kelompok (±6 Menit) & Kalimat Transisi

1. **`00:00 – 01:45` — Anggota 1 (Masalah, Kriteria & Data):**
   - Jelaskan latar belakang masalah, 4 fase keputusan, 5 kriteria + jurnal acuan, dan 50 paket ISP.
   - Tunjukkan singkat menu **Data Alternatif** di aplikasi.
   - *Transisi:* *"Setelah 5 kriteria dan 50 data paket siap, bagaimana cara menentukan bobot kepentingan tiap kriteria secara objektif dan teruji konsistensinya? Bagian AHP akan dijelaskan oleh [Nama Anggota 2]."*
2. **`01:45 – 03:45` — Anggota 2 (Pembobotan AHP & Uji CR):**
   - Buka menu **Kriteria & Bobot AHP** → jelaskan matriks 5×5 Tabel 2 & status hijau **`CR = 0.0631` (KONSISTEN)**.
   - Klik **`Demo Matriks Tidak Konsisten`** → tunjukkan status merah (`TIDAK KONSISTEN`) & tombol simpan otomatis terkunci! Lalu klik **`Reset Default Jurnal (2021)`**.
   - Buka menu **Audit Hitung Manual** bagian atas → tunjukkan tabel `WS_i`, `CV_i`, $\lambda_{\text{maks}}$, `CI`, `CR`.
   - *Transisi:* *"Setelah bobot AHP teruji konsisten, langkah selanjutnya adalah menormalisasi dan meranking seluruh 50 paket menggunakan SAW serta menguji ketangguhannya lewat Decision Analysis. Bagian ini akan dijelaskan oleh [Nama Anggota 3]."*
3. **`03:45 – 06:00` — Anggota 3 (Perankingan SAW & Decision Analysis):**
   - Buka **Dashboard & Ranking** → tunjukkan Podium Top 3, Grafik Top 10, dan Radar Chart `#1 A50` vs `#2 A31`.
   - Buka **Audit Hitung Manual** bagian SAW → tunjukkan acuan `Min/Max` dan rumus substitusi Top 3 (`0.6977` vs `0.6761`).
   - Buka **Simulasi & Sensitivitas**:
     - Klik **`Hemat Biaya / Mahasiswa`** → tunjukkan ***Rank Reversal*** (`A31` naik jadi `#1`, `0.7182`, Spearman $\rho = 0.5365$).
     - Klik **`Muat Skenario Promo A31`** (What-If) → tunjukkan `A31` naik ke `#1` (`0.7407`).
     - Klik **`Hitung Target Goal Seeking`** (`A31` vs `A50`, `C1`) → tunjukkan target eksak **`Rp 181.300`** beserta verifikasi SAW aktual.
   - Tutup dengan bukti verifikasi: manual vs sistem cocok 100% (selisih `0.0000`, QA `20/20 PASS`).

---

## 4. Panduan Lengkap Penggunaan Website (Untuk Semua Anggota)

Aplikasi berjalan **100% lokal (offline-ready tanpa internet)** sehingga aman saat ruang sidang tidak ada Wi-Fi.

### A. Cara Menjalankan di Laptop (Sekali Setup)

**1. Clone repository dari GitHub & masuk ke folder proyek:**
```bash
git clone https://github.com/mzakkyua/fp-spk-internet.git
cd fp-spk-internet
```

**2. Buat virtual environment & instal dependensi:**
- **Linux / macOS:**
  ```bash
  python3 -m venv venv
  source venv/bin/activate
  pip install -r requirements.txt
  ```
- **Windows (PowerShell / CMD):**
  ```powershell
  python -m venv venv
  .\venv\Scripts\activate
  pip install -r requirements.txt
  ```

**3. Jalankan server aplikasi:**
```bash
uvicorn backend.main:app --reload --port 8000
```
Lalu buka browser dan akses **`http://localhost:8000`**. *(Tekan `Ctrl + C` di terminal untuk mematikan server.)*

### B. Panduan Setiap Menu & Fitur Website

| Menu Sidebar | Fungsi Utama | Tombol Penting Saat Demo |
|:---|:---|:---|
| **1. Dashboard & Ranking** | Ringkasan KPI, Podium Juara #1–#3, Grafik Top 10, Radar Chart perbandingan 2 paket, dan tabel ranking lengkap 50 paket. | Dropdown **Paket A / Paket B** pada Radar Chart, kotak **Cari**, dan **Filter Provider**. |
| **2. Data Alternatif** | Mengelola 50 paket ISP di database SQLite (Tambah, Edit, Hapus, Import/Export CSV). Memunculkan peringatan otomatis jika data `< 45`. | **`+ Tambah Alternatif`**, **`Export CSV`**, **`Reset 50 Data Default`**. |
| **3. Kriteria & Bobot AHP** | Menampilkan 5 kriteria terkunci, editor Matriks Pairwise 5×5 (resiprokal otomatis), uji konsistensi CR, dan grafik bobot. | **`Hitung & Uji Konsistensi`**, **`Demo Matriks Tidak Konsisten`**, **`Reset Default Jurnal (2021)`**. |
| **4. Audit Hitung Manual** | Transparansi seluruh tabel hitung manual: Matriks $A$, Normalisasi AHP, `WS`/`CV`, Min/Max SAW, substitusi Top 3, dan tabel 50 data. | Switcher tampilan tabel: **Matriks R**, **Matriks X**, dan **Perkalian Bobot ($w_j \cdot r_{ij}$)**. |
| **5. Simulasi & Sensitivitas** | Lab *Decision Analysis*: Preset 4 skenario + 5 slider bobot + Spearman's $\rho$, *What-If Analysis*, dan *Goal Seeking Calculator*. | **`Hemat Biaya / Mahasiswa`**, **`Muat Skenario Promo A31`**, **`Hitung Target Goal Seeking`**. |
| **Mode Presentasi (Kanan Atas / Tombol `P`)** | Memperbesar teks & grafik agar tajam di proyektor 16:9, menciutkan sidebar otomatis, dan menyembunyikan tombol hapus/reset data agar aman dari salah klik. | Tekan tombol **`P`** di keyboard atau klik **`Mode Presentasi`** sebelum mulai presentasi. |

### C. Alat Bantu Belajar Visual (Tanpa Perlu Menyalakan Server!)
Untuk memahami **Skala Saaty 1–9**, **cara matriks 5×5 berubah jadi bobot (%)**, dan **uji konsistensi CR** secara visual, cukup **double-click** file berikut langsung di browser:
- **`docs/belajar_visual_ahp.html`**
