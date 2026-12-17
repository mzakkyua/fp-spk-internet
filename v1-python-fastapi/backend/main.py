"""
Backend REST API (FastAPI) — SPK Pemilihan Provider Internet Rumah (Topik 12)
Integrasi Subsistem Manajemen Data (SQLite), Subsistem Manajemen Model (AHP + SAW),
dan Subsistem Antarmuka Pengguna (Frontend Statis).
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import parse_qs

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse, RedirectResponse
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
FRONTEND_PORTAL = ROOT_DIR / "frontend" / "portal.html"
FRONTEND_ADMIN_LOGIN = ROOT_DIR / "frontend" / "admin-login.html"
FRONTEND_STATIC_DIR = ROOT_DIR / "frontend" / "static"

ADMIN_EMAIL = os.environ.get("SPK_ADMIN_EMAIL", "admin@spk.local")
ADMIN_PASSWORD = os.environ.get("SPK_ADMIN_PASSWORD", "admin123")
ADMIN_SESSION_COOKIE = "spk_admin_session"
ADMIN_SESSION_SECRET = os.environ.get(
    "SPK_SESSION_SECRET", "spk-internet-rumah-local-session-secret-2026"
).encode("utf-8")


def _sign_session(email: str, exp: int) -> str:
    payload = f"{email}|{exp}"
    sig = hmac.new(ADMIN_SESSION_SECRET, payload.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{payload}|{sig}"


def _verify_session(token: Optional[str]) -> Optional[str]:
    if not token:
        return None
    parts = token.split("|")
    if len(parts) != 3:
        return None
    email, exp_str, sig = parts
    try:
        exp = int(exp_str)
    except ValueError:
        return None
    if exp < int(time.time()):
        return None
    expected = hmac.new(
        ADMIN_SESSION_SECRET, f"{email}|{exp}".encode("utf-8"), hashlib.sha256
    ).hexdigest()
    if not hmac.compare_digest(sig, expected):
        return None
    return email


def _is_admin_authenticated(request: Request) -> bool:
    return _verify_session(request.cookies.get(ADMIN_SESSION_COOKIE)) is not None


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


class RecommendPriorities(BaseModel):
    harga: float = Field(default=3, ge=0, le=5)
    area: float = Field(default=3, ge=0, le=5)
    kecepatan: float = Field(default=3, ge=0, le=5)
    tv: float = Field(default=1, ge=0, le=5)
    registrasi: float = Field(default=2, ge=0, le=5)


class RecommendPayload(BaseModel):
    profile: str = Field(default="seimbang", pattern=r"^(seimbang|hemat|kencang|keluarga|custom)$")
    priorities: Optional[RecommendPriorities] = None
    max_budget: Optional[float] = Field(default=None, gt=0)
    min_speed: Optional[float] = Field(default=None, gt=0)
    provider: Optional[str] = Field(default=None, max_length=80)


def _fmt_rp(val: float) -> str:
    return f"Rp {int(round(val)):,}".replace(",", ".")


def _build_human_explanation(item: Dict[str, Any]) -> Dict[str, Any]:
    norm = item["normalized_values"]
    weighted = item["weighted_values"]
    c1 = float(item["c1_harga_bulanan"])
    c2 = int(round(float(item["c2_area"])))
    c3 = int(round(float(item["c3_kecepatan"])))
    c4 = int(round(float(item["c4_tv_kabel"])))
    c5 = float(item["c5_biaya_registrasi"])

    candidates = {
        "C1": {
            "contrib": float(weighted["C1"]),
            "norm": float(norm["C1"]),
            "short": f"harga bulanan hemat ({_fmt_rp(c1)}/bulan)",
            "detail": (
                f"Tarif bulanan sangat terjangkau ({_fmt_rp(c1)}/bulan) dibanding mayoritas paket lain."
                if float(norm["C1"]) >= 0.85
                else f"Tarif bulanan sebesar {_fmt_rp(c1)}/bulan seimbang dengan spesifikasi yang didapat."
            ),
        },
        "C2": {
            "contrib": float(weighted["C2"]),
            "norm": float(norm["C2"]),
            "short": f"cakupan area luas (skor {c2}/100)",
            "detail": (
                f"Jangkauan wilayah termasuk sangat luas (skor cakupan {c2} dari 100)."
                if float(norm["C2"]) >= 0.88
                else f"Dukungan jangkauan area cukup baik (skor {c2} dari 100)."
            ),
        },
        "C3": {
            "contrib": float(weighted["C3"]),
            "norm": float(norm["C3"]),
            "short": f"kecepatan tinggi ({c3} Mbps)",
            "detail": (
                f"Kecepatan {c3} Mbps sangat lega untuk kerja jarak jauh, rapat video, dan banyak perangkat."
                if float(norm["C3"]) >= 0.80
                else f"Kecepatan {c3} Mbps memadai untuk kebutuhan browsing dan streaming harian."
            ),
        },
        "C4": {
            "contrib": float(weighted["C4"]),
            "norm": float(norm["C4"]),
            "short": f"dukungan TV kabel kuat (skor {c4}/100)",
            "detail": (
                f"Pilihan layanan TV kabel tergolong lengkap untuk hiburan keluarga (skor {c4} dari 100)."
                if float(norm["C4"]) >= 0.85
                else f"Tersedia opsi layanan TV kabel dengan skor {c4} dari 100."
            ),
        },
        "C5": {
            "contrib": float(weighted["C5"]),
            "norm": float(norm["C5"]),
            "short": f"biaya pasang ringan ({_fmt_rp(c5)})",
            "detail": (
                f"Biaya pemasangan awal sangat ringan ({_fmt_rp(c5)}), membantu menekan pengeluaran bulan pertama."
                if float(norm["C5"]) >= 0.80
                else f"Biaya pemasangan awal sebesar {_fmt_rp(c5)}."
            ),
        },
    }

    sorted_keys = sorted(candidates.keys(), key=lambda k: candidates[k]["contrib"], reverse=True)
    strong = [k for k in sorted_keys if candidates[k]["norm"] >= 0.72]
    if len(strong) < 2:
        strong = sorted_keys[:2]

    headline = (
        f"Cocok untuk kebutuhan Anda berkat {candidates[strong[0]]['short']} "
        f"serta {candidates[strong[1]]['short']}."
    )
    reasons = [candidates[k]["detail"] for k in strong[:3]]

    if c1 >= 500000:
        tradeoff = (
            f"Pertimbangan: tarif bulanannya ({_fmt_rp(c1)}) berada di kelas menengah ke atas, "
            "sepadan jika Anda memang butuh kecepatan tinggi."
        )
    elif c3 <= 30:
        tradeoff = (
            f"Pertimbangan: kecepatan {c3} Mbps paling pas untuk 1 sampai 3 perangkat "
            "pemakaian ringan hingga sedang."
        )
    elif c5 >= 300000:
        tradeoff = (
            f"Pertimbangan: biaya pemasangan awal ({_fmt_rp(c5)}) relatif lebih tinggi "
            "dibanding paket promo pasang murah."
        )
    elif c4 < 65:
        tradeoff = (
            f"Pertimbangan: fitur TV kabelnya terbatas (skor {c4}/100), "
            "lebih cocok jika fokus utama Anda pada koneksi internet saja."
        )
    else:
        tradeoff = (
            f"Pertimbangan: pastikan ketersediaan jaringan fiber {item['provider']} "
            "pada alamat rumah Anda sebelum mendaftar."
        )

    return {"headline": headline, "reasons": reasons, "tradeoff": tradeoff}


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
def serve_user_portal():
    if not FRONTEND_PORTAL.exists():
        raise HTTPException(status_code=404, detail="File frontend/portal.html tidak ditemukan.")
    return FileResponse(str(FRONTEND_PORTAL), media_type="text/html")


@app.get("/admin/login", include_in_schema=False)
def serve_admin_login(request: Request):
    if _is_admin_authenticated(request):
        return RedirectResponse(url="/admin", status_code=302)
    if not FRONTEND_ADMIN_LOGIN.exists():
        raise HTTPException(status_code=404, detail="File frontend/admin-login.html tidak ditemukan.")
    return FileResponse(str(FRONTEND_ADMIN_LOGIN), media_type="text/html")


@app.post("/admin/login", include_in_schema=False)
async def submit_admin_login(request: Request):
    content_type = (request.headers.get("content-type") or "").lower()
    raw_body = await request.body()
    email = ""
    password = ""
    remember = False

    if "application/json" in content_type:
        data = json.loads(raw_body.decode("utf-8") or "{}")
        email = str(data.get("email", "")).strip()
        password = str(data.get("password", ""))
        remember = bool(data.get("remember", False))
    else:
        parsed = parse_qs(raw_body.decode("utf-8"), keep_blank_values=True)
        email = (parsed.get("email") or [""])[0].strip()
        password = (parsed.get("password") or [""])[0]
        remember = (parsed.get("remember") or [""])[0] in ("1", "true", "on")

    valid_email = hmac.compare_digest(email.lower(), ADMIN_EMAIL.lower())
    valid_pass = hmac.compare_digest(password, ADMIN_PASSWORD)
    wants_json = "application/json" in (request.headers.get("accept") or "").lower()

    if not (valid_email and valid_pass):
        if wants_json:
            return JSONResponse(
                status_code=401,
                content={"message": "Email atau kata sandi admin tidak sesuai."},
            )
        return RedirectResponse(url="/admin/login?error=1", status_code=303)

    ttl = 60 * 60 * 24 * 7 if remember else 60 * 60 * 12
    token = _sign_session(ADMIN_EMAIL, int(time.time()) + ttl)
    resp: Any = (
        JSONResponse({"status": "ok", "redirect": "/admin"})
        if wants_json
        else RedirectResponse(url="/admin", status_code=303)
    )
    resp.set_cookie(
        key=ADMIN_SESSION_COOKIE,
        value=token,
        max_age=ttl,
        httponly=True,
        samesite="lax",
        path="/",
    )
    return resp


@app.post("/admin/logout", include_in_schema=False)
def submit_admin_logout():
    resp = RedirectResponse(url="/", status_code=303)
    resp.delete_cookie(key=ADMIN_SESSION_COOKIE, path="/")
    return resp


@app.get("/admin", include_in_schema=False)
def serve_admin_dashboard(request: Request):
    if not _is_admin_authenticated(request):
        return RedirectResponse(url="/admin/login", status_code=302)
    if not FRONTEND_INDEX.exists():
        raise HTTPException(status_code=404, detail="File frontend/index.html tidak ditemukan.")
    return FileResponse(str(FRONTEND_INDEX), media_type="text/html")


@app.get("/api/auth/me")
def api_auth_me(request: Request) -> Dict[str, Any]:
    email = _verify_session(request.cookies.get(ADMIN_SESSION_COOKIE))
    return {"authenticated": email is not None, "email": email}


@app.post("/api/recommend")
def api_recommend(payload: RecommendPayload) -> Dict[str, Any]:
    alternatives = list_alternatives()
    if not alternatives:
        raise HTTPException(status_code=400, detail="Data alternatif kosong.")

    cfg = get_ahp_config()
    ahp_res = calculate_ahp(cfg["pairwise_matrix"])

    profile_map = {
        "seimbang": {
            "label": "Seimbang (Standar Rumah Tangga)",
            "summary": "Menyeimbangkan harga bulanan, luas jangkauan jaringan, dan kecepatan internet sesuai acuan standar.",
            "weights": ahp_res["weights"],
        },
        "hemat": {
            "label": "Hemat Biaya & Anak Kos",
            "summary": "Mengutamakan tarif bulanan paling terjangkau dan biaya pemasangan awal yang ringan.",
            "weights": [0.52, 0.15, 0.12, 0.03, 0.18],
        },
        "kencang": {
            "label": "Kerja Remote, Rapat Video & Gaming",
            "summary": "Mengutamakan kecepatan internet tinggi dengan jangkauan area yang andal.",
            "weights": [0.18, 0.22, 0.48, 0.05, 0.07],
        },
        "keluarga": {
            "label": "Hiburan Keluarga & TV Kabel",
            "summary": "Mengutamakan kelengkapan layanan TV kabel dan cakupan wilayah luas untuk kebutuhan rumah tangga.",
            "weights": [0.20, 0.25, 0.20, 0.30, 0.05],
        },
    }

    if payload.profile == "custom":
        p = payload.priorities or RecommendPriorities()
        raw = [float(p.harga), float(p.area), float(p.kecepatan), float(p.tv), float(p.registrasi)]
        total_w = sum(raw)
        if total_w <= 0:
            raise HTTPException(
                status_code=400,
                detail="Pilih minimal satu prioritas kebutuhan dengan tingkat di atas 0.",
            )
        weights = [v / total_w for v in raw]
        profile_label = "Preferensi Kustom Anda"
        profile_summary = "Peringkat disusun langsung sesuai tingkat kepentingan yang Anda atur sendiri."
    else:
        selected = profile_map[payload.profile]
        weights = selected["weights"]
        profile_label = selected["label"]
        profile_summary = selected["summary"]

    t0 = time.perf_counter()
    saw_res = calculate_saw(alternatives, weights)
    engine_ms = round((time.perf_counter() - t0) * 1000.0, 2)

    prov_filter = (
        payload.provider.strip()
        if payload.provider and payload.provider.strip().lower() != "all"
        else None
    )

    filtered = []
    for item in saw_res["rankings"]:
        if payload.max_budget is not None and float(item["c1_harga_bulanan"]) > payload.max_budget:
            continue
        if payload.min_speed is not None and float(item["c3_kecepatan"]) < payload.min_speed:
            continue
        if prov_filter is not None and str(item["provider"]).lower() != prov_filter.lower():
            continue
        filtered.append(item)

    recommendations = []
    for idx, item in enumerate(filtered, start=1):
        explain = _build_human_explanation(item)
        recommendations.append(
            {
                "position": idx,
                "kode": item["kode"],
                "nama_alternatif": item["nama_alternatif"],
                "provider": item["provider"],
                "harga_bulanan": float(item["c1_harga_bulanan"]),
                "area_skor": float(item["c2_area"]),
                "kecepatan_mbps": float(item["c3_kecepatan"]),
                "tv_skor": float(item["c4_tv_kabel"]),
                "biaya_registrasi": float(item["c5_biaya_registrasi"]),
                "match_percent": int(round(float(item["preference_score"]) * 100)),
                "headline_reason": explain["headline"],
                "reasons": explain["reasons"],
                "tradeoff_note": explain["tradeoff"],
            }
        )

    return {
        "profile": payload.profile,
        "profile_label": profile_label,
        "profile_summary": profile_summary,
        "total_evaluated": len(alternatives),
        "total_matched": len(recommendations),
        "providers": list_providers(),
        "recommendations": recommendations,
        "engine_ms": engine_ms,
    }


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
