"""
Backend REST API (FastAPI) — SPK Pemilihan Provider Internet Rumah (Topik 12)
Integrasi Subsistem Manajemen Data (SQLite), Subsistem Manajemen Model (AHP + SAW),
dan Subsistem Antarmuka Pengguna (Frontend Statis).
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from backend.database import (
    MIN_ALTERNATIVES_REQUIRED,
    count_alternatives,
    create_alternative,
    delete_alternative,
    export_alternatives_to_csv,
    get_ahp_config,
    get_alternative,
    init_db,
    list_alternatives,
    list_providers,
    parse_csv_content,
    replace_all_alternatives,
    reset_ahp_config,
    reset_alternatives_from_csv,
    save_ahp_config,
    update_alternative,
)
from backend.madm_engine import (
    CRITERIA,
    DEFAULT_AHP_MATRIX,
    LITERATURE_REFERENCE,
    SAATY_RI,
    SCENARIO_PRESETS,
    calculate_ahp,
    calculate_saw,
    run_all_scenarios,
    run_goal_seeking,
    run_sensitivity_analysis,
    run_what_if_analysis,
)

ROOT_DIR = Path(__file__).resolve().parent.parent
FRONTEND_INDEX = ROOT_DIR / "frontend" / "index.html"
FRONTEND_STATIC_DIR = ROOT_DIR / "frontend" / "static"


# ==============================================================================
# LIFESPAN & INISIALISASI FASTAPI
# ==============================================================================

@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="SPK Pemilihan Provider Internet Rumah (AHP + SAW)",
    description=(
        "Aplikasi Sistem Pendukung Keputusan berbasis Multi-Attribute Decision Making "
        "(AHP + SAW) mengacu pada Siregar & Wulandari (2021)."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8000", "http://127.0.0.1:8000"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type"],
)

if FRONTEND_STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_STATIC_DIR)), name="static")


# ==============================================================================
# PYDANTIC SCHEMAS
# ==============================================================================

class AlternativeCreate(BaseModel):
    kode: str = Field(..., min_length=1, max_length=20, pattern=r"^[A-Za-z0-9_-]{1,20}$")
    nama_alternatif: str = Field(..., min_length=2, max_length=120)
    provider: str = Field(..., min_length=2, max_length=60)
    c1_harga_bulanan: float = Field(..., gt=0)
    c2_area: float = Field(..., gt=0, le=100)
    c3_kecepatan: float = Field(..., gt=0)
    c4_tv_kabel: float = Field(..., gt=0, le=100)
    c5_biaya_registrasi: float = Field(..., gt=0)


class AlternativeUpdate(BaseModel):
    nama_alternatif: Optional[str] = Field(None, min_length=2, max_length=120)
    provider: Optional[str] = Field(None, min_length=2, max_length=60)
    c1_harga_bulanan: Optional[float] = Field(None, gt=0)
    c2_area: Optional[float] = Field(None, gt=0, le=100)
    c3_kecepatan: Optional[float] = Field(None, gt=0)
    c4_tv_kabel: Optional[float] = Field(None, gt=0, le=100)
    c5_biaya_registrasi: Optional[float] = Field(None, gt=0)


class CsvImportPayload(BaseModel):
    csv_content: str = Field(..., min_length=10)


class AhpMatrixPayload(BaseModel):
    pairwise_matrix: List[List[float]]


class WhatIfPayload(BaseModel):
    target_kode: str
    changes: Dict[str, float]


class SensitivityPayload(BaseModel):
    scenario_key: Optional[str] = None
    custom_weights: Optional[Dict[str, float]] = None


class GoalSeekingPayload(BaseModel):
    target_kode: Optional[str] = None
    criterion_field: str = "c1_harga_bulanan"
    rival_kode: Optional[str] = None


def _build_min_warning(total: int) -> Optional[str]:
    if total < MIN_ALTERNATIVES_REQUIRED:
        return (
            f"Peringatan: Jumlah data alternatif saat ini ({total}) kurang dari batas "
            f"minimum spesifikasi tugas ({MIN_ALTERNATIVES_REQUIRED} alternatif). "
            "Harap tambahkan data atau gunakan tombol Reset Data Default."
        )
    return None


# ==============================================================================
# FRONTEND & METADATA ENDPOINTS
# ==============================================================================

@app.get("/", include_in_schema=False)
def serve_frontend():
    if not FRONTEND_INDEX.exists():
        raise HTTPException(status_code=404, detail="File frontend/index.html tidak ditemukan.")
    return FileResponse(str(FRONTEND_INDEX), media_type="text/html")


@app.get("/api/health")
def api_health() -> Dict[str, Any]:
    total = count_alternatives()
    ahp_cfg = get_ahp_config()
    return {
        "status": "ok",
        "topic": "Topik 12 — Sistem Pemilihan Provider Internet Rumah",
        "methods": ["AHP", "SAW"],
        "reference": LITERATURE_REFERENCE,
        "total_alternatives": total,
        "min_required_alternatives": MIN_ALTERNATIVES_REQUIRED,
        "warning_below_min": _build_min_warning(total),
        "ahp_cr": round(ahp_cfg["cr"], 4),
        "ahp_consistent": ahp_cfg["cr"] <= 0.10,
    }


@app.get("/api/criteria")
def api_criteria() -> Dict[str, Any]:
    ahp_cfg = get_ahp_config()
    ahp_res = calculate_ahp(ahp_cfg["pairwise_matrix"])
    presets = []
    for key, preset in SCENARIO_PRESETS.items():
        w = preset["weights"] if preset["weights"] is not None else ahp_res["weights_rounded_dict"]
        presets.append(
            {
                "key": key,
                "name": preset["name"],
                "description": preset["description"],
                "weights": w,
            }
        )
    return {
        "reference": LITERATURE_REFERENCE,
        "criteria": CRITERIA,
        "saaty_ri": SAATY_RI,
        "default_ahp_matrix": DEFAULT_AHP_MATRIX,
        "scenario_presets": presets,
    }


# ==============================================================================
# SUBSISTEM MANAJEMEN DATA: CRUD ALTERNATIF & CSV IMPORT/EXPORT
# ==============================================================================

@app.get("/api/alternatives")
def api_list_alternatives(
    provider: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
) -> Dict[str, Any]:
    items = list_alternatives(provider=provider, search=search)
    total_all = count_alternatives()
    return {
        "items": items,
        "filtered_count": len(items),
        "total": total_all,
        "min_required": MIN_ALTERNATIVES_REQUIRED,
        "warning_below_min": _build_min_warning(total_all),
        "providers": list_providers(),
    }


@app.get("/api/alternatives/export/csv")
def api_export_csv():
    items = list_alternatives()
    csv_str = export_alternatives_to_csv(items)
    return PlainTextResponse(
        content=csv_str,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="isp_alternatives.csv"'},
    )


@app.post("/api/alternatives/import/csv")
async def api_import_csv(request: Request) -> Dict[str, Any]:
    """
    Import CSV fleksibel: mendukung JSON {"csv_content": "..."} maupun body text/csv langsung.
    """
    content_type = (request.headers.get("content-type") or "").lower()
    csv_text = ""

    try:
        if "application/json" in content_type:
            body = await request.json()
            csv_text = str(body.get("csv_content", ""))
        else:
            raw = await request.body()
            csv_text = raw.decode("utf-8-sig")

        rows = parse_csv_content(csv_text)
        inserted = replace_all_alternatives(rows)
        warning = _build_min_warning(inserted)
        return {
            "status": "success",
            "imported_count": inserted,
            "total": inserted,
            "min_required": MIN_ALTERNATIVES_REQUIRED,
            "warning_below_min": warning,
            "message": (
                f"Berhasil mengimpor {inserted} data alternatif ISP."
                + (f" {warning}" if warning else "")
            ),
        }
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Gagal memproses CSV: {exc}") from exc


@app.post("/api/alternatives/reset")
def api_reset_alternatives() -> Dict[str, Any]:
    try:
        total = reset_alternatives_from_csv()
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {
        "status": "success",
        "total": total,
        "warning_below_min": _build_min_warning(total),
        "message": f"Data alternatif berhasil direset ke {total} paket default CSV.",
    }


@app.get("/api/alternatives/{kode}")
def api_get_alternative(kode: str) -> Dict[str, Any]:
    item = get_alternative(kode)
    if not item:
        raise HTTPException(status_code=404, detail=f"Alternatif '{kode}' tidak ditemukan.")
    return item


@app.post("/api/alternatives")
def api_create_alternative(payload: AlternativeCreate) -> Dict[str, Any]:
    try:
        created = create_alternative(payload.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    total = count_alternatives()
    return {
        "status": "success",
        "item": created,
        "total": total,
        "warning_below_min": _build_min_warning(total),
        "message": f"Alternatif '{created['kode']}' berhasil ditambahkan.",
    }


@app.put("/api/alternatives/{kode}")
def api_update_alternative(kode: str, payload: AlternativeUpdate) -> Dict[str, Any]:
    update_data = {k: v for k, v in payload.model_dump().items() if v is not None}
    if not update_data:
        raise HTTPException(status_code=400, detail="Tidak ada field yang diperbarui.")
    try:
        updated = update_alternative(kode, update_data)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {
        "status": "success",
        "item": updated,
        "total": count_alternatives(),
        "message": f"Alternatif '{updated['kode']}' berhasil diperbarui.",
    }


@app.delete("/api/alternatives/{kode}")
def api_delete_alternative(kode: str) -> Dict[str, Any]:
    try:
        deleted = delete_alternative(kode)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    total = count_alternatives()
    warning = _build_min_warning(total)
    return {
        "status": "success",
        "deleted": deleted,
        "total": total,
        "min_required": MIN_ALTERNATIVES_REQUIRED,
        "warning_below_min": warning,
        "message": (
            f"Alternatif '{deleted['kode']}' berhasil dihapus."
            + (f" {warning}" if warning else "")
        ),
    }


# ==============================================================================
# SUBSISTEM MANAJEMEN MODEL: AHP & SAW
# ==============================================================================

@app.get("/api/ahp")
def api_get_ahp() -> Dict[str, Any]:
    cfg = get_ahp_config()
    res = calculate_ahp(cfg["pairwise_matrix"])
    res["updated_at"] = cfg["updated_at"]
    return res


@app.post("/api/ahp/calculate")
def api_calculate_ahp(payload: AhpMatrixPayload) -> Dict[str, Any]:
    """Hitung preview bobot AHP & uji konsistensi (tanpa menyimpan ke SQLite)."""
    try:
        return calculate_ahp(payload.pairwise_matrix, expected_n=len(CRITERIA))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.put("/api/ahp")
def api_save_ahp(payload: AhpMatrixPayload):
    """
    Validasi dan simpan matriks pairwise AHP ke SQLite.
    Menolak penyimpanan (HTTP 400) apabila CR > 0.10 (TIDAK KONSISTEN).
    """
    try:
        ahp_res = calculate_ahp(payload.pairwise_matrix, expected_n=len(CRITERIA))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    if not ahp_res["is_consistent"]:
        return JSONResponse(
            status_code=400,
            content={
                "status": "error",
                "detail": ahp_res["message"],
                "ahp": ahp_res,
            },
        )

    saved = save_ahp_config(payload.pairwise_matrix)
    return {
        "status": "success",
        "message": "Matriks perbandingan AHP konsisten dan berhasil disimpan.",
        "ahp": saved,
    }


@app.post("/api/ahp/reset")
def api_reset_ahp() -> Dict[str, Any]:
    saved = reset_ahp_config()
    return {
        "status": "success",
        "message": "Matriks AHP berhasil direset ke default Tabel 2 Siregar & Wulandari (2021).",
        "ahp": saved,
    }


@app.get("/api/saw")
def api_get_saw() -> Dict[str, Any]:
    """Perhitungan lengkap AHP aktif + SAW (Matriks X, Matriks R, Vi, dan Peringkat)."""
    alternatives = list_alternatives()
    if not alternatives:
        raise HTTPException(status_code=400, detail="Data alternatif kosong.")

    cfg = get_ahp_config()
    ahp_res = calculate_ahp(cfg["pairwise_matrix"])
    saw_res = calculate_saw(alternatives, ahp_res["weights"])
    total = len(alternatives)

    return {
        "reference": LITERATURE_REFERENCE,
        "total_alternatives": total,
        "min_required": MIN_ALTERNATIVES_REQUIRED,
        "warning_below_min": _build_min_warning(total),
        "providers": list_providers(),
        "ahp": ahp_res,
        "saw": saw_res,
    }


# ==============================================================================
# MODUL EVALUASI & ANALISIS KEPUTUSAN (DECISION ANALYSIS)
# ==============================================================================

@app.post("/api/analysis/what-if")
def api_what_if(payload: WhatIfPayload) -> Dict[str, Any]:
    alternatives = list_alternatives()
    cfg = get_ahp_config()
    ahp_res = calculate_ahp(cfg["pairwise_matrix"])
    try:
        return run_what_if_analysis(
            alternatives=alternatives,
            weights=ahp_res["weights"],
            target_kode=payload.target_kode.strip().upper(),
            changes=payload.changes,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/analysis/sensitivity")
def api_sensitivity(payload: SensitivityPayload) -> Dict[str, Any]:
    alternatives = list_alternatives()
    cfg = get_ahp_config()
    ahp_res = calculate_ahp(cfg["pairwise_matrix"])
    try:
        return run_sensitivity_analysis(
            alternatives=alternatives,
            custom_weights=payload.custom_weights,
            scenario_key=payload.scenario_key,
            baseline_weights=ahp_res["weights"],
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/analysis/scenarios")
def api_all_scenarios() -> Dict[str, Any]:
    alternatives = list_alternatives()
    cfg = get_ahp_config()
    ahp_res = calculate_ahp(cfg["pairwise_matrix"], expected_n=len(CRITERIA))
    try:
        results = run_all_scenarios(alternatives, baseline_weights=ahp_res["weights"])
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {
        "baseline_weights": ahp_res["weights_dict"],
        "scenarios": results,
    }


@app.post("/api/analysis/goal-seeking")
def api_goal_seeking(payload: GoalSeekingPayload) -> Dict[str, Any]:
    alternatives = list_alternatives()
    cfg = get_ahp_config()
    ahp_res = calculate_ahp(cfg["pairwise_matrix"])
    try:
        return run_goal_seeking(
            alternatives=alternatives,
            weights=ahp_res["weights"],
            target_kode=payload.target_kode.strip().upper() if payload.target_kode else None,
            criterion_field=payload.criterion_field,
            rival_kode=payload.rival_kode.strip().upper() if payload.rival_kode else None,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
