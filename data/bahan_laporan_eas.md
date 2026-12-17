# Bahan Laporan Akhir (EAS) — Final Project Sistem Pendukung Keputusan

**Judul Proyek:** Sistem Pendukung Keputusan (SPK) Pemilihan Provider Internet Rumah Menggunakan Metode *Analytical Hierarchy Process* (AHP) dan *Simple Additive Weighting* (SAW)  
**Topik:** Topik 12 — Sistem Pemilihan Provider Internet Rumah  
**Metode MADM:** Analytical Hierarchy Process (AHP) + Simple Additive Weighting (SAW)  
**Basis Referensi Utama:** Siregar & Wulandari (2021), Kurnialensya (2025), Rahmadan et al. (2026)

---

## BAB 1 — DESKRIPSI MASALAH, PROSES KEPUTUSAN, KRITERIA & DATA ALTERNATIF

### 1.1 Latar Belakang & Rumusan Masalah

Kebutuhan akan konektivitas internet rumah yang cepat, stabil, dan terjangkau semakin vital bagi aktivitas rumah tangga modern—mulai dari bekerja jarak jauh (*Work From Home* / WFH), pembelajaran daring, hiburan keluarga (*streaming* video resolusi tinggi dan TV kabel), hingga gim daring. Di Indonesia, konsumen dihadapkan pada puluhan pilihan paket layanan dari berbagai *Internet Service Provider* (ISP) rumah seperti IndiHome, Biznet, MyRepublic, First Media, Oxygen.id, CBN Fiber, ICONNET, MNC Play, XL Satu, dan Indosat HiFi.

Sebagaimana diidentifikasi oleh Siregar & Wulandari (2021) dan Rahmadan et al. (2026), banyaknya variasi harga langganan, cakupan wilayah, kecepatan internet, ketersediaan layanan TV kabel, serta biaya pemasangan sering menimbulkan *choice paralysis* (kebingungan dalam memilih) dan bias kognitif (*cognitive bias*)—misalnya calon pelanggan hanya tergiur harga bulanan murah tanpa mempertimbangkan cakupan area atau biaya registrasi yang tinggi. Permasalahan pemilihan provider internet rumah termasuk dalam kategori **masalah semi-terstruktur** (Gorry & Scott Morton, 1971; McLeod, 1998), karena sebagian parameter bersifat kuantitatif terukur (harga, kecepatan, biaya registrasi), sementara bobot tingkat kepentingan antarkriteria bergantung pada preferensi pengambil keputusan.

Oleh karena itu, dibangun sebuah **Sistem Pendukung Keputusan (SPK)** berbasis *Multi-Attribute Decision Making* (MADM) yang mengintegrasikan metode **Analytical Hierarchy Process (AHP)** untuk menentukan bobot prioritas kriteria secara konsisten (Siregar & Wulandari, 2021) dan metode **Simple Additive Weighting (SAW)** untuk menormalisasi serta meranking 50 paket provider internet rumah secara objektif dan transparan (Kurnialensya, 2025; Rahmadan et al., 2026).

### 1.2 Penerapan Empat Fase Proses Pengambilan Keputusan

Mengacu pada kerangka kerja tahapan pengambilan keputusan dalam materi perkuliahan (*02-Proses Pengambilan Keputusan*), penyelesaian masalah pemilihan provider internet rumah dipetakan ke dalam empat fase berikut:

1. **Fase Inteligensi (*Intelligence Phase*):**
   - Mengidentifikasi permasalahan utama konsumen dalam memilih paket internet rumah yang optimal di tengah banyaknya variasi paket ISP.
   - Mengumpulkan data spesifikasi 50 paket dari 10 provider internet rumah di Indonesia.
   - Menyusun *Problem Statement*: *"Calon pelanggan rumah tangga kesulitan menentukan paket provider internet rumah terbaik secara objektif karena adanya trade-off antara harga bulanan, luas cakupan area, kecepatan internet, ketersediaan TV kabel, dan biaya registrasi."*
2. **Fase Desain (*Design Phase*):**
   - Merumuskan model kuantitatif MADM dengan kombinasi **AHP** (pembobotan kriteria + uji konsistensi $\text{CR} \le 0,10$) dan **SAW** (normalisasi *Benefit/Cost* + penjumlahan terbobot $V_i$).
   - Menetapkan **5 kriteria penilaian** berdasarkan studi literatur ilmiah (Siregar & Wulandari, 2021) lengkap dengan kategori (`Cost`/`Benefit`) dan satuan ukurnya.
   - Menyusun **50 alternatif** paket internet rumah (`A01`–`A50`) sebagai kandidat solusi yang layak dievaluasi.
3. **Fase Pilihan (*Choice Phase*):**
   - Menjalankan perhitungan AHP dan SAW untuk menghasilkan urutan peringkat rekomendasi dari Peringkat #1 hingga Peringkat #50.
   - Melakukan evaluasi keputusan (*Decision Analysis*) berupa **What-If Analysis**, **Sensitivity & Scenario Analysis** (beserta uji korelasi peringkat *Spearman's Rho*), dan **Goal Seeking** untuk menguji ketangguhan (*robustness*) rekomendasi sebelum keputusan ditetapkan.
4. **Fase Implementasi (*Implementation Phase*):**
   - Mengimplementasikan model ke dalam aplikasi web SPK interaktif (FastAPI + SQLite + Executive SaaS CSS Lokal + Chart.js Lokal, 100% *offline-safe*) agar pengguna dapat mengelola data alternatif (CRUD & Import/Export CSV), menyimulasikan bobot preferensi, memverifikasi langkah hitung manual, dan mengeksekusi pemilihan paket ISP secara terukur.

### 1.3 Kriteria Penilaian & Justifikasi Literatur Ilmiah

Penentuan lima kriteria penilaian dan matriks perbandingan berpasangan AHP mengacu langsung pada penelitian **Siregar & Wulandari (2021)**, serta diperkuat oleh kesesuaian domain evaluasi ISP rumah dengan metode SAW pada **Kurnialensya (2025)** dan **Rahmadan et al. (2026)**.

| Kode | Nama Kriteria | Kategori | Satuan / Skala | Justifikasi & Referensi Literatur |
|:---:|:---|:---:|:---|:---|
| **C1** | **Harga Bulanan** | `Cost` | Rupiah/bulan (Rp) | Faktor pengeluaran rutin utama rumah tangga; semakin kecil nilai biaya bulanan semakin menguntungkan (Siregar & Wulandari, 2021; Kurnialensya, 2025; Rahmadan et al., 2026). |
| **C2** | **Area yang Didukung** | `Benefit` | Skor Cakupan Wilayah (1–100) | Menentukan ketersediaan jaringan fiber/infrastruktur ISP di lingkungan pemukiman; semakin luas jangkauan semakin mudah dipasang dan dipelihara (Siregar & Wulandari, 2021; Kurnialensya, 2025; Rahmadan et al., 2026). |
| **C3** | **Kecepatan Internet** | `Benefit` | Mbps | Menentukan kapasitas *bandwidth* untuk WFH, belajar daring, *streaming*, dan gim daring; semakin tinggi semakin baik (Siregar & Wulandari, 2021; Kurnialensya, 2025; Rahmadan et al., 2026). |
| **C4** | **Ketersediaan TV Kabel** | `Benefit` | Skor Layanan TV Kabel (1–100) | Nilai tambah layanan hiburan keluarga (*bundling* IPTV/TV kabel dan kelengkapan kanal); semakin lengkap semakin diminati rumah tangga (Siregar & Wulandari, 2021). |
| **C5** | **Biaya Registrasi** | `Cost` | Rupiah (Rp) | Biaya awal pemasangan/aktivasi perangkat yang dibayar saat mendaftar; semakin rendah biaya registrasi semakin meringankan pengguna (Siregar & Wulandari, 2021; Kurnialensya, 2025). |

> **Catatan Matematis Kriteria Cost (`C5`):** Pada seluruh 50 data alternatif, nilai `c5_biaya_registrasi` dijaga ketat bernilai positif realistis pada rentang `Rp 50.000`–`Rp 500.000` (tidak boleh `0`) agar tidak terjadi pembagian dengan nol maupun hasil nol seragam pada rumus normalisasi *Cost* SAW ($r_{ij} = \min_i(x_{ij}) / x_{ij}$).

### 1.4 Deskripsi Dataset 50 Alternatif Paket ISP

Dataset tersimpan di `data/isp_alternatives.csv` dan otomatis di-seed ke database SQLite `data/spk_isp.db`. Dataset terdiri atas **50 alternatif** (`A01`–`A50`, melampaui syarat minimal 45 data) yang merepresentasikan **10 provider internet rumah di Indonesia** (masing-masing 5 variasi paket):

| No | Provider | Rentang Kode | Karakteristik Utama pada Dataset |
|---:|:---|:---:|:---|
| 1 | **IndiHome** | `A01`–`A05` | Unggul pada cakupan area nasional (`C2`: 93–97) dan layanan TV kabel (`C4`: 85–95), harga menengah (`Rp 280rb–595rb`). |
| 2 | **Biznet** | `A06`–`A10` | Unggul pada kecepatan tinggi hingga 300 Mbps (`C3`: 65–300) dengan cakupan kota besar baik (`C2`: 83–87). |
| 3 | **MyRepublic** | `A11`–`A15` | Kecepatan tinggi (`C3`: 30–250 Mbps) dengan biaya registrasi kompetitif (`C5`: `Rp 100rb–150rb`). |
| 4 | **First Media** | `A16`–`A20` | Sangat unggul pada kelengkapan layanan TV kabel (`C4`: 88–96), kecepatan 50–250 Mbps. |
| 5 | **Oxygen.id** | `A21`–`A25` | Paket fiber berimbang (`Rp 249rb–589rb`, `C3`: 30–200 Mbps, `C5`: `Rp 125rb–200rb`). |
| 6 | **CBN Fiber** | `A26`–`A30` | Kecepatan hingga 300 Mbps dengan layanan TV/hiburan kuat (`C4`: 75–87) dan biaya registrasi menengah. |
| 7 | **ICONNET** | `A31`–`A35` | Paling ekonomis (`C1` mulai `Rp 219.000`) dengan cakupan area luas berbasis jaringan PLN (`C2`: 84–90). |
| 8 | **MNC Play** | `A36`–`A40` | Sangat kuat pada layanan TV kabel Vision+/MNC (`C4`: 86–94), harga menengah (`Rp 289rb–639rb`). |
| 9 | **XL Satu** | `A41`–`A45` | Biaya registrasi rendah (`C5`: `Rp 75rb–150rb`), cakupan baik (`C2`: 78–83), harga bersaing. |
| 10 | **Indosat HiFi** | `A46`–`A50` | Kecepatan tinggi hingga 300 Mbps (`Rp 579.000`) dan biaya registrasi paling rendah (`C5` mulai `Rp 50.000`). |

*(Tabel lengkap seluruh 50 data alternatif Matriks Keputusan $X$ tersedia pada `data/audit_hasil_manual.md` Bagian 3.4).*

---

## BAB 2 — PERHITUNGAN MANUAL METODE AHP DAN SAW

Seluruh langkah di bawah ini mengikuti rumus resmi dari materi perkuliahan (*03-06-MCDM.pdf*) dan telah diverifikasi identik **100%** (selisih maks `< 10^{-14}`, toleransi $\le 0,0001$) antara perhitungan manual, modul `backend/madm_engine.py`, dan output REST API sistem web.

### 2.1 Perhitungan Manual Pembobotan Kriteria dengan AHP

#### Langkah 1: Matriks Perbandingan Berpasangan ($A$) — Tabel 2 Siregar & Wulandari (2021)

Menggunakan Skala Saaty 1–9 dan sifat resiprokal $a_{ji} = 1 / a_{ij}$ dari Tabel 2 Siregar & Wulandari (2021):

| Kriteria | C1 | C2 | C3 | C4 | C5 |
|:---:|---:|---:|---:|---:|---:|
| **C1 (Harga Bulanan)** | 1.00000 | 1.66834 | 1.82552 | 4.72266 | 2.76663 |
| **C2 (Area Didukung)** | 0.59940 | 1.00000 | 2.73227 | 4.17233 | 3.10575 |
| **C3 (Kecepatan)** | 0.54779 | 0.36600 | 1.00000 | 5.13105 | 3.32902 |
| **C4 (TV Kabel)** | 0.21175 | 0.23967 | 0.19489 | 1.00000 | 1.38985 |
| **C5 (Biaya Registrasi)** | 0.36145 | 0.32198 | 0.30039 | 0.71950 | 1.00000 |
| **Jumlah Kolom ($\sum_i a_{ij}$)** | **2.72038** | **3.59599** | **6.05307** | **15.74554** | **11.59125** |

#### Langkah 2: Normalisasi Kolom & Bobot Prioritas ($w_i$)

Setiap elemen dibagi dengan jumlah kolomnya ($a^{\text{norm}}_{ij} = a_{ij} / \sum_i a_{ij}$), kemudian dihitung rata-rata tiap baris untuk memperoleh vektor bobot prioritas $w_i = \frac{1}{5} \sum_{j=1}^5 a^{\text{norm}}_{ij}$:

| Kriteria | C1 | C2 | C3 | C4 | C5 | **Bobot Prioritas ($w_i$)** | **Persentase** |
|:---:|---:|---:|---:|---:|---:|---:|---:|
| **C1** | 0.36760 | 0.46394 | 0.30159 | 0.29994 | 0.23868 | **`0.33435`** (`0.3343`) | **33.43%** |
| **C2** | 0.22034 | 0.27809 | 0.45139 | 0.26498 | 0.26794 | **`0.29655`** (`0.2965`) | **29.65%** |
| **C3** | 0.20136 | 0.10178 | 0.16521 | 0.32587 | 0.28720 | **`0.21628`** (`0.2163`) | **21.63%** |
| **C4** | 0.07784 | 0.06665 | 0.03220 | 0.06351 | 0.11991 | **`0.07202`** (`0.0720`) | **7.20%** |
| **C5** | 0.13287 | 0.08954 | 0.04963 | 0.04570 | 0.08627 | **`0.08080`** (`0.0808`) | **8.08%** |
| **Total** | **1.00000** | **1.00000** | **1.00000** | **1.00000** | **1.00000** | **`1.00000`** (`1.0000`) | **100.00%** |

> *Catatan Presisi Pembulatan:* Nilai bobot eksak dalam presisi `float64` adalah `w1 = 0.33434882` dan `w2 = 0.29654660`, sehingga pembulatan langsung ke 4 desimal menghasilkan `0.3343` (`33.43%`) dan `0.2965` (`29.65%`). Seluruh perhitungan lanjutan di engine memakai nilai penuh `float64` sebelum pembulatan akhir agar bebas akumulasi galat pembulatan per suku.

Hasil bobot prioritas `w = [0.33435, 0.29655, 0.21628, 0.07202, 0.08080]` cocok persis dengan penelitian Siregar & Wulandari (2021) (selisih maksimum `4.65e-06`).

#### Langkah 3: Uji Konsistensi ($\text{WS}$, $\text{CV}$, $\lambda_{\text{maks}}$, $\text{CI}$, $\text{CR}$)

1. Hitung *Weighted Sum Vector*: $\text{WS} = A \times W$.
2. Hitung *Consistency Vector*: $\text{CV}_i = \text{WS}_i / w_i$.

| Kriteria | Bobot ($w_i$) | Weighted Sum ($\text{WS}_i$) | Consistency Vector ($\text{CV}_i = \text{WS}_i / w_i$) |
|:---|---:|---:|---:|
| **C1 — Harga Bulanan** | 0.33435 | 1.78759 | 5.34648 |
| **C2 — Area yang Didukung** | 0.29655 | 1.63934 | 5.52810 |
| **C3 — Kecepatan Internet** | 0.21628 | 1.14649 | 5.30086 |
| **C4 — Ketersediaan TV Kabel** | 0.07202 | 0.36834 | 5.11447 |
| **C5 — Biaya Registrasi** | 0.08080 | 0.41392 | 5.12279 |

3. Hitung nilai eigen maksimum ($\lambda_{\text{maks}}$):
   $$\lambda_{\text{maks}} = \frac{5.34648 + 5.52810 + 5.30086 + 5.11447 + 5.12279}{5} = \mathbf{5.2825}$$
4. Hitung *Consistency Index* ($\text{CI}$) untuk $n = 5$:
   $$\text{CI} = \frac{\lambda_{\text{maks}} - n}{n - 1} = \frac{5.2825 - 5}{5 - 1} = \mathbf{0.0706}$$
5. Gunakan *Random Index* ($\text{RI}$) Saaty untuk $n = 5$, yaitu $\text{RI} = 1.12$, lalu hitung *Consistency Ratio* ($\text{CR}$):
   $$\text{CR} = \frac{\text{CI}}{\text{RI}} = \frac{0.0706}{1.12} = \mathbf{0.0631}$$
6. **Kesimpulan Uji Konsistensi:** Karena $\text{CR} = 0.0631 \le 0.10$, maka matriks perbandingan berpasangan dinyatakan **KONSISTEN** dan vektor bobot $W$ sah digunakan pada tahap perankingan SAW.
   > *Catatan Metodologis ($\text{CR} = 0.0631$ vs $\text{CR} = 0.0794$ pada jurnal asli):* Pada Siregar & Wulandari (2021, hal. 181), $\lambda_{\text{maks}}$ diaproksimasi dengan perkalian titik jumlah kolom dan bobot ($\sum (\text{Jumlah Kolom}_j \times w_j) = 5.35569 \rightarrow \text{CR} = 0.0794$). Sistem ini menerapkan prosedur resmi materi perkuliahan (`03-06-MCDM.pdf`), yakni *Weighted Sum Vector* ($\text{WS} = A \times W$) dan rata-rata *Consistency Vector* ($\lambda_{\text{maks}} = 5.2825 \rightarrow \text{CR} = 0.0631$). Kedua pendekatan menghasilkan vektor bobot prioritas $W$ yang **100% identik** dan keduanya lolos uji konsistensi ($\text{CR} \le 0.10$).

---

### 2.2 Perhitungan Manual Perankingan Alternatif dengan SAW

#### Langkah 1: Penentuan Nilai Minimum (Cost) dan Maksimum (Benefit) dari 50 Alternatif

| Kode | Kriteria | Kategori | Min Global | Max Global | Acuan Normalisasi SAW |
|:---:|:---|:---:|---:|---:|:---|
| **C1** | Harga Bulanan | Cost | **Rp 219.000** (`A31`) | Rp 749.000 (`A30`) | $r_{i1} = 219.000 / x_{i1}$ |
| **C2** | Area yang Didukung | Benefit | 70 (`A25`) | **97** (`A04`) | $r_{i2} = x_{i2} / 97$ |
| **C3** | Kecepatan Internet | Benefit | 20 Mbps (`A31`) | **300 Mbps** (`A09, A30, A50`) | $r_{i3} = x_{i3} / 300$ |
| **C4** | Ketersediaan TV Kabel | Benefit | 48 (`A31`) | **96** (`A20`) | $r_{i4} = x_{i4} / 96$ |
| **C5** | Biaya Registrasi | Cost | **Rp 50.000** (`A50`) | Rp 500.000 (`A05`) | $r_{i5} = 50.000 / x_{i5}$ |

#### Langkah 2: Contoh Perhitungan Normalisasi ($R$) & Nilai Preferensi ($V_i$) Sampel Alternatif

Rumus nilai preferensi SAW: $V_i = \sum_{j=1}^{5} (w_j \cdot r_{ij})$. Berikut contoh perhitungan manual baris demi baris pada 5 peringkat teratas dan 1 peringkat terbawah:

1. **Alternatif `A50` — Indosat HiFi 300 Mbps** ($X = [579.000,\; 73,\; 300,\; 68,\; 50.000]$):
   - $r_{C1} = \frac{219.000}{579.000} = 0.3782$, $r_{C2} = \frac{73}{97} = 0.7526$, $r_{C3} = \frac{300}{300} = 1.0000$, $r_{C4} = \frac{68}{96} = 0.7083$, $r_{C5} = \frac{50.000}{50.000} = 1.0000$
   - $V_{A50} = (0.33435 \times 0.3782) + (0.29655 \times 0.7526) + (0.21628 \times 1.0000) + (0.07202 \times 0.7083) + (0.08080 \times 1.0000)$
   - $V_{A50} = 0.1265 + 0.2232 + 0.2163 + 0.0510 + 0.0808 =$ **`0.6977`** (**Peringkat #1**)

2. **Alternatif `A31` — ICONNET 20 Mbps** ($X = [219.000,\; 90,\; 20,\; 48,\; 250.000]$):
   - $r_{C1} = \frac{219.000}{219.000} = 1.0000$, $r_{C2} = \frac{90}{97} = 0.9278$, $r_{C3} = \frac{20}{300} = 0.0667$, $r_{C4} = \frac{48}{96} = 0.5000$, $r_{C5} = \frac{50.000}{250.000} = 0.2000$
   - $V_{A31} = 0.3343 + 0.2751 + 0.0144 + 0.0360 + 0.0162 =$ **`0.6761`** (**Peringkat #2**)

3. **Alternatif `A06` — Biznet Home Internet 0D 65 Mbps** ($X = [250.000,\; 86,\; 65,\; 68,\; 250.000]$):
   - $r_{C1} = \frac{219.000}{250.000} = 0.8760$, $r_{C2} = \frac{86}{97} = 0.8866$, $r_{C3} = \frac{65}{300} = 0.2167$, $r_{C4} = \frac{68}{96} = 0.7083$, $r_{C5} = \frac{50.000}{250.000} = 0.2000$
   - $V_{A06} = 0.2929 + 0.2629 + 0.0469 + 0.0510 + 0.0162 =$ **`0.6698`** (**Peringkat #3**)

4. **Alternatif `A15` — MyRepublic MyGamer 250 Mbps** ($X = [535.000,\; 76,\; 250,\; 86,\; 100.000]$):
   - $r = [0.4093,\; 0.7835,\; 0.8333,\; 0.8958,\; 0.5000]$
   - $V_{A15} = 0.1369 + 0.2323 + 0.1802 + 0.0645 + 0.0404 =$ **`0.6544`** (**Peringkat #4**)

5. **Alternatif `A01` — IndiHome JITU 1P 30 Mbps** ($X = [280.000,\; 96,\; 30,\; 85,\; 350.000]$):
   - $r = [0.7821,\; 0.9897,\; 0.1000,\; 0.8854,\; 0.1429]$
   - $V_{A01} = 0.2615 + 0.2935 + 0.0216 + 0.0638 + 0.0115 =$ **`0.6519`** (**Peringkat #5**)

6. **Alternatif `A39` — MNC Play Turbo 100 Mbps** ($X = [469.000,\; 73,\; 100,\; 93,\; 175.000]$):
   - $r = [0.4670,\; 0.7526,\; 0.3333,\; 0.9688,\; 0.2857]$
   - $V_{A39} = 0.1561 + 0.2232 + 0.0721 + 0.0698 + 0.0231 =$ **`0.5442`** (**Peringkat #50**)

#### Langkah 3: Ringkasan Tabel Peringkat Top 10 SAW (Baseline AHP)

| Rank | Kode | Nama Paket Alternatif | Provider | $r_{i1}$ (C1) | $r_{i2}$ (C2) | $r_{i3}$ (C3) | $r_{i4}$ (C4) | $r_{i5}$ (C5) | Skor $V_i$ |
|:---:|:---:|:---|:---|---:|---:|---:|---:|---:|---:|
| **#1** | A50 | Indosat HiFi 300 Mbps | Indosat HiFi | 0.3782 | 0.7526 | 1.0000 | 0.7083 | 1.0000 | **`0.6977`** |
| **#2** | A31 | ICONNET 20 Mbps | ICONNET | 1.0000 | 0.9278 | 0.0667 | 0.5000 | 0.2000 | **`0.6761`** |
| **#3** | A06 | Biznet Home Internet 0D 65 Mbps | Biznet | 0.8760 | 0.8866 | 0.2167 | 0.7083 | 0.2000 | **`0.6698`** |
| **#4** | A15 | MyRepublic MyGamer 250 Mbps | MyRepublic | 0.4093 | 0.7835 | 0.8333 | 0.8958 | 0.5000 | **`0.6544`** |
| **#5** | A01 | IndiHome JITU 1P 30 Mbps | IndiHome | 0.7821 | 0.9897 | 0.1000 | 0.8854 | 0.1429 | **`0.6519`** |
| **#6** | A09 | Biznet Home Gamers 3D 300 Mbps | Biznet | 0.3129 | 0.8557 | 1.0000 | 0.8542 | 0.1429 | **`0.6477`** |
| **#7** | A11 | MyRepublic Jet 30 Mbps | MyRepublic | 0.8939 | 0.8144 | 0.1000 | 0.7708 | 0.3333 | **`0.6445`** |
| **#8** | A32 | ICONNET 35 Mbps | ICONNET | 0.8588 | 0.9175 | 0.1167 | 0.5208 | 0.2222 | **`0.6399`** |
| **#9** | A30 | CBN Fiber 300 Mbps | CBN Fiber | 0.2924 | 0.7835 | 1.0000 | 0.9062 | 0.3333 | **`0.6386`** |
| **#10** | A08 | Biznet Home Internet 2D 250 Mbps | Biznet | 0.3809 | 0.8660 | 0.8333 | 0.8333 | 0.1667 | **`0.6379`** |

*(Tabel lengkap seluruh 50 alternatif — Matriks Keputusan $X$, Matriks Ternormalisasi $R$, dan Skor $V_i$ — tercantum pada lampiran `data/audit_hasil_manual.md`).*

---

## BAB 3 — ARSITEKTUR SUBSISTEM SPK & CARA KERJA APLIKASI WEB

### 3.1 Pemetaan Arsitektur 3 Subsistem SPK & Pola Dual-Portal

Mengacu pada materi *01-Konsep Sistem Pendukung Keputusan*, struktur arsitektur aplikasi web dibangun secara modular mengikuti tiga subsistem inti SPK dan menerapkan **Dual-Portal Architecture (Role-Based Progressive Disclosure)**:

```text
+-----------------------------------------------------------------------+
|  3. SUBSISTEM ANTARMUKA PENGGUNA (UI) — Dual-Portal Editorial Riset   |
|     - Portal User Umum (/): frontend/portal.html, portal.css, js      |
|       (Preset gaya pakai, filter praktis, alasan & modal bandingkan)  |
|     - Panel Admin (/admin via /admin/login): index.html, app.css, js  |
|       (5 modul analitis + Chart.js lokal + Mode Presentasi)           |
+----------------------------------^------------------------------------+
                                   | REST API JSON + Sesi Cookie HMAC
                                   v
+-----------------------------------------------------------------------+
|  API ORCHESTRATION LAYER — backend/main.py (FastAPI + Uvicorn)        |
+-------------------+-----------------------------------+---------------+
                    |                                   |
                    v                                   v
+-------------------------------------+ +-------------------------------+
| 1. SUBSISTEM MANAJEMEN DATA         | | 2. SUBSISTEM MANAJEMEN MODEL  |
|    backend/database.py              | |    backend/madm_engine.py     |
|    - SQLite (data/spk_isp.db)       | |    - AHP + Uji Konsistensi CR |
|    - Auto-seed 50 data CSV          | |    - SAW (Cost/Benefit)       |
|    - CRUD, Reset, Import/Export CSV | |    - /api/recommend (XAI),    |
|    - Simpan konfigurasi matriks AHP | |      What-If, Sensitivity,    |
|    - Audit Excel: excel/*.xlsx      | |      Spearman's Rho, GoalSeek |
+-------------------------------------+ +-------------------------------+
```

### 3.2 Alur Kerja Portal Pengguna Umum & 5 Modul Panel Admin

Aplikasi dijalankan melalui perintah `uvicorn backend.main:app --reload --port 8000` dengan tiga pintu akses utama:

- **Portal Pengguna Umum (`http://localhost:8000/`):**
  - Antarmuka ramah konsumen tanpa jargon matematis. Pengguna memilih satu dari empat profil gaya pakai (*Seimbang*, *Hemat Biaya / Anak Kos*, *Kerja Remote & Gaming*, *Keluarga & TV Kabel*) atau mengatur lima slider kepentingan sendiri (`0` sampai `5`), dilengkapi filter budget bulanan, kecepatan minimal, dan provider.
  - Endpoint `POST /api/recommend` tetap mengeksekusi mesin SAW secara utuh (*Single Source of Truth*), lalu menyajikan rekomendasi #1 beserta alasan praktis berbahasa Indonesia, catatan pertimbangan (*trade-off*), tombol cepat **Bandingkan Top 3**, tray bandingkan mengambang di bawah layar, serta **Modal Perbandingan Langsung** dengan sorotan hijau otomatis untuk nilai terbaik di setiap aspek.
- **Autentikasi Panel Admin (`http://localhost:8000/admin/login`):**
  - Melindungi rute `/admin` melalui cookie sesi bertanda tangan HMAC-SHA256 (akun demo presentasi EAS: `admin@spk.local` / `admin123`).
- **Panel Admin / Analis (`http://localhost:8000/admin`, 5 Modul Lengkap + tombol `Portal User` & `Keluar`):**
  1. **Tab 1 — Dashboard & Rekomendasi:** 4 kartu KPI (Total Paket, CR AHP, Peringkat #1, Selisih Skor Top 2), Podium Peringkat #1–#3, **Grafik Batang Horizontal Top 10 ISP**, **Radar Chart perbandingan profil kriteria ($r_{ij}$)**, tabel ranking 50 paket, serta **Mode Presentasi** (tombol `P`).
  2. **Tab 2 — Data Alternatif (Manajemen Data):** Manajemen penuh 50 data paket ISP di SQLite (**Tambah**, **Edit**, **Hapus**, **Import CSV**, **Export CSV**, **Reset 50 Data Default**) dengan peringatan otomatis bila jumlah data `< 45`.
  3. **Tab 3 — Kriteria & Bobot AHP (Manajemen Model):** 5 kriteria terkunci Siregar & Wulandari (2021), **Matriks Pairwise 5×5 interaktif** dengan resiprokal otomatis $1/a_{ij}$, uji $\lambda_{\text{maks}}, \text{CI}, \text{RI}, \text{CR}$, tombol **Demo Matriks Tidak Konsisten** (memblokir simpan dengan HTTP `400` bila $\text{CR} > 0,10$), dan **Reset Default Jurnal (2021)**.
  4. **Tab 4 — Audit Perhitungan Manual:** Transparansi langkah demi langkah Matriks Pairwise $A$, Normalisasi AHP, bobot $w$, $\text{WS}_i$ & $\text{CV}_i$, acuan $\min/\max$ SAW, substitusi rumus Top 3, serta tabel 50 alternatif dalam tiga mode (Matriks $X$, Matriks $R$, dan Terbobot $w_j \cdot r_{ij}$). Tersedia pula dua workbook Excel audit berumus hidup (`excel/01_Perhitungan_AHP_Saaty.xlsx` dan `excel/02_Perhitungan_SAW_dan_Uji.xlsx`, total `2.105` rumus, `0` error).
  5. **Tab 5 — Simulasi Decision Analysis:** **What-If Analysis**, **Sensitivity & Scenario Analysis** (4 preset + 5 slider + *Rank Reversal* + **Spearman's $\rho$**), dan **Goal Seeking Calculator** disertai verifikasi simulasi SAW aktual.

---

## BAB 4 — HASIL PENGUJIAN SKENARIO & ANALISIS KEPUTUSAN

Pengujian otomatis end-to-end dijalankan melalui `scripts/test_scenarios.py` terhadap server REST API FastAPI/Uvicorn. Seluruh 4 skenario menunjukkan **selisih `0.00e+00`** (100% identik) antara output API FastAPI dan engine matematis `backend/madm_engine.py`.

### 4.1 Skenario 1 — Baseline AHP (Siregar & Wulandari, 2021)

- **Parameter Bobot:** `C1 = 0.33435`, `C2 = 0.29655`, `C3 = 0.21628`, `C4 = 0.07202`, `C5 = 0.08080` ($\text{CR} = 0.0631 \le 0.10$, **KONSISTEN**).
- **Hasil Rekomendasi:**
  - **Peringkat #1:** `A50` — **Indosat HiFi 300 Mbps** ($V = \mathbf{0.6977}$), unggul berkat kombinasi kecepatan puncak `300 Mbps` ($r_{C3} = 1.0000$) dan biaya registrasi paling rendah `Rp 50.000` ($r_{C5} = 1.0000$) dengan harga bulanan jauh lebih kompetitif dibanding paket 300 Mbps lainnya (`Rp 579.000` vs `Rp 700.000–749.000`).
  - **Peringkat #2:** `A31` — **ICONNET 20 Mbps** ($V = \mathbf{0.6761}$), unggul karena harga bulanan termurah (`Rp 219.000`, $r_{C1} = 1.0000$) dan cakupan area sangat luas (`90`, $r_{C2} = 0.9278$).
  - **Selisih Skor Top #1 vs #2:** `0.0216` (cukup kompetitif sehingga layak diuji ketangguhannya melalui analisis sensitivitas).

### 4.2 Skenario 2 — Sensitivity & Scenario Analysis (Mode Hemat Biaya & Skenario Profil Lainnya)

Pada pengujian *Sensitivity & Scenario Analysis*, bobot kriteria digeser sesuai profil pengguna, lalu diukur tingkat konsistensi peringkatnya terhadap Baseline menggunakan rumus korelasi **Spearman's Rho** (materi *07-Evaluasi dan Analisis Keputusan*):
$$\rho = 1 - \frac{6 \sum_{i=1}^{50} d_i^2}{50(50^2 - 1)}$$

| Skenario | Bobot (C1, C2, C3, C4, C5) | Peringkat #1 Baru | Skor $V_1$ | Rank Reversal Top #1? | $\sum d_i^2$ | Spearman $\rho$ | Interpretasi Konsistensi |
|:---|:---|:---|---:|:---:|---:|---:|:---|
| **Baseline AHP (Jurnal)** | `0.33, 0.30, 0.22, 0.07, 0.08` | `A50` Indosat HiFi 300 Mbps | `0.6977` | Tidak | `0` | `1.0000` | Konsistensi sempurna |
| **Mode Hemat Biaya / Mahasiswa** | `0.52, 0.15, 0.12, 0.03, 0.18` | **`A31` ICONNET 20 Mbps** | **`0.7182`** | **Ya (Berubah)** | `9.652` | **`0.5365`** | Konsistensi sedang |
| **Mode Kecepatan Tinggi / WFH** | `0.18, 0.22, 0.48, 0.05, 0.07` | `A50` Indosat HiFi 300 Mbps | `0.8191` | Tidak (Stabil) | `14.826` | `0.2881` | Konsistensi lemah |
| **Mode Jangkauan Luas & TV Keluarga** | `0.20, 0.25, 0.20, 0.30, 0.05` | **`A30` CBN Fiber 300 Mbps** | **`0.7429`** | **Ya (Berubah)** | `15.136` | **`0.2732`** | Konsistensi lemah |

**Analisis Skenario 2:**
- Ketika bobot **Harga Bulanan (`C1`) dinaikkan menjadi 52%** dan **Biaya Registrasi (`C5`) dinaikkan menjadi 18%** (*Mode Hemat Biaya / Mahasiswa*), terjadi **Rank Reversal**: `A31` (**ICONNET 20 Mbps**, `Rp 219.000/bulan`) naik dari Peringkat #2 ke **Peringkat #1** ($V = 0.7182$), disusul paket ekonomis lainnya seperti `A46` Indosat HiFi 30 Mbps (#2, $V = 0.6981$) dan `A11` MyRepublic Jet 30 Mbps (#3, $V = 0.6821$). Nilai Spearman $\rho = 0.5365$ (*konsistensi sedang*) membuktikan bahwa preferensi biaya sangat memengaruhi urutan peringkat.
- Sebaliknya, pada *Mode Kecepatan Tinggi / WFH*, `A50` tetap kokoh di Peringkat #1 ($V = 0.8191$), sementara pada *Mode Jangkauan Luas & TV Keluarga*, terjadi *rank reversal* di mana `A30` (**CBN Fiber 300 Mbps**, TV Kabel `87`, Speed `300 Mbps`) naik dari #9 menjadi **Peringkat #1** ($V = 0.7429$).

### 4.3 Skenario 3 — What-If Analysis (Promo Diskon Harga & Bebas Biaya Instalasi pada Peringkat #2)

- **Skenario Kasus:** Bagaimana jika provider **ICONNET (`A31` — Peringkat #2)** mengadakan promo potongan harga bulanan sebesar ~10% (`Rp 219.000` $\rightarrow$ `Rp 197.000`) sekaligus promo **bebas biaya instalasi** sehingga biaya registrasi hanya menyisakan biaya administrasi minimal `Rp 50.000` (turun 80% dari `Rp 250.000`)?
  *(Catatan metodologis: nilai `Rp 50.000`—bukan `Rp 0`—digunakan sebagai representasi biaya administrasi minimal saat promo bebas instalasi karena rumus normalisasi Cost SAW $r_{ij} = \min(x)/x_{ij}$ mensyaratkan $x_{ij} > 0$).*
- **Hasil Simulasi Matematis:**
  - Normalisasi `C5` milik `A31` melonjak dari $50.000 / 250.000 = 0.2000$ menjadi $50.000 / 50.000 = 1.0000$ (+`0.0646` ke skor total).
  - Nilai minimum global `C1` ikut bergeser dari `Rp 219.000` menjadi `Rp 197.000`, sehingga normalisasi `C1` milik `A50` turun dari `0.3782` menjadi `0.3402` (skor `A50` turun dari `0.6977` menjadi `0.6850`).
  - **Skor `A31` melesat dari `0.6761` (Peringkat #2) menjadi `0.7407` (Peringkat #1, $\Delta V = +0.0646$)** dan langsung menggeser `A50` ke Peringkat #2.

| Peringkat Pasca-Simulasi | Kode | Nama Paket Alternatif | Skor Sebelum | Skor Sesudah | Keterangan |
|:---:|:---:|:---|---:|---:|:---|
| **#1** | **A31** | **ICONNET 20 Mbps (Promo)** | `0.6761` (#2) | **`0.7407`** | **Naik +1 posisi → Rebut Peringkat #1** |
| **#2** | A50 | Indosat HiFi 300 Mbps | `0.6977` (#1) | `0.6850` | Turun 1 posisi (terdampak min global C1 baru) |
| **#3** | A15 | MyRepublic MyGamer 250 Mbps | `0.6544` (#4) | `0.6406` | Naik +1 posisi |

### 4.4 Skenario 4 — Goal Seeking (Target Input Peringkat #2 Menyalip Peringkat #1)

Tanpa mengubah bobot AHP Baseline, kalkulator *Goal Seeking* menghitung nilai target tunggal yang harus dipenuhi `A31` (ICONNET 20 Mbps, $V = 0.6761$) agar dapat menyalip `A50` (Indosat HiFi 300 Mbps, $V = 0.6977$):

| Jalur Kriteria | Nilai Saat Ini (`A31`) | Titik Impas (*Break-Even*) | Target Rekomendasi | Perubahan (%) | Verifikasi SAW Aktual | Status |
|:---|---:|---:|---:|---:|:---|:---:|
| **4a. C1 — Harga Bulanan (`Cost`)** | Rp 219.000 | Rp 181.504 | **Rp 181.300** | `-17.21%` | `A31` **#1** (`0.6761`) > `A50` #2 (`0.6760`) | **LAYAK** |
| **4b. C3 — Kecepatan (`Benefit`)** | 20.0 Mbps | 50.03 Mbps | **50.2 Mbps** | `+151.00%` | `A31` **#1** (`0.6979`) > `A50` #2 (`0.6977`) | **LAYAK** |

**Interpretasi Manajerial Skenario 4:**
- Karena `A31` sudah merupakan pemegang harga termurah global (`Rp 219.000`), penurunan harga ke **`Rp 181.300`** bekerja melalui mekanisme *global minimum shift* (menurunkan nilai normalisasi biaya seluruh rival termasuk `A50`), sehingga `A31` berhasil menempati Peringkat #1.
- Secara alternatif, tanpa menurunkan harga, `A31` cukup meningkatkan kecepatan paketnya dari `20 Mbps` menjadi **`50.2 Mbps`** (kenaikan normalisasi $r_{C3}$ dari `0.0667` menjadi `0.1673`) untuk memperoleh tambahan skor $+0.0218$ dan melampaui `A50`.

### 4.5 Kesimpulan Pengujian

1. Integrasi metode **AHP (Siregar & Wulandari, 2021)** dan **SAW** menghasilkan rekomendasi yang objektif, transparan, dan teruji konsisten ($\text{CR} = 0.0631 \le 0.10$), dengan tingkat sinkronisasi **100% identik** (selisih `0.00e+00`) antara perhitungan manual, engine Python, dan aplikasi web FastAPI.
2. Pada kondisi umum (*Baseline*), **Indosat HiFi 300 Mbps (`A50`)** menempati Peringkat #1 ($V = 0.6977$), namun pengujian *Decision Analysis* membuktikan bahwa keputusan optimal bersifat kontekstual: pengguna hemat anggaran sebaiknya memilih **ICONNET 20 Mbps (`A31`)**, pengguna hiburan keluarga & TV kabel dapat memilih **CBN Fiber 300 Mbps (`A30`)**, dan kebijakan promo harga/kecepatan secara langsung mengubah peta persaingan peringkat.

---

## DAFTAR PUSTAKA (APA 7th Edition)

- Fishburn, P. C. (1967). Additive utilities with incomplete product sets: Application to priorities and assignments. *Operations Research*, 15(3), 537–542. https://doi.org/10.1287/opre.15.3.537
- Gorry, G. A., & Scott Morton, M. S. (1971). A framework for management information systems. *Sloan Management Review*, 13(1), 55–70.
- Kurnialensya, T. (2025). Penerapan metode SAW (Simple Additive Weight) dalam sistem pendukung keputusan pemilihan Internet Service Provider. *Teknik: Jurnal Ilmu Teknik dan Informatika*, 5(2), 195–207. https://doi.org/10.51903/teknik.v5i2.1053
- MacCrimmon, K. R. (1968). *Decisionmaking among multiple-attribute alternatives: A survey and consolidated approach* (Memorandum RM-4823-ARPA). RAND Corporation.
- McLeod, R., Jr. (1998). *Management information systems* (7th ed.). Prentice Hall.
- Rahmadan, R. A., Akmal, D. T., Hasibuan, B. W., & Siregar, K. A. S. (2026). Sistem pendukung keputusan pemilihan penyedia jasa (ISP) Wifi rumah menggunakan metode (SAW). *Jurnal Komprehensif*, 4(2), 13–21. https://ejournal.edutechjaya.com/index.php/komprehensif
- Saaty, T. L. (1980). *The Analytic Hierarchy Process: Planning, priority setting, resource allocation*. McGraw-Hill.
- Siregar, G. Y. K. S., & Wulandari, I. A. (2021). Penentuan provider internet tepat di lingkungan pemukiman padat penduduk menggunakan Analytical Hierarchy Process. *Jurnal Ilmu Komputer dan Informatika (JIKI)*, 2(2), 177–186. https://doi.org/10.24127/jiki.v2i2.1708
