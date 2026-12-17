# SPK Pemilihan Provider Internet Rumah (v1: Python + FastAPI + SQLite)

Versi utama (*baseline akademik*) aplikasi **Sistem Pendukung Keputusan Pemilihan Provider Internet Rumah (Topik 12)** menggunakan **Python 3 + FastAPI + SQLite + HTML/CSS/Vanilla JS + Chart.js lokal**, dengan pola **Dual-Portal Architecture** (Portal Pengguna Umum `/` dan Panel Admin/Analis `/admin`).

## Cara Menjalankan

```bash
# Dari root repository fp-spk-internet:
cd v1-python-fastapi

# 1. Buat virtual environment & pasang dependensi (sekali saja)
python3 -m venv venv
source venv/bin/activate        # Windows: .\venv\Scripts\activate
pip install -r requirements.txt

# 2. Jalankan server FastAPI/Uvicorn
uvicorn backend.main:app --reload --port 8000
```

Buka browser ke:
- **Portal Pengguna Umum:** `http://127.0.0.1:8000/`
- **Login Panel Admin / Analis:** `http://127.0.0.1:8000/admin/login`
  - **Email:** `admin@spk.local`
  - **Sandi:** `admin123`
- **Panel Admin / Analis:** `http://127.0.0.1:8000/admin`

## Menjalankan Verifikasi & Audit QA

```bash
cd v1-python-fastapi
python scripts/verify_calculations.py      # Cek akurasi manual vs engine (4 desimal)
python scripts/run_qa_audit.py             # Audit penuh 20/20 PASS -> ../data/qa_report.md
python scripts/generate_excel_workbooks.py # Bangun ulang 2 file Excel di ../excel/
```
