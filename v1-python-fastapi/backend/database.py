"""
Subsistem Manajemen Data (SQLite Database & CSV Seeding)
SPK Pemilihan Provider Internet Rumah (Topik 12)

Mengelola penyimpanan persisten SQLite (data/spk_isp.db) untuk:
1. Data alternatif paket provider internet rumah (50 data default Siregar & Wulandari, 2021)
2. Konfigurasi matriks perbandingan berpasangan AHP aktif & bobot prioritas
3. Operasi CRUD, import/export CSV, serta reset ke data default.
"""

from __future__ import annotations

import csv
import io
import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional

from backend.madm_engine import (
    CRITERIA,
    DEFAULT_AHP_MATRIX,
    calculate_ahp,
    validate_alternatives,
)

APP_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = APP_DIR.parent
DEFAULT_DB_PATH = REPO_ROOT / "data" / "spk_isp.db"
DEFAULT_CSV_PATH = REPO_ROOT / "data" / "isp_alternatives.csv"

CSV_COLUMNS = [
    "kode",
    "nama_alternatif",
    "provider",
    "c1_harga_bulanan",
    "c2_area",
    "c3_kecepatan",
    "c4_tv_kabel",
    "c5_biaya_registrasi",
]

MIN_ALTERNATIVES_REQUIRED = 45


def get_connection(db_path: Path = DEFAULT_DB_PATH) -> sqlite3.Connection:
    """Membuka koneksi SQLite dengan row_factory dict-like."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def _row_to_dict(row: sqlite3.Row) -> Dict[str, Any]:
    return {
        "id": row["id"],
        "kode": row["kode"],
        "nama_alternatif": row["nama_alternatif"],
        "provider": row["provider"],
        "c1_harga_bulanan": float(row["c1_harga_bulanan"]),
        "c2_area": float(row["c2_area"]),
        "c3_kecepatan": float(row["c3_kecepatan"]),
        "c4_tv_kabel": float(row["c4_tv_kabel"]),
        "c5_biaya_registrasi": float(row["c5_biaya_registrasi"]),
    }


def parse_csv_content(csv_text: str) -> List[Dict[str, Any]]:
    """Parsing teks CSV menjadi daftar alternatif tervalidasi."""
    cleaned = csv_text.lstrip("\ufeff").strip()
    if not cleaned:
        raise ValueError("Konten CSV kosong.")

    reader = csv.DictReader(io.StringIO(cleaned))
    if reader.fieldnames is None:
        raise ValueError("Header CSV tidak ditemukan.")

    normalized_headers = [h.strip() for h in reader.fieldnames]
    missing_cols = [col for col in CSV_COLUMNS if col not in normalized_headers]
    if missing_cols:
        raise ValueError(
            f"Kolom CSV tidak lengkap. Kolom wajib yang hilang: {missing_cols}. "
            f"Format wajib: {', '.join(CSV_COLUMNS)}"
        )

    rows: List[Dict[str, Any]] = []
    for line_no, raw_row in enumerate(reader, start=2):
        # Abaikan baris benar-benar kosong
        if not any((v or "").strip() for v in raw_row.values()):
            continue
        row = {k.strip(): (v.strip() if isinstance(v, str) else v) for k, v in raw_row.items() if k}
        try:
            item = {
                "kode": str(row["kode"]).strip(),
                "nama_alternatif": str(row["nama_alternatif"]).strip(),
                "provider": str(row["provider"]).strip(),
                "c1_harga_bulanan": float(row["c1_harga_bulanan"]),
                "c2_area": float(row["c2_area"]),
                "c3_kecepatan": float(row["c3_kecepatan"]),
                "c4_tv_kabel": float(row["c4_tv_kabel"]),
                "c5_biaya_registrasi": float(row["c5_biaya_registrasi"]),
            }
        except (KeyError, ValueError, TypeError) as exc:
            raise ValueError(f"Kesalahan format data pada baris CSV ke-{line_no}: {exc}") from exc
        rows.append(item)

    validate_alternatives(rows)
    return rows


def load_csv_file(csv_path: Path = DEFAULT_CSV_PATH) -> List[Dict[str, Any]]:
    """Membaca file CSV dataset alternatif dari disk."""
    if not csv_path.exists():
        raise FileNotFoundError(f"File CSV default tidak ditemukan: {csv_path}")
    return parse_csv_content(csv_path.read_text(encoding="utf-8"))


def _csv_safe_text(val: Any) -> str:
    """Mencegah CSV formula injection pada aplikasi spreadsheet."""
    text = str(val)
    if text and text[0] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + text
    return text


def export_alternatives_to_csv(alternatives: List[Dict[str, Any]]) -> str:
    """Mengonversi daftar alternatif menjadi string CSV rapi."""
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=CSV_COLUMNS)
    writer.writeheader()
    for alt in alternatives:
        writer.writerow(
            {
                "kode": _csv_safe_text(alt["kode"]),
                "nama_alternatif": _csv_safe_text(alt["nama_alternatif"]),
                "provider": _csv_safe_text(alt["provider"]),
                "c1_harga_bulanan": int(round(alt["c1_harga_bulanan"]))
                if float(alt["c1_harga_bulanan"]).is_integer()
                else alt["c1_harga_bulanan"],
                "c2_area": int(round(alt["c2_area"]))
                if float(alt["c2_area"]).is_integer()
                else alt["c2_area"],
                "c3_kecepatan": int(round(alt["c3_kecepatan"]))
                if float(alt["c3_kecepatan"]).is_integer()
                else alt["c3_kecepatan"],
                "c4_tv_kabel": int(round(alt["c4_tv_kabel"]))
                if float(alt["c4_tv_kabel"]).is_integer()
                else alt["c4_tv_kabel"],
                "c5_biaya_registrasi": int(round(alt["c5_biaya_registrasi"]))
                if float(alt["c5_biaya_registrasi"]).is_integer()
                else alt["c5_biaya_registrasi"],
            }
        )
    return buf.getvalue()


def init_db(
    db_path: Path = DEFAULT_DB_PATH,
    csv_path: Path = DEFAULT_CSV_PATH,
) -> Dict[str, Any]:
    """
    Inisialisasi skema tabel SQLite dan seeding otomatis dari data/isp_alternatives.csv
    serta matriks AHP default (Siregar & Wulandari, 2021) jika tabel masih kosong.
    """
    with get_connection(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS alternatives (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                kode TEXT UNIQUE NOT NULL,
                nama_alternatif TEXT NOT NULL,
                provider TEXT NOT NULL,
                c1_harga_bulanan REAL NOT NULL CHECK(c1_harga_bulanan > 0),
                c2_area REAL NOT NULL CHECK(c2_area > 0 AND c2_area <= 100),
                c3_kecepatan REAL NOT NULL CHECK(c3_kecepatan > 0),
                c4_tv_kabel REAL NOT NULL CHECK(c4_tv_kabel > 0 AND c4_tv_kabel <= 100),
                c5_biaya_registrasi REAL NOT NULL CHECK(c5_biaya_registrasi > 0),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS ahp_config (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                matrix_json TEXT NOT NULL,
                weights_json TEXT NOT NULL,
                cr REAL NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        # Seed alternatif dari CSV jika tabel kosong
        alt_count = conn.execute("SELECT COUNT(*) FROM alternatives").fetchone()[0]
        seeded_alts = False
        if alt_count == 0 and csv_path.exists():
            rows = load_csv_file(csv_path)
            conn.executemany(
                """
                INSERT INTO alternatives (
                    kode, nama_alternatif, provider,
                    c1_harga_bulanan, c2_area, c3_kecepatan, c4_tv_kabel, c5_biaya_registrasi
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        r["kode"],
                        r["nama_alternatif"],
                        r["provider"],
                        r["c1_harga_bulanan"],
                        r["c2_area"],
                        r["c3_kecepatan"],
                        r["c4_tv_kabel"],
                        r["c5_biaya_registrasi"],
                    )
                    for r in rows
                ],
            )
            alt_count = len(rows)
            seeded_alts = True

        # Seed konfigurasi AHP default jika tabel kosong
        ahp_count = conn.execute("SELECT COUNT(*) FROM ahp_config WHERE id = 1").fetchone()[0]
        seeded_ahp = False
        if ahp_count == 0:
            default_ahp = calculate_ahp(DEFAULT_AHP_MATRIX)
            conn.execute(
                """
                INSERT INTO ahp_config (id, matrix_json, weights_json, cr)
                VALUES (1, ?, ?, ?)
                """,
                (
                    json.dumps(DEFAULT_AHP_MATRIX),
                    json.dumps(default_ahp["weights"]),
                    default_ahp["cr"],
                ),
            )
            seeded_ahp = True

        conn.commit()

    return {
        "db_path": str(db_path),
        "alternatives_count": alt_count,
        "seeded_alternatives": seeded_alts,
        "seeded_ahp": seeded_ahp,
    }


# ==============================================================================
# OPERASI CRUD ALTERNATIF
# ==============================================================================

def list_alternatives(
    provider: Optional[str] = None,
    search: Optional[str] = None,
    db_path: Path = DEFAULT_DB_PATH,
) -> List[Dict[str, Any]]:
    """Mengambil seluruh alternatif dengan dukungan filter provider & pencarian teks."""
    query = "SELECT * FROM alternatives WHERE 1=1"
    params: List[Any] = []
    if provider and provider.strip() and provider.strip().lower() != "all":
        query += " AND LOWER(provider) = LOWER(?)"
        params.append(provider.strip())
    if search and search.strip():
        like = f"%{search.strip()}%"
        query += " AND (kode LIKE ? OR nama_alternatif LIKE ? OR provider LIKE ?)"
        params.extend([like, like, like])
    query += " ORDER BY kode ASC"

    with get_connection(db_path) as conn:
        rows = conn.execute(query, params).fetchall()
    return [_row_to_dict(r) for r in rows]


def list_providers(db_path: Path = DEFAULT_DB_PATH) -> List[str]:
    """Mengembalikan daftar unik provider yang tersimpan di database."""
    with get_connection(db_path) as conn:
        rows = conn.execute("SELECT DISTINCT provider FROM alternatives ORDER BY provider ASC").fetchall()
    return [r["provider"] for r in rows]


def count_alternatives(db_path: Path = DEFAULT_DB_PATH) -> int:
    with get_connection(db_path) as conn:
        return int(conn.execute("SELECT COUNT(*) FROM alternatives").fetchone()[0])


def get_alternative(kode: str, db_path: Path = DEFAULT_DB_PATH) -> Optional[Dict[str, Any]]:
    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM alternatives WHERE UPPER(kode) = UPPER(?)", (kode.strip(),)
        ).fetchone()
    return _row_to_dict(row) if row else None


def create_alternative(data: Dict[str, Any], db_path: Path = DEFAULT_DB_PATH) -> Dict[str, Any]:
    """Menambahkan satu alternatif baru ke database."""
    validate_alternatives([data])
    kode = str(data["kode"]).strip().upper()
    with get_connection(db_path) as conn:
        existing = conn.execute(
            "SELECT 1 FROM alternatives WHERE UPPER(kode) = UPPER(?)", (kode,)
        ).fetchone()
        if existing:
            raise ValueError(f"Alternatif dengan kode '{kode}' sudah terdaftar.")
        conn.execute(
            """
            INSERT INTO alternatives (
                kode, nama_alternatif, provider,
                c1_harga_bulanan, c2_area, c3_kecepatan, c4_tv_kabel, c5_biaya_registrasi
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                kode,
                str(data["nama_alternatif"]).strip(),
                str(data["provider"]).strip(),
                float(data["c1_harga_bulanan"]),
                float(data["c2_area"]),
                float(data["c3_kecepatan"]),
                float(data["c4_tv_kabel"]),
                float(data["c5_biaya_registrasi"]),
            ),
        )
        conn.commit()
    created = get_alternative(kode, db_path)
    assert created is not None
    return created


def update_alternative(
    kode: str, data: Dict[str, Any], db_path: Path = DEFAULT_DB_PATH
) -> Dict[str, Any]:
    """Memperbarui data alternatif berdasarkan kode."""
    existing = get_alternative(kode, db_path)
    if not existing:
        raise KeyError(f"Alternatif dengan kode '{kode}' tidak ditemukan.")

    merged = {
        "kode": existing["kode"],
        "nama_alternatif": data.get("nama_alternatif", existing["nama_alternatif"]),
        "provider": data.get("provider", existing["provider"]),
        "c1_harga_bulanan": data.get("c1_harga_bulanan", existing["c1_harga_bulanan"]),
        "c2_area": data.get("c2_area", existing["c2_area"]),
        "c3_kecepatan": data.get("c3_kecepatan", existing["c3_kecepatan"]),
        "c4_tv_kabel": data.get("c4_tv_kabel", existing["c4_tv_kabel"]),
        "c5_biaya_registrasi": data.get("c5_biaya_registrasi", existing["c5_biaya_registrasi"]),
    }
    validate_alternatives([merged])

    with get_connection(db_path) as conn:
        conn.execute(
            """
            UPDATE alternatives
            SET nama_alternatif = ?,
                provider = ?,
                c1_harga_bulanan = ?,
                c2_area = ?,
                c3_kecepatan = ?,
                c4_tv_kabel = ?,
                c5_biaya_registrasi = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE UPPER(kode) = UPPER(?)
            """,
            (
                str(merged["nama_alternatif"]).strip(),
                str(merged["provider"]).strip(),
                float(merged["c1_harga_bulanan"]),
                float(merged["c2_area"]),
                float(merged["c3_kecepatan"]),
                float(merged["c4_tv_kabel"]),
                float(merged["c5_biaya_registrasi"]),
                existing["kode"],
            ),
        )
        conn.commit()
    updated = get_alternative(existing["kode"], db_path)
    assert updated is not None
    return updated


def delete_alternative(kode: str, db_path: Path = DEFAULT_DB_PATH) -> Dict[str, Any]:
    """Menghapus alternatif berdasarkan kode."""
    existing = get_alternative(kode, db_path)
    if not existing:
        raise KeyError(f"Alternatif dengan kode '{kode}' tidak ditemukan.")
    with get_connection(db_path) as conn:
        conn.execute("DELETE FROM alternatives WHERE UPPER(kode) = UPPER(?)", (existing["kode"],))
        conn.commit()
    return existing


def replace_all_alternatives(
    rows: List[Dict[str, Any]], db_path: Path = DEFAULT_DB_PATH
) -> int:
    """Mengganti seluruh isi tabel alternatives (digunakan untuk Import CSV & Reset Default)."""
    validate_alternatives(rows)
    with get_connection(db_path) as conn:
        conn.execute("DELETE FROM alternatives")
        conn.executemany(
            """
            INSERT INTO alternatives (
                kode, nama_alternatif, provider,
                c1_harga_bulanan, c2_area, c3_kecepatan, c4_tv_kabel, c5_biaya_registrasi
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    str(r["kode"]).strip().upper(),
                    str(r["nama_alternatif"]).strip(),
                    str(r["provider"]).strip(),
                    float(r["c1_harga_bulanan"]),
                    float(r["c2_area"]),
                    float(r["c3_kecepatan"]),
                    float(r["c4_tv_kabel"]),
                    float(r["c5_biaya_registrasi"]),
                )
                for r in rows
            ],
        )
        conn.commit()
    return len(rows)


def reset_alternatives_from_csv(
    db_path: Path = DEFAULT_DB_PATH,
    csv_path: Path = DEFAULT_CSV_PATH,
) -> int:
    """Mengembalikan data alternatif di SQLite ke 50 data default CSV."""
    rows = load_csv_file(csv_path)
    return replace_all_alternatives(rows, db_path=db_path)


# ==============================================================================
# KONFIGURASI MATRIKS AHP
# ==============================================================================

def get_ahp_config(db_path: Path = DEFAULT_DB_PATH) -> Dict[str, Any]:
    """Mengambil matriks AHP tersimpan dari SQLite."""
    with get_connection(db_path) as conn:
        row = conn.execute("SELECT * FROM ahp_config WHERE id = 1").fetchone()
    if not row:
        init_db(db_path=db_path)
        with get_connection(db_path) as conn:
            row = conn.execute("SELECT * FROM ahp_config WHERE id = 1").fetchone()
    assert row is not None
    return {
        "pairwise_matrix": json.loads(row["matrix_json"]),
        "weights": json.loads(row["weights_json"]),
        "cr": float(row["cr"]),
        "updated_at": row["updated_at"],
    }


def save_ahp_config(
    pairwise_matrix: List[List[float]],
    db_path: Path = DEFAULT_DB_PATH,
) -> Dict[str, Any]:
    """
    Memvalidasi konsistensi AHP (CR <= 0.10) dan menyimpan matriks ke SQLite.
    Menolak keras jika CR > 0.10 sesuai aturan GEMINI.md.
    """
    ahp_result = calculate_ahp(pairwise_matrix, expected_n=len(CRITERIA))
    if not ahp_result["is_consistent"]:
        raise ValueError(ahp_result["message"])

    with get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT INTO ahp_config (id, matrix_json, weights_json, cr, updated_at)
            VALUES (1, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(id) DO UPDATE SET
                matrix_json = excluded.matrix_json,
                weights_json = excluded.weights_json,
                cr = excluded.cr,
                updated_at = CURRENT_TIMESTAMP
            """,
            (
                json.dumps(ahp_result["pairwise_matrix"]),
                json.dumps(ahp_result["weights"]),
                ahp_result["cr"],
            ),
        )
        conn.commit()
    return ahp_result


def reset_ahp_config(db_path: Path = DEFAULT_DB_PATH) -> Dict[str, Any]:
    """Mereset matriks AHP ke default Tabel 2 Siregar & Wulandari (2021)."""
    return save_ahp_config(DEFAULT_AHP_MATRIX, db_path=db_path)
