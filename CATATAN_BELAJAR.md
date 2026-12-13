# Catatan Belajar & Panduan Demo — Final Project SPK (Topik 12)

> **Catatan Hidup (*Living Document*):** File ini adalah rangkuman belajarmu untuk memahami proyek **SPK Pemilihan Provider Internet Rumah** dari nol sampai siap demo dan tanya-jawab dengan dosen.  
> **Aturan Update:** Setiap kali kamu menanyakan hal baru di chat, pertanyaan + penjelasan versi mudah dipahaminya akan **langsung ditambahkan ke Bagian 7 (Log Tanya-Jawab Belajarku)** di file ini.

---

## Bagian 1 — Gambaran Besar: Sebenarnya Final Project Ini Ngapain Sih?

Bayangkan kamu mau pasang WiFi di rumah. Di Indonesia ada banyak banget pilihan: IndiHome, Biznet, MyRepublic, First Media, ICONNET, Indosat HiFi, dll. Masing-masing punya banyak paket—di proyek ini kita kumpulkan **50 paket internet rumah**.

Masalahnya:
- Paket A **murah banget** (Rp 219rb), tapi kecepatannya cuma 20 Mbps dan TV kabelnya minim.
- Paket B **super kencang** (300 Mbps) dan biaya pasangnya murah, tapi harga bulanannya mahal (Rp 579rb).
- Paket C **jangkauannya luas banget** dan TV kabelnya lengkap, tapi biaya pasangnya mahal (Rp 350rb–400rb).

Kalau milih cuma pakai *feeling*, orang gampang bingung (*choice paralysis*) atau bias (cuma lihat murahnya doang). Dalam mata kuliah SPK, ini disebut **masalah semi-terstruktur**: angkanya jelas (harga, Mbps, biaya pasang), tapi *seberapa penting* tiap faktor tergantung preferensi manusia.

Nah, **aplikasi web yang kita buat ini adalah "asisten hitung objektif"** yang:
1. **Menentukan bobot kepentingan tiap kriteria** secara terukur pakai metode **AHP**.
2. **Menilai dan meranking seluruh 50 paket WiFi** secara adil pakai metode **SAW** (dari Peringkat #1 sampai #50).
3. **Menyediakan lab simulasi (*Decision Analysis*)** biar pengguna bisa ngetes: *"Gimana kalau aku mahasiswa yang butuh hemat?"*, *"Gimana kalau ada promo diskon?"*, atau *"Harus turun harga berapa biar paket #2 bisa nyalip #1?"*

### Kenapa Pakai 2 Metode Sekaligus (AHP + SAW)?
Anggap saja ini kayak lomba masak dengan 2 juri yang tugasnya beda:
- **AHP (*Analytical Hierarchy Process*) = Penentu Bobot Kriteria.**  
  Tugasnya menentukan persentase pentingnya tiap kriteria (misal: Harga 33,4%, Area 29,7%, Kecepatan 21,6%, dst.) **sambil ngecek apakah penilaian kita konsisten atau plin-plan**.
- **SAW (*Simple Additive Weighting*) = Mesin Penilai & Peranking 50 Paket.**  
  Tugasnya mengubah satuan yang beda-beda (Rupiah, Mbps, Skor 1–100) jadi skala seragam `0` sampai `1`, lalu mengalikan dengan bobot dari AHP dan menjumlahkannya jadi skor akhir ($V_i$). Yang skornya paling tinggi = **Peringkat #1**.

> **Penting diingat saat demo:** Kita **hanya** pakai **AHP + SAW + Decision Analysis** (sesuai materi dosen). Tidak pakai TOPSIS, WP, Machine Learning, atau ARIMA/SARIMA.

---

## Bagian 2 — 5 Kriteria & 50 Data Paket ISP

Kita tidak mengarang kriteria sendiri. Semua kriteria dan matriks perbandingan default diambil dari jurnal ilmiah: **Siregar & Wulandari (2021)** (*Jurnal Ilmu Komputer dan Informatika*, Vol. 2 No. 2).

### Apa Bedanya Kriteria `Cost` dan `Benefit`?
- **`Cost` (Biaya):** Makin **KECIL** angkanya, makin **BAGUS** (kita mau harga murah & biaya pasang murah).
- **`Benefit` (Keuntungan):** Makin **BESAR** angkanya, makin **BAGUS** (kita mau area luas, internet kencang, TV kabel lengkap).

### Tabel 5 Kriteria di Proyek Kita

| Kode | Nama Kriteria | Tipe | Satuan | Bobot AHP Default | Artinya secara gampang |
|:---:|:---|:---:|:---|---:|:---|
| **C1** | Harga Bulanan | `Cost` | Rupiah/bulan | **33,43%** (`0.33435`) | Paling penting! Pengeluaran rutin tiap bulan. |
| **C2** | Area yang Didukung | `Benefit` | Skor 1–100 | **29,65%** (`0.29655`) | Seberapa luas jaringan kabelnya di pemukiman. |
| **C3** | Kecepatan Internet | `Benefit` | Mbps | **21,63%** (`0.21628`) | Kencangnya internet buat WFH, gaming, streaming. |
| **C4** | Ketersediaan TV Kabel | `Benefit` | Skor 1–100 | **7,20%** (`0.07202`) | Kelengkapan paket hiburan TV kabel/IPTV. |
| **C5** | Biaya Registrasi | `Cost` | Rupiah | **8,08%** (`0.08080`) | Biaya pasang/aktivasi di awal pendaftaran. |

- **Total Bobot = 100% (`1.00000`).**
- **Data Alternatif:** Ada **50 paket** (`A01`–`A50`) dari **10 provider di Indonesia** (masing-masing 5 paket): IndiHome, Biznet, MyRepublic, First Media, Oxygen.id, CBN Fiber, ICONNET, MNC Play, XL Satu, dan Indosat HiFi. Syarat tugas minimal 45 data, kita kasih 50 biar aman.
- **Kenapa Biaya Registrasi (`C5`) tidak boleh `Rp 0`?** Karena rumus normalisasi `Cost` di SAW adalah $\frac{\text{Nilai Min}}{\text{Nilai Paket}}$. Kalau ada yang `0`, nanti terjadi pembagian dengan nol (*division by zero* / error) atau semua paket lain jadi bernilai `0`. Makanya nilai terendah kita pakai biaya admin minimal `Rp 50.000`.

---

## Bagian 3 — Cara Kerja Hitungannya (Versi Gampang + Contoh Nyata)

Kamu tidak perlu hafal rumus luar kepala sampai pusing, cukup paham **alur logikanya** biar bisa menjelaskan di depan dosen.

### A. Alur Kerja AHP (Mencari Bobot + Cek Konsistensi)
1. **Bandingkan Kriteria Berpasangan (Matriks 5×5):**  
   Pakai **Skala Saaty 1–9** (1 = sama penting, 3 = sedikit lebih penting, 5 = lebih penting, dst.).  
   Sifatnya **resiprokal (kebalikan)**: kalau C1 dinilai `2` kali lebih penting dari C2, otomatis C2 dibanding C1 bernilai `1/2 = 0.5`.
2. **Normalisasi & Rata-Rata Baris → Dapat Bobot ($w$):**  
   Tiap angka dibagi total kolomnya, lalu tiap baris dirata-rata. Hasilnya itulah bobot `w = [0.33435, 0.29655, 0.21628, 0.07202, 0.08080]`.
3. **Uji Konsistensi (CR — *Consistency Ratio*):**  
   Kenapa perlu dicek? Misal kamu bilang: *"Harga lebih penting dari Area, Area lebih penting dari TV Kabel, tapi TV Kabel jauh lebih penting dari Harga."* Itu kan **plin-plan (tidak konsisten)**!  
   AHP punya rumus untuk mengecek ke-konsistenan lewat nilai $\lambda_{\text{maks}} \rightarrow \text{CI} \rightarrow \text{CR} = \text{CI} / \text{RI}$ (untuk 5 kriteria, $\text{RI} = 1.12$).
   - **Syarat Wajib:** **`CR <= 0.10`** baru dianggap **KONSISTEN** dan sah dipakai.
   - **Hasil default proyek kita:** $\lambda_{\text{maks}} = 5.2825$, $\text{CI} = 0.0706$, **`CR = 0.0631 <= 0.10` (KONSISTEN)**.
   - **Proteksi di Aplikasi:** Kalau user ngacak-ngacak matriks sampai `CR > 0.10`, sistem otomatis munculkan status merah **TIDAK KONSISTEN** dan **menolak menyimpan bobot**.

### B. Alur Kerja SAW (Meranking 50 Paket)
1. **Cari Nilai Ekstrem (Min / Max) dari 50 Paket:**
   - `C1` Harga termurah (Min) = **Rp 219.000** (`A31` ICONNET 20 Mbps)
   - `C2` Area terluas (Max) = **97** (`A04` IndiHome)
   - `C3` Kecepatan tertinggi (Max) = **300 Mbps** (`A09, A30, A50`)
   - `C4` TV Kabel terlengkap (Max) = **96** (`A20` First Media)
   - `C5` Biaya registrasi termurah (Min) = **Rp 50.000** (`A50` Indosat HiFi 300 Mbps)
2. **Normalisasi ($r_{ij}$) supaya semua kriteria jadi skala `0` sampai `1`:**
   - Kalau `Benefit`: $\frac{\text{Nilai Paket}}{\text{Max}}$ (makin mendekati Max, makin dekat ke `1.0000`)
   - Kalau `Cost`: $\frac{\text{Min}}{\text{Nilai Paket}}$ (makin mendekati Min/termurah, makin dekat ke `1.0000`)
3. **Kalikan dengan Bobot AHP, lalu Jumlahkan ($V_i = \sum w_j \cdot r_{ij}$):**

**Contoh Nyata Kenapa `#1` Mengalahkan `#2`:**
- **#1 `A50` — Indosat HiFi 300 Mbps** (Harga Rp 579rb, Area 73, Speed 300 Mbps, TV 68, Reg Rp 50rb):
  - Normalisasi: C1=`0.3782`, C2=`0.7526`, **C3=`1.0000` (juara speed!)**, C4=`0.7083`, **C5=`1.0000` (juara registrasi termurah!)**.
  - Dikali bobot lalu dijumlah → **Skor $V = 0.6977$ (Peringkat #1)**.
- **#2 `A31` — ICONNET 20 Mbps** (Harga Rp 219rb, Area 90, Speed 20 Mbps, TV 48, Reg Rp 250rb):
  - Normalisasi: **C1=`1.0000` (juara termurah!)**, **C2=`0.9278` (area luas!)**, tapi C3=`0.0667` (20 Mbps kalah jauh dari 300 Mbps), C4=`0.5000`, C5=`0.2000`.
  - Dikali bobot lalu dijumlah → **Skor $V = 0.6761$ (Peringkat #2)**.
- **#3 `A06` — Biznet Home Internet 0D 65 Mbps** → **Skor $V = 0.6698$ (Peringkat #3)**.

> **Insight keren buat dibilang ke dosen:** *"Meskipun `A31` ICONNET paling murah (Rp 219rb), `A50` Indosat HiFi 300 Mbps menang tipis (`0.6977` vs `0.6761`) di skenario normal karena dapat nilai sempurna di Kecepatan (300 Mbps) dan Biaya Registrasi (Rp 50rb). Tapi begitu profil pengguna diubah jadi Mode Hemat Biaya/Mahasiswa, `A31` langsung menyalip jadi #1!"*

---

## Bagian 4 — Apa Saja yang Sudah Dibangun di Proyek Ini?

Arsitektur aplikasi kita dirancang **persis mengikuti teori 3 Subsistem SPK** dari materi kuliah (`01-Konsep Sistem Pendukung Keputusan.pdf`):

```text
[ 3. Antarmuka Pengguna (UI) ]   --> frontend/index.html (Tampilan Web 5 Tab + 4 Grafik)
             ↕  (kirim & terima data JSON via REST API)
[     Jembatan API Server     ]   --> backend/main.py (FastAPI)
       ↙               ↘
[ 1. Manajemen Data ]   [ 2. Manajemen Model ]
 backend/database.py     backend/madm_engine.py
 (SQLite + CSV 50 data)  (Rumus AHP, SAW, What-If, Sensitivity, Goal Seeking)
```

### Peta File di Folder Proyek (Biar Tidak Bingung Kalau Dosen Minta Buka Kode)

| File / Folder | Bahasa Simpelnya: Ini File Buat Apa? |
|:---|:---|
| `data/isp_alternatives.csv` | File tabel mentah berisi **50 paket ISP** (data awal). |
| `data/spk_isp.db` | **Database SQLite** yang menyimpan 50 paket ISP + matriks AHP aktif (otomatis terisi dari CSV). |
| `backend/database.py` | **Subsistem Manajemen Data:** Kode untuk baca/tambah/edit/hapus (CRUD) data di SQLite, Import/Export CSV, Reset data, dan simpan matriks AHP. |
| `backend/madm_engine.py` | **Subsistem Manajemen Model:** "Otak matematika" proyek—berisi rumus AHP, uji CR, SAW, *What-If*, *Sensitivity + Spearman's Rho*, dan *Goal Seeking*. |
| `backend/main.py` | **Server Web / REST API (FastAPI):** Jembatan yang menghubungkan halaman web (frontend) dengan database dan otak matematika. |
| `frontend/index.html` & `frontend/static/` | **Subsistem Antarmuka Pengguna (UI):** Dashboard Executive/SaaS (Sidebar collapsible, Mode Presentasi tombol `P`, CSS lokal, `app.js`, dan `chart.umd.min.js` lokal — **100% aman offline tanpa internet**). |
| `scripts/verify_calculations.py` | Skrip pengecek otomatis: membandingkan rumus manual vs kode engine (hasilnya cocok 100%, selisih `0.0000`) + bikin file `data/audit_hasil_manual.md`. |
| `scripts/test_scenarios.py` | Skrip yang mengetes 4 skenario uji ke server web sungguhan. |
| `scripts/run_qa_audit.py` | Skrip Quality Assurance otomatis (19 tes penuh: data, rumus, API, frontend, dokumen) → menghasilkan `data/qa_report.md` (**19/19 PASS**). |
| `data/audit_hasil_manual.md` | Tabel perhitungan manual lengkap AHP + 50 baris SAW (buat lampiran laporan / bukti ke dosen). |
| `data/bahan_laporan_eas.md` | Draf lengkap laporan akhir Bab 1–4 + Daftar Pustaka APA 7th Edition. |
| `data/qa_report.md` | Bukti hasil pengecekan kualitas sistem (`19/19 PASS`). |
| `CATATAN_BELAJAR.md` | **File yang sedang kamu baca ini** (catatan belajarmu + log Q&A). |

---

## Bagian 5 — Panduan Demo ke Dosen (Langkah demi Langkah)

### Langkah 0: Menyalakan Aplikasi Web
Buka terminal di folder proyek `/home/cycoel/Projects/fp-spk-internet`, lalu jalankan:
```bash
./venv/bin/uvicorn backend.main:app --reload --port 8000
```
Lalu buka browser ke: **`http://localhost:8000`**

*(Untuk mematikan server setelah selesai demo, tekan `Ctrl + C` di terminal.)*

### Urutan Demo 5 Tab di Depan Dosen (Sekitar 5–7 Menit)

1. **Tab 1 — Dashboard & Rekomendasi**
   - **Tunjukkan:** 4 kartu ringkasan (50 paket, CR `0.0631` Konsisten, Peringkat #1 `A50`, selisih Top 2 `0.0216`), Podium Juara #1–#3, Grafik Batang Top 10, dan Radar Chart perbandingan profil Top #1 vs #2.
   - **Yang diucapkan:** *"Di halaman utama ini langsung tampil rekomendasi terbaik berdasarkan bobot AHP jurnal Siregar & Wulandari (2021). Dari 50 paket ISP, Peringkat #1 adalah Indosat HiFi 300 Mbps (0.6977) dan Peringkat #2 ICONNET 20 Mbps (0.6761). Di bawah juga ada fitur cari dan filter per provider."*

2. **Tab 2 — Data Alternatif (Subsistem Manajemen Data)**
   - **Tunjukkan:** Tabel 50 paket ISP yang tersimpan di SQLite. Tunjukkan tombol **Tambah Paket**, **Edit**, **Hapus**, **Export CSV**, **Import CSV**, dan **Reset Default**.
   - **Yang diucapkan:** *"Ini Subsistem Manajemen Data, datanya persisten di SQLite sebanyak 50 alternatif dari 10 provider. Jika datanya dihapus sampai kurang dari 45, sistem otomatis memunculkan peringatan batas minimal 45 data."*

3. **Tab 3 — Kriteria & Bobot AHP (Subsistem Manajemen Model)**
   - **Tunjukkan:** 5 kriteria terkunci + matriks perbandingan 5×5 interaktif.
   - **Trik demo yang disukai dosen:**
     1. Tunjukkan dulu kondisi default: klik **Hitung & Uji Konsistensi** → muncul hijau **`CR = 0.0631 <= 0.10 (KONSISTEN)`**.
     2. Klik tombol **Demo Matriks Tidak Konsisten** (atau ubah angka secara ekstrem) → otomatis muncul kotak merah **`TIDAK KONSISTEN (CR > 0,10)`**, tabel bobot ikut terbarui, dan tombol simpan **terkunci/ditolak**!
     3. Klik **Reset Default Jurnal (2021)** supaya kembali normal.
   - **Yang diucapkan:** *"Kalau segitiga atas diubah, nilai kebalikannya di segitiga bawah otomatis terisi. Sistem juga langsung menguji konsistensi CR; kalau tidak konsisten di atas 0,10, bobot tidak boleh disimpan."*

4. **Tab 4 — Audit Perhitungan Manual**
   - **Tunjukkan:** Tabel Matriks Pairwise $A$, Matriks Normalisasi AHP, tabel $\text{WS}_i$ & $\text{CV}_i$, acuan Min/Max SAW, contoh substitusi rumus Top 3, dan switcher tabel 50 data (**Matriks X**, **Matriks R**, dan **Perkalian $w_j \cdot r_{ij}$**).
   - **Yang diucapkan:** *"Ini fitur transparansi agar sistem bukan 'kotak hitam'. Semua langkah hitung manual AHP dan SAW bisa dicek langsung di sini dan sudah kami verifikasi 100% cocok hingga 4 desimal dengan perhitungan manual di laporan."*

5. **Tab 5 — Simulasi Decision Analysis (Nilai Plus Besar!)**
   - **A. Sensitivity & Scenario Analysis:** Klik tombol preset **Mode Hemat Biaya / Mahasiswa** → tunjukkan bahwa terjadi ***Rank Reversal*** (`A31` ICONNET 20 Mbps naik jadi **#1** dengan skor `0.7182`, Spearman's $\rho = 0.5365$). Tunjukkan juga **Mode Jangkauan Luas & TV Keluarga** → `A30` CBN Fiber 300 Mbps naik dari #9 jadi **#1** (`0.7429`).
   - **B. What-If Analysis:** Pilih `A31` (ICONNET 20 Mbps), ubah Harga Bulanan jadi `197000` dan Biaya Registrasi jadi `50000` → klik simulasi → `A31` melonjak dari `#2 (0.6761)` menjadi **`#1 (0.7407)`**.
   - **C. Goal Seeking:** Pilih target `A31` untuk menyalip `A50` → sistem menghitung secara eksak: tanpa ubah bobot, `A31` harus menurunkan harga jadi **`Rp 181.300`** (turun 17,2%) **ATAU** menaikkan kecepatan jadi **`50.2 Mbps`** agar jadi Peringkat #1.

---

## Bagian 6 — Bocoran Pertanyaan Dosen & Cara Menjawabnya

1. **"Kenapa pakai metode AHP dan SAW? Kenapa tidak pakai satu metode saja?"**  
   *Jawaban singkat:* Karena kelebihannya saling melengkapi. **AHP** kuat untuk menentukan bobot kriteria secara objektif lewat perbandingan berpasangan sekaligus menguji konsistensi penilaian ($\text{CR} \le 0,10$). Sedangkan **SAW** kuat dan transparan untuk meranking banyak alternatif (50 paket) dengan cepat dan mudah diaudit manual. Kalau 50 alternatif diranking pakai AHP murni, matriksnya jadi $50 \times 50$ (1.225 perbandingan per kriteria) yang tidak praktis.

2. **"Dari mana dapat 5 kriteria dan angka matriks AHP-nya? Mengarang sendiri?"**  
   *Jawaban singkat:* Tidak, Pak/Bu. Lima kriteria (`C1`–`C5`) beserta matriks perbandingan berpasangan default-nya mengacu langsung pada Tabel 2 jurnal **Siregar & Wulandari (2021)** (*JIKI*, Vol. 2 No. 2, DOI: `10.24127/jiki.v2i2.1708`, berkas PDF asli tersimpan di `references/`). Penerapan metode SAW pada domain pemilihan ISP rumah juga didukung jurnal **Kurnialensya (2025)** (*Teknik*, Vol. 5 No. 2, DOI: `10.51903/teknik.v5i2.1053`) dan **Rahmadan et al. (2026)** (*Jurnal Komprehensif*, Vol. 4 No. 2, hal. 13–21).

3. **"Di jurnal Siregar & Wulandari (2021) nilai CR-nya 0,0794, kenapa di aplikasi kalian 0,0631?"**  
   *Jawaban singkat:* Bagus sekali jika ditanyakan! Vektor bobot $W = [0.33435, 0.29655, 0.21628, 0.07202, 0.08080]$ **100% identik** dengan Tabel 4 jurnal. Bedanya hanya di rumus aproksimasi $\lambda_{\text{maks}}$: di hal. 181 jurnal mereka memakai *dot product* jumlah kolom $\times$ bobot ($\lambda_{\text{maks}} = 5.35569 \rightarrow \text{CR} = 0.0794$), sedangkan aplikasi kami mengikuti prosedur resmi materi kuliah (`03-06-MCDM.pdf`), yakni *Weighted Sum* ($\text{WS} = A \times W$) dan rata-rata *Consistency Vector* ($\lambda_{\text{maks}} = 5.2825 \rightarrow \text{CR} = 0.0631$). Keduanya sama-sama konsisten ($\le 0,10$).

4. **"Apa maksudnya CR (Consistency Ratio) harus $\le 0,10$?"**  
   *Jawaban singkat:* CR mengukur tingkat konsistensi logika saat membandingkan kriteria. Misalnya kalau A > B dan B > C, seharusnya A > C. Menurut Saaty (1980), batas toleransi ketidakkonsistenan manusia adalah 10% (`0,10`). Di sistem kami CR default-nya `0,0631` (konsisten), dan kalau pengguna memasukkan matriks dengan `CR > 0,10`, sistem otomatis menolak menyimpannya.

5. **"Kenapa Biaya Registrasi (C5) di data tidak ada yang Rp 0 padahal kadang ada promo gratis pasang?"**  
   *Jawaban singkat:* Karena C5 adalah kriteria **Cost** di metode SAW yang memakai rumus $r_{ij} = \min(x) / x_{ij}$. Jika ada satu paket bernilai `0`, maka nilai $\min = 0$, sehingga terjadi pembagian `0/0` (error) untuk paket tersebut dan `0/x = 0` untuk seluruh 49 paket lainnya. Jadi promo bebas instalasi kami representasikan dengan biaya administrasi minimal realistis sebesar `Rp 50.000`.

6. **"Apa itu *Rank Reversal* dan *Spearman's Rho* ($\rho$) di Tab Simulasi?"**  
   *Jawaban singkat:* ***Rank Reversal*** adalah kejadian berubahnya urutan peringkat (misal juara #1 berganti dari `A50` ke `A31`) saat bobot preferensi diubah. Sedangkan ***Spearman's Rho* ($\rho$)** adalah angka korelasi antara `-1` sampai `+1` yang mengukur seberapa mirip urutan peringkat skenario baru dibanding Baseline. Semakin mendekati `1`, peringkatnya makin stabil; kalau nilainya sedang/rendah (misal `0.5365` di Mode Hemat Biaya), artinya bobot preferensi sangat berpengaruh terhadap keputusan.

7. **"Bagaimana kalian memastikan hitungan di aplikasi web sama dengan hitungan manual?"**  
   *Jawaban singkat:* Kami buat skrip verifikasi independen (`scripts/verify_calculations.py`) dan audit otomatis (`scripts/run_qa_audit.py`) yang membandingkan rumus manual, engine Python, REST API, dan tabel laporan. Selisihnya `0.0000` (identik hingga 4 angka di belakang koma), dan seluruh langkah hitungnya juga tampil transparan di Tab 4 (*Audit Perhitungan Manual*).

8. **"Bedanya *What-If Analysis*, *Sensitivity Analysis*, dan *Goal Seeking* apa?"**  
   *Jawaban singkat:*
   - **What-If:** Ubah **data paketnya** (misal harga/speed paket A31 didiskon) → lihat hasil peringkatnya berubah jadi apa.
   - **Sensitivity / Scenario:** Ubah **bobot kriterianya** (misal jadi Mode Hemat Biaya atau WFH) → lihat seberapa sensitif peringkat terhadap perubahan prioritas pengguna.
   - **Goal Seeking:** Kebalikannya! Kita tentukan **target hasilnya dulu** (A31 ingin jadi #1) → sistem yang menghitung mundur butuh input harga/speed berapa supaya target itu tercapai.

---

## Bagian 7 — Log Tanya-Jawab Belajarku (Di-update Terus)

### Q1 — "Sebenarnya final project ini ngapain saja dan apa saja yang sudah dikerjakan?"
**Tanggal:** 26 November 2026  
**Inti Jawaban:**  
Proyek ini adalah aplikasi web **SPK Pemilihan Provider Internet Rumah** untuk membantu memilih 1 paket terbaik dari **50 paket ISP di Indonesia** secara objektif memakai **AHP** (menentukan bobot 5 kriteria + uji konsistensi `CR <= 0.10`) dan **SAW** (normalisasi Cost/Benefit + perankingan skor $V_i$).  
Semua bagian sudah selesai dibangun dan lulus QA 100% (`19/19 PASS`): database SQLite + 50 data CSV (`backend/database.py`), engine matematika AHP+SAW+Decision Analysis (`backend/madm_engine.py`), server API (`backend/main.py`), web 5 tab + 4 grafik (`frontend/index.html`), skrip verifikasi otomatis (`scripts/`), dan bahan laporan akhir (`data/bahan_laporan_eas.md` & `data/audit_hasil_manual.md`). Rincian lengkapnya sudah dirangkum di Bagian 1–6 di atas.

### Q2 — "AHP itu sebenarnya bagaimana cara kerjanya, dan apa itu Skala Saaty & RI Saaty?"
**Tanggal:** 27 November 2026  
**Inti Jawaban:**
- **AHP (*Analytical Hierarchy Process*)** adalah metode penentuan prioritas/bobot ciptaan **Prof. Thomas L. Saaty** yang bekerja dengan memecah masalah menjadi **perbandingan berpasangan (*pairwise comparison*)** — membandingkan 2 kriteria saja setiap kali, bukan menebak persentase 5 kriteria sekaligus.
- **Skala Saaty (1–9):** Skala angka untuk menerjemahkan tingkat kepentingan antar 2 kriteria:
  - `1` = sama penting, `3` = sedikit lebih penting, `5` = lebih penting, `7` = sangat lebih penting, `9` = mutlak lebih penting, dan `2, 4, 6, 8` = nilai tengah.
  - Berlaku sifat **diagonal = 1** (kriteria vs dirinya sendiri) dan **resiprokal ($a_{ji} = 1 / a_{ij}$)** (jika C1 `4×` lebih penting dari C4, maka C4 vs C1 otomatis `1/4 = 0.25`).
  - *Catatan proyek kita:* Angka matriks default Siregar & Wulandari (2021) berbentuk desimal (misal `1.66834`, `4.72266`) karena berasal dari **rata-rata geometrik** jawaban banyak responden yang mengisi kuesioner Skala Saaty 1–9.
- **4 Langkah Hitung AHP di Proyek Kita:**
  1. **Matriks $A$ (5×5) & Jumlah Kolom:** Jumlahkan tiap kolom matriks perbandingan (misal total kolom C1 = `2.72038`).
  2. **Normalisasi Matriks:** Bagi tiap angka dengan jumlah kolomnya sehingga tiap kolom berjumlah `1.00000`.
  3. **Vektor Bobot ($w$):** Rata-ratakan tiap baris matriks normalisasi → didapat `C1 = 0.33435` (33,43%), `C2 = 0.29655` (29,65%), `C3 = 0.21628` (21,63%), `C4 = 0.07202` (7,20%), `C5 = 0.08080` (8,08%).
  4. **Uji Konsistensi (CR):**
     - Hitung *Weighted Sum* ($\text{WS} = A \times W$), lalu *Consistency Vector* ($\text{CV}_i = \text{WS}_i / w_i$). Jika konsisten sempurna, semua $\text{CV}_i = n = 5$.
     - Rata-ratakan $\text{CV}_i$ → $\lambda_{\text{maks}} = 5.2825$.
     - Hitung $\text{CI} = (\lambda_{\text{maks}} - n) / (n - 1) = (5.2825 - 5) / 4 = 0.0706$.
     - Bandingkan dengan **RI (*Random Index*) Saaty** — yaitu rata-rata CI dari matriks yang diisi acak/ngawur (untuk $n = 5$, $\text{RI} = 1.12$).
     - $\text{CR} = \text{CI} / \text{RI} = 0.0706 / 1.12 = \mathbf{0.0631}$ (**6,31%**). Karena $\text{CR} \le 0.10$, penilaian dinyatakan **KONSISTEN** dan sah dipakai.

### Q3 — "Kenapa di Skala Saaty 1–9 yang punya label utama cuma angka ganjil (1, 3, 5, 7, 9), bukan 1–5 urut? Dan bagaimana rincian lengkap perkalian matriks 5×5 sampai uji konsistensinya?"
**Tanggal:** 27 November 2026  
**Inti Jawaban:**
- **Kenapa 1, 3, 5, 7, 9 (ganjil) yang diberi label utama?**
  - Sebenarnya seluruh angka **1 sampai 9 tetap boleh dipakai secara urut** (`1, 2, 3, 4, 5, 6, 7, 8, 9`).
  - Angka **ganjil (`1, 3, 5, 7, 9`)** dijadikan **5 patokan bahasa yang jelas beda rasanya** (*sama penting* sampai *mutlak lebih penting*), sedangkan angka **genap (`2, 4, 6, 8`)** sengaja disediakan sebagai **nilai kompromi/tengah** saat manusia ragu di antara dua level (misal di antara "sedikit lebih penting" `3` dan "lebih penting" `5`, pilih `4`).
  - Batas maksimal `9` mengikuti batas psikologi otak manusia (**Hukum Miller $7 \pm 2$**): manusia efektif membedakan maksimal sekitar 9 tingkat perbedaan secara konsisten.
- **Rincian Penuh Uji Konsistensi 5 Baris ($A \times W \rightarrow \text{WS}_i \rightarrow \text{CV}_i$):**
  - **C1:** `WS1 = 0.33435 + 0.49474 + 0.39483 + 0.34013 + 0.22354 = 1.78759` → `CV1 = 1.78759 / 0.33435 = 5.34648`
  - **C2:** `WS2 = 0.20041 + 0.29655 + 0.59095 + 0.30049 + 0.25094 = 1.63934` → `CV2 = 1.63934 / 0.29655 = 5.52810`
  - **C3:** `WS3 = 0.18315 + 0.10853 + 0.21628 + 0.36954 + 0.26899 = 1.14649` → `CV3 = 1.14649 / 0.21628 = 5.30086`
  - **C4:** `WS4 = 0.07080 + 0.07107 + 0.04215 + 0.07202 + 0.11230 = 0.36834` → `CV4 = 0.36834 / 0.07202 = 5.11447`
  - **C5:** `WS5 = 0.12085 + 0.09548 + 0.06497 + 0.05182 + 0.08080 = 0.41392` → `CV5 = 0.41392 / 0.08080 = 5.12279`
  - Rata-rata 5 nilai CV → $\lambda_{\text{maks}} = (5.34648 + 5.52810 + 5.30086 + 5.11447 + 5.12279) / 5 = \mathbf{5.28254}$.
  - $\text{CI} = (5.28254 - 5) / 4 = \mathbf{0.07063}$, lalu $\text{CR} = 0.07063 / 1.12 = \mathbf{0.06307} \approx \mathbf{0.0631} \le 0.10$ (**KONSISTEN**).

### Q4 — "Bagaimana alur lengkap hitungan SAW (normalisasi Cost vs Benefit sampai nilai akhir $V_i$), dan kenapa A50 (Rp 579rb) bisa mengalahkan A31 (Rp 219rb)?"
**Tanggal:** 27 November 2026  
**Inti Jawaban:**
- **Kenapa SAW butuh normalisasi dulu?** Karena 5 kriteria kita punya satuan yang jauh berbeda (Rupiah ratusan ribu, Mbps puluhan–ratusan, dan skor 1–100). Kalau langsung dikalikan bobot tanpa dinormalisasi, angka Rupiah bakal mendominasi total skor. Normalisasi mengubah semua nilai ke skala seragam **`0` sampai `1`** (makin mendekati `1.0000` = makin ideal).
- **4 Langkah Hitung SAW di Proyek Kita:**
  1. **Siapkan Matriks Keputusan ($X$):** Tabel mentah berukuran $50 \times 5$ (50 paket ISP × 5 kriteria).
  2. **Cari Nilai Ekstrem (Acuan Min/Max dari seluruh 50 paket):**
     - `C1` Harga Bulanan (**Cost**) → **$\min = \text{Rp } 219.000$** (`A31`)
     - `C2` Area yang Didukung (**Benefit**) → **$\max = 97$** (`A04`)
     - `C3` Kecepatan Internet (**Benefit**) → **$\max = 300\text{ Mbps}$** (`A09, A30, A50`)
     - `C4` Ketersediaan TV Kabel (**Benefit**) → **$\max = 96$** (`A20`)
     - `C5` Biaya Registrasi (**Cost**) → **$\min = \text{Rp } 50.000$** (`A50`)
  3. **Hitung Matriks Ternormalisasi ($R$):**
     - **Benefit** (makin besar makin bagus): $r_{ij} = \frac{x_{ij}}{\max_i(x_{ij})}$
     - **Cost** (makin kecil makin bagus, rumus dibalik): $r_{ij} = \frac{\min_i(x_{ij})}{x_{ij}}$
     - *Catatan penting:* Nilai `Cost` wajib `> 0` (tidak boleh `0`) agar tidak terjadi pembagian `0/0` (*division by zero*) atau membuat skor 49 paket lain jadi `0`.
  4. **Hitung Nilai Preferensi ($V_i$) & Ranking:** Kalikan tiap $r_{ij}$ dengan bobot AHP ($W = [0.33435,\; 0.29655,\; 0.21628,\; 0.07202,\; 0.08080]$) lalu jumlahkan: $V_i = \sum_{j=1}^{5} (w_j \cdot r_{ij})$. Urutkan dari terbesar ke terkecil.
- **Bedah Duel Head-to-Head `#1 A50` vs `#2 A31` (Kenapa yang mahal bisa menang tipis?):**
  - **C1 (Harga, bobot 33,43%):** `A31` (`1.0000 × w1 = 0.3343`) unggul jauh atas `A50` (`0.3782 × w1 = 0.1265`) → `A31` unggul **`+0.2079`**.
  - **C2 (Area, bobot 29,65%):** `A31` (`0.9278 × w2 = 0.2751`) unggul atas `A50` (`0.7526 × w2 = 0.2232`) → `A31` unggul **`+0.0520`**.
  - **C3 (Speed, bobot 21,63%):** `A50` (`300/300 = 1.0000 × w3 = 0.2163`) membantai `A31` (`20/300 = 0.0667 × w3 = 0.0144`) → `A50` unggul **`+0.2019`**.
  - **C4 (TV Kabel, bobot 7,20%):** `A50` (`0.7083 × w4 = 0.0510`) unggul atas `A31` (`0.5000 × w4 = 0.0360`) → `A50` unggul **`+0.0150`**.
  - **C5 (Registrasi, bobot 8,08%):** `A50` (`50rb/50rb = 1.0000 × w5 = 0.0808`) unggul atas `A31` (`50rb/250rb = 0.2000 × w5 = 0.0162`) → `A50` unggul **`+0.0646`**.
  - **Kesimpulan Duel:** Keunggulan `A31` di Harga+Area (`+0.2599`) berhasil dibalikkan oleh keunggulan `A50` di Kecepatan+TV+Registrasi (`+0.2815`). Selisih akhirnya **`+0.0216`** → **`A50` (`0.6977`) #1**, **`A31` (`0.6761`) #2**, **`A06` (`0.6698`) #3**.
  - *(Tips jika dosen cek kalkulator 4 desimal: di sistem perkalian memakai presisi penuh `float64` lalu dibulatkan di akhir, sehingga menghindari akumulasi galat pembulatan ±0.0001 per suku.)*

---
*(Pertanyaan baru selanjutnya — Q5, Q6, dst. — akan langsung ditambahkan di bawah sini setiap kali kamu bertanya!)*
