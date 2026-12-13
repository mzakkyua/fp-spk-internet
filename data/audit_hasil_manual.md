# Audit Perhitungan Manual & Verifikasi Sistem (AHP + SAW)

**Topik:** Topik 12 — Sistem Pemilihan Provider Internet Rumah  
**Referensi Ilmiah Kriteria & Matriks AHP:** Siregar & Wulandari (2021), "Penentuan Provider Internet Tepat di Lingkungan Pemukiman Padat Penduduk Menggunakan Analytical Hierarchy Process", Jurnal Ilmu Komputer dan Informatika, Vol. 2 No. 2, hal. 177-186.  
**Jumlah Alternatif:** 50 Paket Provider Internet Rumah (10 Provider)  
**Metode:** Analytical Hierarchy Process (AHP) + Simple Additive Weighting (SAW)  
**Status Sinkronisasi Manual vs Engine:** **100% IDENTIK** (Selisih maks AHP = `1.78e-15`, Selisih maks SAW = `1.11e-16`, toleransi `<= 0,0001`)

---

## 1. Kriteria Penilaian (Mengacu pada Siregar & Wulandari, 2021)

| Kode | Nama Kriteria | Kategori | Satuan / Skala | Rumus Normalisasi SAW |
|:---:|:---|:---:|:---|:---|
| **C1** | Harga Bulanan | Cost | Rupiah/bulan (Rp) | $r_{ij} = \min_i(x_{ij}) / x_{ij}$ |
| **C2** | Area yang Didukung | Benefit | Skor Cakupan Wilayah (1-100) | $r_{ij} = x_{ij} / \max_i(x_{ij})$ |
| **C3** | Kecepatan Internet | Benefit | Mbps | $r_{ij} = x_{ij} / \max_i(x_{ij})$ |
| **C4** | Ketersediaan TV Kabel | Benefit | Skor Layanan TV Kabel (1-100) | $r_{ij} = x_{ij} / \max_i(x_{ij})$ |
| **C5** | Biaya Registrasi | Cost | Rupiah (Rp) | $r_{ij} = \min_i(x_{ij}) / x_{ij}$ |

## 2. Perhitungan Manual Pembobotan Kriteria (AHP — Tabel 2 Siregar & Wulandari, 2021)

### 2.1 Matriks Perbandingan Berpasangan (_Pairwise Comparison Matrix_ $A$)

| Kriteria | C1 | C2 | C3 | C4 | C5 |
|:---:|:---:|:---:|:---:|:---:|:---:|
| **C1** | 1.00000 | 1.66834 | 1.82552 | 4.72266 | 2.76663 |
| **C2** | 0.59940 | 1.00000 | 2.73227 | 4.17233 | 3.10575 |
| **C3** | 0.54779 | 0.36600 | 1.00000 | 5.13105 | 3.32902 |
| **C4** | 0.21175 | 0.23967 | 0.19489 | 1.00000 | 1.38985 |
| **C5** | 0.36145 | 0.32198 | 0.30039 | 0.71950 | 1.00000 |
| **Jumlah Kolom** | **2.72038** | **3.59599** | **6.05307** | **15.74554** | **11.59125** |

### 2.2 Matriks Normalisasi Kolom & Vektor Bobot Prioritas ($w$)

| Kriteria | C1 | C2 | C3 | C4 | C5 | **Bobot Prioritas ($w_i$)** | **Persentase** |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **C1** | 0.36760 | 0.46394 | 0.30159 | 0.29994 | 0.23868 | **0.33435** (`0.3343`) | 33.43% |
| **C2** | 0.22034 | 0.27809 | 0.45139 | 0.26498 | 0.26794 | **0.29655** (`0.2965`) | 29.65% |
| **C3** | 0.20136 | 0.10178 | 0.16521 | 0.32587 | 0.28720 | **0.21628** (`0.2163`) | 21.63% |
| **C4** | 0.07784 | 0.06665 | 0.03220 | 0.06351 | 0.11991 | **0.07202** (`0.0720`) | 7.20% |
| **C5** | 0.13287 | 0.08954 | 0.04963 | 0.04570 | 0.08627 | **0.08080** (`0.0808`) | 8.08% |
| **Total** | 1.00000 | 1.00000 | 1.00000 | 1.00000 | 1.00000 | **1.00000** (`1.0000`) | **100.00%** |

### 2.3 Uji Konsistensi AHP (_Weighted Sum_, _Consistency Vector_, $\lambda_{\text{maks}}, \text{CI}, \text{CR}$)

| Kriteria | Bobot ($w_i$) | Weighted Sum ($\text{WS}_i = (A \times W)_i$) | Consistency Vector ($\text{CV}_i = \text{WS}_i / w_i$) |
|:---:|:---:|:---:|:---:|
| **C1** (Harga Bulanan) | 0.33435 | 1.78759 | 5.34648 |
| **C2** (Area yang Didukung) | 0.29655 | 1.63934 | 5.52810 |
| **C3** (Kecepatan Internet) | 0.21628 | 1.14649 | 5.30086 |
| **C4** (Ketersediaan TV Kabel) | 0.07202 | 0.36834 | 5.11447 |
| **C5** (Biaya Registrasi) | 0.08080 | 0.41392 | 5.12279 |

**Ringkasan Parameter Uji Konsistensi:**

- Jumlah Kriteria ($n$): `5`
- Eigenvalue Maksimum ($\lambda_{\text{maks}} = \frac{1}{5} \sum \text{CV}_i$): **`5.2825`**
- Consistency Index ($\text{CI} = \frac{\lambda_{\text{maks}} - n}{n - 1}$): **`0.0706`**
- Random Index Saaty ($\text{RI}$ untuk $n = 5$): **`1.12`**
- Consistency Ratio ($\text{CR} = \frac{\text{CI}}{\text{RI}}$): **`0.0631`**
- Keputusan Uji Konsistensi ($\text{CR} \le 0,10$): **`KONSISTEN`**

## 3. Perhitungan Manual Perankingan Alternatif (SAW)

### 3.1 Nilai Ekstrem Normalisasi ($\min$ untuk Cost C1 & C5, $\max$ untuk Benefit C2, C3 & C4)

| Kode | Kriteria | Kategori | Nilai Minimum | Nilai Maksimum | Acuan Normalisasi |
|:---:|:---|:---:|:---:|:---:|:---|
| **C1** | Harga Bulanan | Cost | Rp 219.000 | Rp 749.000 | **min = Rp 219.000** |
| **C2** | Area yang Didukung | Benefit | 70 | 97 | **max = 97** |
| **C3** | Kecepatan Internet | Benefit | 20 | 300 | **max = 300** |
| **C4** | Ketersediaan TV Kabel | Benefit | 48 | 96 | **max = 96** |
| **C5** | Biaya Registrasi | Cost | Rp 50.000 | Rp 500.000 | **min = Rp 50.000** |

### 3.2 Contoh Langkah Perhitungan Manual Rinci (Top 3 Alternatif)

**Peringkat #1 — A50 (Indosat HiFi 300 Mbps)**

- Normalisasi: $r_{C1} = \frac{219000}{579000} = 0.3782$, $r_{C2} = \frac{73}{97} = 0.7526$, $r_{C3} = \frac{300}{300} = 1.0000$, $r_{C4} = \frac{68}{96} = 0.7083$, $r_{C5} = \frac{50000}{50000} = 1.0000$
- Preferensi: $V_{A50} = (0.33435 \times 0.3782) + (0.29655 \times 0.7526) + (0.21628 \times 1.0000) + (0.07202 \times 0.7083) + (0.08080 \times 1.0000) = 0.1265 + 0.2232 + 0.2163 + 0.0510 + 0.0808 =$ **0.6977**

**Peringkat #2 — A31 (ICONNET 20 Mbps)**

- Normalisasi: $r_{C1} = \frac{219000}{219000} = 1.0000$, $r_{C2} = \frac{90}{97} = 0.9278$, $r_{C3} = \frac{20}{300} = 0.0667$, $r_{C4} = \frac{48}{96} = 0.5000$, $r_{C5} = \frac{50000}{250000} = 0.2000$
- Preferensi: $V_{A31} = (0.33435 \times 1.0000) + (0.29655 \times 0.9278) + (0.21628 \times 0.0667) + (0.07202 \times 0.5000) + (0.08080 \times 0.2000) = 0.3343 + 0.2751 + 0.0144 + 0.0360 + 0.0162 =$ **0.6761**

**Peringkat #3 — A06 (Biznet Home Internet 0D 65 Mbps)**

- Normalisasi: $r_{C1} = \frac{219000}{250000} = 0.8760$, $r_{C2} = \frac{86}{97} = 0.8866$, $r_{C3} = \frac{65}{300} = 0.2167$, $r_{C4} = \frac{68}{96} = 0.7083$, $r_{C5} = \frac{50000}{250000} = 0.2000$
- Preferensi: $V_{A06} = (0.33435 \times 0.8760) + (0.29655 \times 0.8866) + (0.21628 \times 0.2167) + (0.07202 \times 0.7083) + (0.08080 \times 0.2000) = 0.2929 + 0.2629 + 0.0469 + 0.0510 + 0.0162 =$ **0.6698**

### 3.3 Ringkasan Top 10 Peringkat SAW (Baseline AHP)

| Rank | Kode | Nama Paket Alternatif | Provider | C1 Harga (Rp) | C2 Area | C3 Speed (Mbps) | C4 TV Kabel | C5 Registrasi (Rp) | Skor $V_i$ |
|:---:|:---:|:---|:---|---:|---:|---:|---:|---:|---:|
| **1** | A50 | Indosat HiFi 300 Mbps | Indosat HiFi | Rp 579.000 | 73 | 300 | 68 | Rp 50.000 | **0.6977** |
| **2** | A31 | ICONNET 20 Mbps | ICONNET | Rp 219.000 | 90 | 20 | 48 | Rp 250.000 | **0.6761** |
| **3** | A06 | Biznet Home Internet 0D 65 Mbps | Biznet | Rp 250.000 | 86 | 65 | 68 | Rp 250.000 | **0.6698** |
| **4** | A15 | MyRepublic MyGamer 250 Mbps | MyRepublic | Rp 535.000 | 76 | 250 | 86 | Rp 100.000 | **0.6544** |
| **5** | A01 | IndiHome JITU 1P 30 Mbps | IndiHome | Rp 280.000 | 96 | 30 | 85 | Rp 350.000 | **0.6519** |
| **6** | A09 | Biznet Home Gamers 3D 300 Mbps | Biznet | Rp 700.000 | 83 | 300 | 82 | Rp 350.000 | **0.6477** |
| **7** | A11 | MyRepublic Jet 30 Mbps | MyRepublic | Rp 245.000 | 79 | 30 | 74 | Rp 150.000 | **0.6445** |
| **8** | A32 | ICONNET 35 Mbps | ICONNET | Rp 255.000 | 89 | 35 | 50 | Rp 225.000 | **0.6399** |
| **9** | A30 | CBN Fiber 300 Mbps | CBN Fiber | Rp 749.000 | 76 | 300 | 87 | Rp 150.000 | **0.6386** |
| **10** | A08 | Biznet Home Internet 2D 250 Mbps | Biznet | Rp 575.000 | 84 | 250 | 80 | Rp 300.000 | **0.6379** |

### 3.4 Matriks Keputusan ($X$) — Seluruh 50 Alternatif

| Kode | Nama Alternatif | Provider | C1 Harga (Rp) | C2 Area | C3 Speed (Mbps) | C4 TV Kabel | C5 Registrasi (Rp) |
|:---:|:---|:---|---:|---:|---:|---:|---:|
| A01 | IndiHome JITU 1P 30 Mbps | IndiHome | 280,000 | 96 | 30 | 85 | 350,000 |
| A02 | IndiHome JITU 1P 50 Mbps | IndiHome | 330,000 | 96 | 50 | 87 | 300,000 |
| A03 | IndiHome JITU 1P 100 Mbps | IndiHome | 415,000 | 95 | 100 | 90 | 250,000 |
| A04 | IndiHome 2P Internet+TV 75 Mbps | IndiHome | 445,000 | 97 | 75 | 95 | 400,000 |
| A05 | IndiHome Gamer 150 Mbps | IndiHome | 595,000 | 93 | 150 | 92 | 500,000 |
| A06 | Biznet Home Internet 0D 65 Mbps | Biznet | 250,000 | 86 | 65 | 68 | 250,000 |
| A07 | Biznet Home Internet 1D 150 Mbps | Biznet | 375,000 | 85 | 150 | 74 | 250,000 |
| A08 | Biznet Home Internet 2D 250 Mbps | Biznet | 575,000 | 84 | 250 | 80 | 300,000 |
| A09 | Biznet Home Gamers 3D 300 Mbps | Biznet | 700,000 | 83 | 300 | 82 | 350,000 |
| A10 | Biznet Home Internet 1DS 100 Mbps | Biznet | 325,000 | 87 | 100 | 72 | 200,000 |
| A11 | MyRepublic Jet 30 Mbps | MyRepublic | 245,000 | 79 | 30 | 74 | 150,000 |
| A12 | MyRepublic Value 50 Mbps | MyRepublic | 295,000 | 80 | 50 | 78 | 150,000 |
| A13 | MyRepublic Fast 100 Mbps | MyRepublic | 355,000 | 81 | 100 | 82 | 125,000 |
| A14 | MyRepublic Nova 150 Mbps | MyRepublic | 405,000 | 78 | 150 | 84 | 100,000 |
| A15 | MyRepublic MyGamer 250 Mbps | MyRepublic | 535,000 | 76 | 250 | 86 | 100,000 |
| A16 | First Media Stream Value 50 Mbps | First Media | 315,000 | 77 | 50 | 88 | 250,000 |
| A17 | First Media Joy Value 75 Mbps | First Media | 385,000 | 78 | 75 | 91 | 225,000 |
| A18 | First Media Stream Pro 125 Mbps | First Media | 475,000 | 76 | 125 | 93 | 200,000 |
| A19 | First Media Joy Pro 175 Mbps | First Media | 565,000 | 75 | 175 | 95 | 200,000 |
| A20 | First Media Star Value 250 Mbps | First Media | 695,000 | 74 | 250 | 96 | 300,000 |
| A21 | Oxygen.id Stream 30 Mbps | Oxygen.id | 249,000 | 72 | 30 | 72 | 200,000 |
| A22 | Oxygen.id Stream+ 50 Mbps | Oxygen.id | 309,000 | 74 | 50 | 76 | 175,000 |
| A23 | Oxygen.id Stream+ 75 Mbps | Oxygen.id | 359,000 | 75 | 75 | 79 | 150,000 |
| A24 | Oxygen.id Squad 100 Mbps | Oxygen.id | 419,000 | 73 | 100 | 82 | 150,000 |
| A25 | Oxygen.id Squad Pro 200 Mbps | Oxygen.id | 589,000 | 70 | 200 | 84 | 125,000 |
| A26 | CBN Fiber 30 Mbps | CBN Fiber | 269,000 | 78 | 30 | 75 | 250,000 |
| A27 | CBN Fiber 50 Mbps | CBN Fiber | 329,000 | 80 | 50 | 79 | 225,000 |
| A28 | CBN Fiber 100 Mbps | CBN Fiber | 439,000 | 81 | 100 | 83 | 200,000 |
| A29 | CBN Fiber 150 Mbps | CBN Fiber | 529,000 | 79 | 150 | 85 | 175,000 |
| A30 | CBN Fiber 300 Mbps | CBN Fiber | 749,000 | 76 | 300 | 87 | 150,000 |
| A31 | ICONNET 20 Mbps | ICONNET | 219,000 | 90 | 20 | 48 | 250,000 |
| A32 | ICONNET 35 Mbps | ICONNET | 255,000 | 89 | 35 | 50 | 225,000 |
| A33 | ICONNET 50 Mbps | ICONNET | 305,000 | 88 | 50 | 54 | 200,000 |
| A34 | ICONNET 100 Mbps | ICONNET | 425,000 | 86 | 100 | 58 | 175,000 |
| A35 | ICONNET 150 Mbps | ICONNET | 495,000 | 84 | 150 | 60 | 150,000 |
| A36 | MNC Play Family 30 Mbps | MNC Play | 289,000 | 75 | 30 | 86 | 250,000 |
| A37 | MNC Play Super 50 Mbps | MNC Play | 349,000 | 76 | 50 | 89 | 225,000 |
| A38 | MNC Play Smart 70 Mbps | MNC Play | 399,000 | 74 | 70 | 91 | 200,000 |
| A39 | MNC Play Turbo 100 Mbps | MNC Play | 469,000 | 73 | 100 | 93 | 175,000 |
| A40 | MNC Play Ultimate 200 Mbps | MNC Play | 639,000 | 71 | 200 | 94 | 175,000 |
| A41 | XL Satu Fiber Value 30 Mbps | XL Satu | 265,000 | 81 | 30 | 69 | 150,000 |
| A42 | XL Satu Fiber Smart 50 Mbps | XL Satu | 319,000 | 82 | 50 | 73 | 125,000 |
| A43 | XL Satu Fiber Family 100 Mbps | XL Satu | 389,000 | 83 | 100 | 77 | 100,000 |
| A44 | XL Satu Fiber Super User 150 Mbps | XL Satu | 459,000 | 80 | 150 | 79 | 100,000 |
| A45 | XL Satu Fiber Ultimate 200 Mbps | XL Satu | 559,000 | 78 | 200 | 81 | 75,000 |
| A46 | Indosat HiFi 30 Mbps | Indosat HiFi | 245,000 | 74 | 30 | 54 | 100,000 |
| A47 | Indosat HiFi 50 Mbps | Indosat HiFi | 285,000 | 75 | 50 | 58 | 100,000 |
| A48 | Indosat HiFi 100 Mbps | Indosat HiFi | 345,000 | 77 | 100 | 62 | 75,000 |
| A49 | Indosat HiFi 200 Mbps | Indosat HiFi | 465,000 | 75 | 200 | 65 | 75,000 |
| A50 | Indosat HiFi 300 Mbps | Indosat HiFi | 579,000 | 73 | 300 | 68 | 50,000 |

### 3.5 Matriks Ternormalisasi ($R$), Nilai Preferensi ($V_i$) & Peringkat — Seluruh 50 Alternatif

| Rank | Kode | Nama Alternatif | $r_{i1}$ (C1) | $r_{i2}$ (C2) | $r_{i3}$ (C3) | $r_{i4}$ (C4) | $r_{i5}$ (C5) | Skor $V_i$ |
|:---:|:---:|:---|---:|---:|---:|---:|---:|---:|
| 1 | A50 | Indosat HiFi 300 Mbps | 0.3782 | 0.7526 | 1.0000 | 0.7083 | 1.0000 | **0.6977** |
| 2 | A31 | ICONNET 20 Mbps | 1.0000 | 0.9278 | 0.0667 | 0.5000 | 0.2000 | **0.6761** |
| 3 | A06 | Biznet Home Internet 0D 65 Mbps | 0.8760 | 0.8866 | 0.2167 | 0.7083 | 0.2000 | **0.6698** |
| 4 | A15 | MyRepublic MyGamer 250 Mbps | 0.4093 | 0.7835 | 0.8333 | 0.8958 | 0.5000 | **0.6544** |
| 5 | A01 | IndiHome JITU 1P 30 Mbps | 0.7821 | 0.9897 | 0.1000 | 0.8854 | 0.1429 | **0.6519** |
| 6 | A09 | Biznet Home Gamers 3D 300 Mbps | 0.3129 | 0.8557 | 1.0000 | 0.8542 | 0.1429 | **0.6477** |
| 7 | A11 | MyRepublic Jet 30 Mbps | 0.8939 | 0.8144 | 0.1000 | 0.7708 | 0.3333 | **0.6445** |
| 8 | A32 | ICONNET 35 Mbps | 0.8588 | 0.9175 | 0.1167 | 0.5208 | 0.2222 | **0.6399** |
| 9 | A30 | CBN Fiber 300 Mbps | 0.2924 | 0.7835 | 1.0000 | 0.9062 | 0.3333 | **0.6386** |
| 10 | A08 | Biznet Home Internet 2D 250 Mbps | 0.3809 | 0.8660 | 0.8333 | 0.8333 | 0.1667 | **0.6379** |
| 11 | A10 | Biznet Home Internet 1DS 100 Mbps | 0.6738 | 0.8969 | 0.3333 | 0.7500 | 0.2500 | **0.6376** |
| 12 | A07 | Biznet Home Internet 1D 150 Mbps | 0.5840 | 0.8763 | 0.5000 | 0.7708 | 0.2000 | **0.6349** |
| 13 | A49 | Indosat HiFi 200 Mbps | 0.4710 | 0.7732 | 0.6667 | 0.6771 | 0.6667 | **0.6336** |
| 14 | A14 | MyRepublic Nova 150 Mbps | 0.5407 | 0.8041 | 0.5000 | 0.8750 | 0.5000 | **0.6308** |
| 15 | A02 | IndiHome JITU 1P 50 Mbps | 0.6636 | 0.9897 | 0.1667 | 0.9062 | 0.1667 | **0.6302** |
| 16 | A45 | XL Satu Fiber Ultimate 200 Mbps | 0.3918 | 0.8041 | 0.6667 | 0.8438 | 0.6667 | **0.6283** |
| 17 | A46 | Indosat HiFi 30 Mbps | 0.8939 | 0.7629 | 0.1000 | 0.5625 | 0.5000 | **0.6276** |
| 18 | A41 | XL Satu Fiber Value 30 Mbps | 0.8264 | 0.8351 | 0.1000 | 0.7188 | 0.3333 | **0.6243** |
| 19 | A03 | IndiHome JITU 1P 100 Mbps | 0.5277 | 0.9794 | 0.3333 | 0.9375 | 0.2000 | **0.6226** |
| 20 | A48 | Indosat HiFi 100 Mbps | 0.6348 | 0.7938 | 0.3333 | 0.6458 | 0.6667 | **0.6201** |
| 21 | A13 | MyRepublic Fast 100 Mbps | 0.6169 | 0.8351 | 0.3333 | 0.8542 | 0.4000 | **0.6198** |
| 22 | A12 | MyRepublic Value 50 Mbps | 0.7424 | 0.8247 | 0.1667 | 0.8125 | 0.3333 | **0.6143** |
| 23 | A43 | XL Satu Fiber Family 100 Mbps | 0.5630 | 0.8557 | 0.3333 | 0.8021 | 0.5000 | **0.6122** |
| 24 | A44 | XL Satu Fiber Super User 150 Mbps | 0.4771 | 0.8247 | 0.5000 | 0.8229 | 0.5000 | **0.6119** |
| 25 | A21 | Oxygen.id Stream 30 Mbps | 0.8795 | 0.7423 | 0.1000 | 0.7500 | 0.2500 | **0.6100** |
| 26 | A47 | Indosat HiFi 50 Mbps | 0.7684 | 0.7732 | 0.1667 | 0.6042 | 0.5000 | **0.6062** |
| 27 | A33 | ICONNET 50 Mbps | 0.7180 | 0.9072 | 0.1667 | 0.5625 | 0.2500 | **0.6059** |
| 28 | A26 | CBN Fiber 30 Mbps | 0.8141 | 0.8041 | 0.1000 | 0.7812 | 0.2000 | **0.6047** |
| 29 | A42 | XL Satu Fiber Smart 50 Mbps | 0.6865 | 0.8454 | 0.1667 | 0.7604 | 0.4000 | **0.6034** |
| 30 | A20 | First Media Star Value 250 Mbps | 0.3151 | 0.7629 | 0.8333 | 1.0000 | 0.1667 | **0.5973** |
| 31 | A04 | IndiHome 2P Internet+TV 75 Mbps | 0.4921 | 1.0000 | 0.2500 | 0.9896 | 0.1250 | **0.5965** |
| 32 | A05 | IndiHome Gamer 150 Mbps | 0.3681 | 0.9588 | 0.5000 | 0.9583 | 0.1000 | **0.5926** |
| 33 | A16 | First Media Stream Value 50 Mbps | 0.6952 | 0.7938 | 0.1667 | 0.9167 | 0.2000 | **0.5861** |
| 34 | A36 | MNC Play Family 30 Mbps | 0.7578 | 0.7732 | 0.1000 | 0.8958 | 0.2000 | **0.5850** |
| 35 | A35 | ICONNET 150 Mbps | 0.4424 | 0.8660 | 0.5000 | 0.6250 | 0.3333 | **0.5848** |
| 36 | A27 | CBN Fiber 50 Mbps | 0.6657 | 0.8247 | 0.1667 | 0.8229 | 0.2222 | **0.5804** |
| 37 | A22 | Oxygen.id Stream+ 50 Mbps | 0.7087 | 0.7629 | 0.1667 | 0.7917 | 0.2857 | **0.5793** |
| 38 | A25 | Oxygen.id Squad Pro 200 Mbps | 0.3718 | 0.7216 | 0.6667 | 0.8750 | 0.4000 | **0.5778** |
| 39 | A19 | First Media Joy Pro 175 Mbps | 0.3876 | 0.7732 | 0.5833 | 0.9896 | 0.2500 | **0.5765** |
| 40 | A29 | CBN Fiber 150 Mbps | 0.4140 | 0.8144 | 0.5000 | 0.8854 | 0.2857 | **0.5749** |
| 41 | A34 | ICONNET 100 Mbps | 0.5153 | 0.8866 | 0.3333 | 0.6042 | 0.2857 | **0.5739** |
| 42 | A23 | Oxygen.id Stream+ 75 Mbps | 0.6100 | 0.7732 | 0.2500 | 0.8229 | 0.3333 | **0.5735** |
| 43 | A40 | MNC Play Ultimate 200 Mbps | 0.3427 | 0.7320 | 0.6667 | 0.9792 | 0.2857 | **0.5694** |
| 44 | A28 | CBN Fiber 100 Mbps | 0.4989 | 0.8351 | 0.3333 | 0.8646 | 0.2500 | **0.5690** |
| 45 | A17 | First Media Joy Value 75 Mbps | 0.5688 | 0.8041 | 0.2500 | 0.9479 | 0.2222 | **0.5689** |
| 46 | A18 | First Media Stream Pro 125 Mbps | 0.4611 | 0.7835 | 0.4167 | 0.9688 | 0.2500 | **0.5666** |
| 47 | A37 | MNC Play Super 50 Mbps | 0.6275 | 0.7835 | 0.1667 | 0.9271 | 0.2222 | **0.5629** |
| 48 | A24 | Oxygen.id Squad 100 Mbps | 0.5227 | 0.7526 | 0.3333 | 0.8542 | 0.3333 | **0.5585** |
| 49 | A38 | MNC Play Smart 70 Mbps | 0.5489 | 0.7629 | 0.2333 | 0.9479 | 0.2500 | **0.5487** |
| 50 | A39 | MNC Play Turbo 100 Mbps | 0.4670 | 0.7526 | 0.3333 | 0.9688 | 0.2857 | **0.5442** |

## 4. Hasil Pengujian Evaluasi & Analisis Keputusan (_Decision Analysis_)

### 4.1 Sensitivity & Scenario Analysis

| Skenario | Bobot (C1, C2, C3, C4, C5) | Rekomendasi Peringkat #1 | Skor $V_1$ | Rank Reversal? | Spearman $\rho$ | Interpretasi Konsistensi |
|:---|:---|:---|---:|:---:|---:|:---|
| Skenario Baseline AHP (Siregar & Wulandari, 2021) | `0.33, 0.30, 0.22, 0.07, 0.08` | A50 — Indosat HiFi 300 Mbps | 0.6977 | Tidak | 1.0000 | Ranking identik (konsistensi sempurna) |
| Skenario Hemat Biaya / Mahasiswa | `0.52, 0.15, 0.12, 0.03, 0.18` | A31 — ICONNET 20 Mbps | 0.7182 | Ya | 0.5365 | Konsistensi sedang |
| Mode Kecepatan Tinggi / WFH | `0.18, 0.22, 0.48, 0.05, 0.07` | A50 — Indosat HiFi 300 Mbps | 0.8191 | Tidak | 0.2881 | Konsistensi lemah |
| Mode Jangkauan Luas & TV Keluarga | `0.20, 0.25, 0.20, 0.30, 0.05` | A30 — CBN Fiber 300 Mbps | 0.7429 | Ya | 0.2732 | Konsistensi lemah |

### 4.2 What-If Analysis (Simulasi Promo Diskon Harga & Biaya Registrasi Runner-Up)

- **Target Alternatif:** A31 — ICONNET 20 Mbps
- **Perubahan C1 (Harga Bulanan):** `219,000.00` $\rightarrow$ `197,000.00` (-22,000.00)
- **Perubahan C5 (Biaya Registrasi):** `250,000.00` $\rightarrow$ `50,000.00` (-200,000.00)
- **Hasil:** Skor berubah dari `0.6761` (Rank #2) menjadi `0.7407` (Rank #1), selisih `+0.0646`.
- **Kesimpulan:** Setelah perubahan kriteria pada ICONNET 20 Mbps (A31), skor preferensi SAW berubah dari 0.6761 menjadi 0.7407 (selisih +0.0646) dan posisi peringkat naik 1 posisi (Peringkat #2 -> #1). Peringkat #1 saat ini adalah ICONNET 20 Mbps (A31) dengan skor 0.7407.

### 4.3 Goal Seeking (Pencarian Target Input Runner-Up Menyalip Peringkat #1)

1. **Target Kriteria C1 (Harga Bulanan — Cost):**
   - Status Kelayakan: `LAYAK (Feasible)`
   - Ringkasan: Agar ICONNET 20 Mbps (A31, Peringkat #2, skor 0.6761) melampaui Indosat HiFi 300 Mbps (A50, Peringkat #1, skor 0.6977), nilai Harga Bulanan (C1) harus diturunkan dari 219,000.00 menjadi 181,300.00 (titik impas: 181,503.82, perubahan -37,700.00 atau -17.21%). Verifikasi simulasi SAW: skor baru A31 = 0.6761 (Peringkat #1) vs A50 = 0.6760 (Peringkat #2).
2. **Target Kriteria C3 (Kecepatan Internet — Benefit):**
   - Status Kelayakan: `LAYAK (Feasible)`
   - Ringkasan: Agar ICONNET 20 Mbps (A31, Peringkat #2, skor 0.6761) melampaui Indosat HiFi 300 Mbps (A50, Peringkat #1, skor 0.6977), nilai Kecepatan Internet (C3) harus dinaikkan dari 20.00 menjadi 50.20 (titik impas: 50.03, perubahan +30.20 atau +151.00%). Verifikasi simulasi SAW: skor baru A31 = 0.6979 (Peringkat #1) vs A50 = 0.6977 (Peringkat #2).
