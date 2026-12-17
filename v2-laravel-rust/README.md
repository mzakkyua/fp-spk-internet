# SPK Pemilihan Provider Internet Rumah (v2: Laravel + Rust + MySQL + Tailwind CSS)

Versi eksperimental terpisah (*isolated*) dari aplikasi **Sistem Pendukung Keputusan Pemilihan Provider Internet Rumah (Topik 12)** menggunakan arsitektur **Laravel 13 + Rust (`f64`) + MySQL 8 + Tailwind CSS v4** dengan pola **Dual-Portal Architecture** (*Consumer Portal* untuk pengguna umum + *Analyst/Admin Workbench* untuk pengelola dan audit matematis), serta paritas perhitungan 100% (hingga 4 desimal) terhadap versi baseline Python/FastAPI dan laporan EAS.

## Arsitektur Dual-Portal (Role-Based Progressive Disclosure)

1. **Portal Pengguna Umum (`GET /`, tanpa login):**
   - Antarmuka ramah konsumen tanpa jargon rumus (`CR`, $\lambda_{\text{maks}}$, matriks 5x5, atau nilai desimal $V_i$).
   - Pengguna memilih preset prioritas (*Seimbang*, *Hemat Biaya / Anak Kos*, *Kerja Remote & Gaming*, *Keluarga & TV Kabel*) atau mengatur 5 slider kepentingan (skala `0..5`) serta filter batas budget, kecepatan minimal, dan provider.
   - Endpoint `POST /api/recommend` tetap mengeksekusi perhitungan SAW melalui **Rust MADM Engine** (*Single Source of Truth*), lalu menerjemahkan kontribusi bobot menjadi alasan praktis berbahasa Indonesia, catatan kompromi yang jujur, dan tabel perbandingan berdampingan hingga 3 paket.
2. **Panel Admin / Analis SPK (`GET /admin`, dilindungi `GET /admin/login`):**
   - **Akun Demo EAS:** Email `admin@spk.local` | Sandi `admin123` (otomatis dibuat oleh `SpkSeeder`).
   - Memuat seluruh perangkat analitis: Dashboard & Ranking Top 10, CRUD 50 data ISP + Import/Export CSV, Matriks Pairwise AHP 5x5 + penolakan otomatis jika $CR > 0{,}10$, Audit Hitung Manual (`X`, `R`, `WS`, `CV`, `V_i`), serta Decision Analysis (*Sensitivity / Spearman's Rho*, *What-If*, dan *Goal Seeking*) + **Mode Presentasi** (tombol `P`).

## Pemetaan 3 Subsistem SPK

1. **Subsistem Manajemen Data: Laravel 13 + MySQL 8 (`laravel-app/`)**
   - Tabel `alternatives` (50 paket ISP dari 10 provider), `ahp_configs` (konfigurasi matriks pairwise 5x5 + hasil konsistensi), dan `users` (autentikasi Admin/Analis) pada database `spk_isp_v2`.
   - Fitur: CRUD lengkap, filter/pencarian, Import/Export CSV dengan proteksi *CSV formula injection*, peringatan otomatis jika jumlah data `< 45`, dan tombol reset 50 data bawaan.
2. **Subsistem Manajemen Model: Rust MADM Engine (`rust-engine/`)**
   - Binary native Rust (`target/release/spk-madm-engine`, presisi `f64`) dipanggil oleh Laravel via `App\Services\RustMadmService` melalui JSON stdin/stdout (latensi eksekusi sekitar 1 sampai 3 ms, tanpa server tambahan).
   - Metode eksklusif sesuai rubrik kuliah:
     - **AHP 5x5** (Skala Saaty 1 sampai 9, normalisasi kolom, bobot prioritas $w$, $WS$, $CV$, $\lambda_{\text{maks}}$, $CI$, $RI$, $CR \le 0{,}10$, menolak otomatis jika $CR > 0{,}10$).
     - **SAW** (Normalisasi Benefit/Cost dan skor preferensi $V_i$).
     - **Decision Analysis** (*Sensitivity & Scenario Analysis* dengan *Spearman's Rho* dan deteksi *Rank Reversal*, *What-If Analysis*, serta *Goal Seeking* dua rezim).
3. **Subsistem Antarmuka Pengguna: Blade + Tailwind CSS v4 + Chart.js Lokal**
   - Desain *Editorial Riset & Instrumen Keputusan* (`DESIGN.md`), seluruh CSS dan Chart.js dibundel lokal lewat Vite (`public/build/`), **100% offline-safe tanpa CDN eksternal**.

## Cara Menjalankan

```bash
# 1. Pastikan binary Rust sudah dibuild (sekali saja atau jika kode Rust diubah)
cd v2-laravel-rust/rust-engine
cargo build --release

# 2. Jalankan migrasi & seeder 50 data ISP + akun admin ke MySQL (sekali saja)
cd ../laravel-app
php artisan migrate:fresh --seed

# 3. Jalankan server Laravel (pakai port 8001 agar tidak bentrok dengan FastAPI port 8000)
php artisan serve --host=127.0.0.1 --port=8001
```

Buka browser ke:
- **Portal Pengguna Umum:** `http://127.0.0.1:8001/`
- **Login Panel Admin / Analis:** `http://127.0.0.1:8001/admin/login` (`admin@spk.local` / `admin123`)
- **Panel Admin / Analis:** `http://127.0.0.1:8001/admin`

## Cara Menjalankan Pengujian Otomatis

```bash
# Uji unit & Golden Oracle parity 4 desimal (Rust)
cargo test --manifest-path v2-laravel-rust/rust-engine/Cargo.toml

# Uji integrasi End-to-End Dual-Portal Laravel + MySQL + Rust Engine
cd v2-laravel-rust/laravel-app && php artisan test --filter=SpkApiTest
```
