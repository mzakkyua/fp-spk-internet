# Sistem Pendukung Keputusan (SPK) Pemilihan Provider Internet Rumah

Aplikasi web Sistem Pendukung Keputusan berbasis **Multi-Attribute Decision Making (MADM)** yang mengintegrasikan metode **Analytical Hierarchy Process (AHP)** untuk pembobotan kriteria dan **Simple Additive Weighting (SAW)** untuk perankingan alternatif paket layanan internet rumah (_Internet Service Provider_ / ISP).

Proyek ini dikembangkan sebagai _Final Project_ mata kuliah **Sistem Pendukung Keputusan**.

---

## Fitur Utama Sistem

1. **Manajemen Data Alternatif (Subsistem Manajemen Data)**
   - Memuat **45+ data paket ISP rumah** di Indonesia dengan variasi parameter realistis.
   - Mendukung operasi **Tambah, Ubah, Hapus (CRUD)** data alternatif serta **Import & Export CSV**.
2. **Pembobotan Kriteria AHP & Uji Konsistensi (Subsistem Manajemen Model)**
   - Matriks perbandingan berpasangan (_Pairwise Comparison_) menggunakan **Skala Saaty 1–9**.
   - Perhitungan otomatis bobot prioritas ($w$), _Weighted Sum Vector_, $\lambda_{\text{maks}}$, _Consistency Index_ ($\text{CI}$), dan _Consistency Ratio_ ($\text{CR} \le 0,10$).
3. **Perankingan Metode SAW & Audit Trail Transparan**
   - Menampilkan matriks keputusan ($X$), matriks ternormalisasi ($R$), nilai preferensi akhir ($V_i$), dan urutan peringkat lengkap.
   - Dilengkapi tampilan **Langkah Perhitungan Manual** yang sinkron dengan perhitungan spreadsheet/laporan.
4. **Modul Evaluasi & Analisis Keputusan (_Decision Analysis_)**
   - **What-If Analysis:** Simulasi dampak perubahan harga atau kecepatan paket ISP tertentu terhadap peringkat.
   - **Sensitivity & Scenario Analysis:** Simulasi perubahan bobot preferensi (Mode Normal, Mode Hemat Biaya, Mode WFH/Gaming).
   - **Goal Seeking:** Perhitungan target perubahan kriteria agar alternatif runner-up dapat mencapai peringkat pertama.

---

## Kriteria Penilaian

Kriteria dan matriks perbandingan berpasangan AHP mengacu langsung pada penelitian **Siregar & Wulandari (2021)** (_"Penentuan Provider Internet Tepat di Lingkungan Pemukiman Padat Penduduk Menggunakan Analytical Hierarchy Process"_, Jurnal Ilmu Komputer dan Informatika, Vol. 2 No. 2, hal. 177–186):

| Kode   | Kriteria              | Kategori | Satuan / Skala                  | Bobot AHP Default ($w$) |
| :----- | :-------------------- | :------: | :------------------------------ | :---------------------: |
| **C1** | Harga Bulanan         |   Cost   | Rupiah/bulan (Rp)               |        `0.33435`        |
| **C2** | Area yang Didukung    | Benefit  | Skor Cakupan Wilayah (1–100)    |        `0.29655`        |
| **C3** | Kecepatan Internet    | Benefit  | Mbps                            |        `0.21628`        |
| **C4** | Ketersediaan TV Kabel | Benefit  | Skor Layanan TV Kabel (1–100)   |        `0.07202`        |
| **C5** | Biaya Registrasi      |   Cost   | Rupiah (Rp)                     |        `0.08080`        |

> **Uji Konsistensi AHP Default (Tabel 2 Siregar & Wulandari, 2021):** $\lambda_{\text{maks}} = 5,2825$, $\text{CI} = 0,0706$, $\text{RI} = 1,12$, $\text{CR} = 0,0631 \le 0,10$ (**KONSISTEN**).

---

## Struktur Direktori

```text
fp-spk-internet/
├── GEMINI.md                  # Instruksi, batasan akademik & protokol QA proyek
├── PROJECT_CONTEXT.md         # Ringkasan konteks & status terakhir untuk handoff sesi
├── README.md                  # Dokumentasi proyek & panduan menjalankan sistem
├── references/                # Dokumen tugas & materi kuliah acuan
├── data/
│   ├── isp_alternatives.csv   # Dataset 50 alternatif paket ISP
│   ├── spk_isp.db             # Database SQLite (auto-seed dari CSV)
│   ├── audit_hasil_manual.md  # Tabel perhitungan manual untuk verifikasi
│   ├── bahan_laporan_eas.md   # Rangkuman materi laporan Bab 1-4 & Daftar Pustaka
│   └── qa_report.md           # Laporan hasil audit Quality Assurance (19/19 PASS)
├── backend/
│   ├── main.py                # Server FastAPI & REST API endpoints
│   ├── database.py            # Manajemen SQLite & seeding data CSV
│   └── madm_engine.py         # Implementasi algoritma AHP, SAW, & Decision Analysis
├── frontend/
│   └── index.html             # Antarmuka web interaktif 5 tab & visualisasi grafik
└── scripts/
    ├── verify_calculations.py # Pengujian akurasi & generator tabel audit manual
    ├── test_scenarios.py      # Pengujian 4 skenario end-to-end live Uvicorn
    └── run_qa_audit.py        # Audit QA otomatis penuh (FastAPI TestClient)
```

---

## Cara Menjalankan Aplikasi

1. **Masuk ke direktori proyek dan instal dependensi:**

   ```bash
   cd /home/cycoel/Projects/fp-spk-internet
   python3 -m venv venv
   source venv/bin/activate
   pip install fastapi uvicorn pandas numpy httpx pytest
   ```

2. **Jalankan verifikasi perhitungan & pembuatan data awal:**

   ```bash
   python3 scripts/verify_calculations.py
   ```

3. **Jalankan server aplikasi web:**

   ```bash
   uvicorn backend.main:app --reload --port 8000
   ```

4. **Buka di browser:**
   Akses `http://localhost:8000` untuk menggunakan aplikasi.
