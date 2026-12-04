import logging
import math
import os
import random
import secrets
import threading
import uuid
from contextlib import asynccontextmanager
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import Cookie, Depends, FastAPI, File, Form, Header, HTTPException, UploadFile
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from auth import require_admin, require_user, router as auth_router, user_from_token
from db import UPLOAD_DIR, db_lock, get_conn, init_db
from layanan import audit, image_ext as _image_ext, init_layanan, router as layanan_router
from logic import (
    HARD_LIMIT_KG,
    compute_what_if,
    daily_series,
    evaluate_alerts,
    get_reconciliation,
    get_settings_dict,
    get_summary,
    has_real_entries,
    now_iso,
    record_entry,
)
from mqtt_client import start_mqtt, stop_mqtt
from seed import seed_sites

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("sigap.app")

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"

_sim_lock = threading.Lock()
_sim_control = threading.Lock()  # start/stop replay tidak boleh berjalan bersamaan
_sim_stop = threading.Event()  # diganti baru untuk tiap replay
_sim_thread: Optional[threading.Thread] = None
_sim_state: Dict[str, Any] = {
    "running": False,
    "scenario": None,
    "phase": "idle",
    "step": 0,
    "total_steps": 0,
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    init_layanan()
    seed_sites()
    start_mqtt()
    yield
    with _sim_control:
        _stop_active_replay()
    stop_mqtt()


app = FastAPI(title="SIGAP Sampah API", lifespan=lifespan)
app.include_router(auth_router)
app.include_router(layanan_router)

LOGGED_IN = [Depends(require_user)]
ADMIN_ONLY = [Depends(require_admin)]


class SettingsUpdate(BaseModel):
    kritis_residu_ton: Optional[float] = None
    observation_mode: Optional[int] = None
    recon_tolerance_pct: Optional[float] = None


class IngestPayload(BaseModel):
    device_id: Optional[str] = None
    site_id: str
    source: Optional[str] = None
    category: str = "residu"
    weight_kg: float
    rssi: Optional[int] = None
    buffered: Optional[int] = 0


class ReplayRequest(BaseModel):
    scenario: str = "waspada"
    speed: float = 1.0


def _clear_synthetic_data(conn, since: str = "") -> None:
    """Hapus hanya baris sintetis. Data jembatan timbang, ingest, dan petugas asli tetap."""
    today_iso = date.today().isoformat()
    conn.execute("DELETE FROM entries WHERE synthetic = 1 AND sim_date >= ?", (since,))
    # Peringatan dihitung ulang oleh pemanggil lewat evaluate_alerts(). Peringatan hari lampau
    # yang didukung data jembatan timbang asli tidak dihapus.
    conn.execute(
        "DELETE FROM alerts WHERE sim_date >= ? OR sim_date NOT IN "
        "(SELECT sim_date FROM entries WHERE synthetic = 0 AND site_id = 'TPA-BENOWO')",
        (today_iso,),
    )
    conn.execute("UPDATE settings SET value = ? WHERE key = 'sim_date'", (today_iso,))
    # Tanpa data TPA sintetis, progres hari kembali mengikuti jam (lihat get_settings_dict).
    conn.execute("UPDATE settings SET value = '0' WHERE key = 'day_progress'")


def _split_kg(total_kg: float, site_type: str) -> List[float]:
    """Pecah muatan agar tiap penimbangan tidak melewati batas wajar titiknya."""
    count = max(1, math.ceil(total_kg / (HARD_LIMIT_KG[site_type] * 0.9)))
    return [round(total_kg / count, 2)] * count


def _run_replay_worker(scenario: str, speed: float, stop: threading.Event) -> None:
    rng = random.Random(20261203)
    spd = max(0.25, min(float(speed), 50.0))
    today = date.today()
    today_iso = today.isoformat()

    tpa_targets = {
        "normal": 1560.0,
        "waspada": 1680.0,
        "kritis": 1790.0,
    }
    target_tpa_ton = tpa_targets.get(scenario, 1680.0)

    tps3r_ids = [f"TPS3R-{i:02d}" for i in range(1, 10)]
    tps_ids = [f"TPS-KEL-{i:02d}" for i in range(1, 13)]

    try:
        with db_lock():
            conn = get_conn()
            try:
                # Replay hanya mengganti 30 hari terakhir; riwayat yang lebih lama tetap.
                _clear_synthetic_data(conn, (today - timedelta(days=30)).isoformat())
                conn.commit()
                # Tanggal yang sudah punya data jembatan timbang asli tidak ditambah angka sintetis.
                real_tpa_days = {
                    r[0]
                    for r in conn.execute(
                        "SELECT DISTINCT sim_date FROM entries WHERE synthetic = 0 AND site_id = 'TPA-BENOWO' AND status IN ('valid', 'ditandai')"
                    )
                }
            finally:
                conn.close()

        # Bangkitkan 30 hari riwayat (H-30 sampai H-1) secara deterministik dan bertahap
        # Rata-rata target ~1.623,95 ton/hari: hari kerja +3%, akhir pekan -5%, hari -10 dan -20 hujan +6%
        raw_factors = []
        for idx in range(30):
            d = today - timedelta(days=30 - idx)
            wd = d.weekday()
            base = 1.03 if wd < 5 else 0.95
            if idx in (10, 20):
                base += 0.06
            noise = rng.uniform(-0.02, 0.02)
            raw_factors.append((d, base + noise))

        mean_factor = sum(f for _, f in raw_factors) / len(raw_factors)
        scale_to_official = 1623.95 / mean_factor

        for step_idx, (d, factor) in enumerate(raw_factors, start=1):
            if stop.is_set():
                return

            d_iso = d.isoformat()
            tpa_ton = round(factor * scale_to_official, 2)
            # Anomali rekonsiliasi tepat pada hari ke-(today - 4 hari): hulu 12% di bawah TPA
            days_ago = (today - d).days
            if days_ago == 4:
                hulu_ton = round(tpa_ton * 0.88, 2)
            else:
                hulu_ton = round(tpa_ton * (1.0 + rng.uniform(-0.02, 0.02)), 2)

            ts = f"{d_iso}T16:00:00+00:00"
            rows_to_insert = []
            # TPA Benowo agregat harian
            if d_iso not in real_tpa_days:
                rows_to_insert.append(
                    ("TPA-BENOWO", "jembatan_timbang", "residu", round(tpa_ton * 1000.0, 2), d_iso, ts, None, "valid", "Data historis terkalibrasi 2025", "WB-TPA-01")
                )
            # Sebar hulu: 60% organik (mencakup sisa makanan 55,5%), 20% anorganik, 20% residu
            hulu_kg = hulu_ton * 1000.0
            tps3r_share = hulu_kg * 0.65
            tps_share = hulu_kg * 0.35

            cat_weights = [("organik", 0.60), ("anorganik", 0.20), ("residu", 0.20)]
            for sid in tps3r_ids:
                site_kg = tps3r_share / len(tps3r_ids)
                for cat, prop in cat_weights:
                    rows_to_insert.append(
                        (sid, "simulator", cat, round(site_kg * prop, 2), d_iso, ts, None, "valid", "Data historis terkalibrasi 2025", f"SS-{sid}")
                    )
            for sid in tps_ids:
                site_kg = tps_share / len(tps_ids)
                for cat, prop in cat_weights:
                    rows_to_insert.append(
                        (sid, "simulator", cat, round(site_kg * prop, 2), d_iso, ts, None, "valid", "Data historis terkalibrasi 2025", None)
                    )

            with db_lock():
                conn = get_conn()
                try:
                    conn.executemany(
                        """
                        INSERT INTO entries(
                            site_id, source, category, weight_kg, sim_date,
                            created_at, photo_path, status, reason, device_id, synthetic
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
                        """,
                        rows_to_insert,
                    )
                    conn.commit()
                finally:
                    conn.close()

            with _sim_lock:
                _sim_state.update({"phase": f"replay_riwayat ({d_iso})", "step": step_idx})

            stop.wait(min(0.6, 2.0 / spd))

        # Fase hari berjalan (10 langkah bertahap, total ~60s / speed)
        today_steps = 10
        per_step_tpa_kg = (target_tpa_ton * 1000.0) / today_steps
        per_step_hulu_kg = per_step_tpa_kg * 0.99  # hulu ~ TPA untuk hari ini

        for step in range(1, today_steps + 1):
            if stop.is_set():
                return

            progress = round(step / today_steps, 2)
            # Pecah per rit (~8.000 kg/rit) agar masih lolos validasi rit TPA <= 15.000 kg
            rit_count = max(1, round(per_step_tpa_kg / 8000.0))
            rit_kg = round(per_step_tpa_kg / rit_count, 2)
            with db_lock():
                conn = get_conn()
                try:
                    real_tpa_today = has_real_entries(conn, today_iso, tpa_only=True)
                finally:
                    conn.close()
            if not real_tpa_today:
                for _ in range(rit_count):
                    record_entry("TPA-BENOWO", "jembatan_timbang", "residu", rit_kg, device_id="WB-TPA-01", sim_date_override=today_iso, synthetic=True)

            # Sebar hulu ke 9 TPS3R dan sebagian TPS
            cat_props = [("organik", 0.60), ("anorganik", 0.20), ("residu", 0.20)]
            tps3r_each = (per_step_hulu_kg * 0.65) / len(tps3r_ids)
            for sid in tps3r_ids:
                # 1 entri per TPS3R per langkah agar tidak membanjiri DB
                cat, _ = cat_props[(step + int(sid[-2:])) % 3]
                for part in _split_kg(tps3r_each, "TPS3R"):
                    record_entry(sid, "simulator", cat, part, device_id=f"SS-{sid}", sim_date_override=today_iso, synthetic=True)

            tps_subset = tps_ids[(step - 1) % len(tps_ids) : ((step - 1) % len(tps_ids)) + 3] or tps_ids[:3]
            tps_each = (per_step_hulu_kg * 0.35) / len(tps_subset)
            for sid in tps_subset:
                cat, _ = cat_props[step % 3]
                for part in _split_kg(tps_each, "TPS"):
                    record_entry(sid, "simulator", cat, part, sim_date_override=today_iso, synthetic=True)

            with db_lock():
                conn = get_conn()
                try:
                    conn.execute(
                        "UPDATE settings SET value = ? WHERE key = 'day_progress'",
                        ("1" if real_tpa_today else str(progress),),
                    )
                    conn.commit()
                finally:
                    conn.close()

            evaluate_alerts()

            with _sim_lock:
                _sim_state.update({"phase": f"hari_ini ({int(progress*100)}%)", "step": 30 + step})

            stop.wait(min(6.0, 6.0 / spd))

    finally:
        with _sim_lock:
            _sim_state.update({"running": False, "phase": "selesai"})


@app.get("/api/summary", dependencies=LOGGED_IN)
def api_summary():
    return get_summary()


@app.get("/api/daily", dependencies=LOGGED_IN)
def api_daily(days: int = 30):
    return {"days": days, "items": daily_series(days)}


@app.get("/api/insights", dependencies=LOGGED_IN)
def api_insights():
    """Ringkasan 12 bulan, titik teraktif, kategori, dan petugas untuk dasbor."""
    ok = "e.status IN ('valid', 'ditandai')"
    with db_lock():
        conn = get_conn()
        try:
            def query(sql, *args):
                return [dict(r) for r in conn.execute(sql, args).fetchall()]

            settings = get_settings_dict(conn)
            capacity = float(settings.get("capacity_ton", 1000))
            today = date.fromisoformat(settings["sim_date"])
            today_iso = today.isoformat()
            ago = lambda days: (today - timedelta(days=days)).isoformat()
            # Hari yang belum selesai tidak ikut rata-rata.
            last_day = today_iso if float(settings.get("day_progress", 0)) >= 1 else ago(1)
            tpa_daily = (
                "SELECT e.sim_date AS day, SUM(e.weight_kg) / 1000.0 AS ton FROM entries e"
                f" WHERE e.site_id = 'TPA-BENOWO' AND {ok} AND e.sim_date >= ? AND e.sim_date <= ? GROUP BY e.sim_date"
            )

            months = query(
                "SELECT substr(day, 1, 7) AS month, ROUND(AVG(ton), 2) AS avg_ton, ROUND(SUM(ton), 2) AS total_ton,"
                f" COUNT(*) AS days, SUM(ton > ?) AS over_days FROM ({tpa_daily}) GROUP BY month ORDER BY month DESC LIMIT 12",
                capacity, ago(365), last_day,
            )[::-1]

            def average(start, end):
                row = conn.execute(f"SELECT AVG(ton) FROM ({tpa_daily})", (start, end)).fetchone()
                return round(row[0] or 0.0, 2)

            compare = {"last30_avg_ton": average(ago(30), ago(1)), "prev30_avg_ton": average(ago(60), ago(31))}
            sites = query(
                "SELECT s.name, ROUND(SUM(e.weight_kg) / 1000.0, 2) AS ton FROM entries e JOIN sites s ON s.id = e.site_id"
                f" WHERE s.type != 'TPA' AND {ok} AND e.sim_date > ? AND e.sim_date <= ? GROUP BY s.id ORDER BY ton DESC LIMIT 5",
                ago(30), today_iso,
            )
            by_category = {
                r["category"]: r["ton"]
                for r in query(
                    "SELECT e.category, ROUND(SUM(e.weight_kg) / 1000.0, 2) AS ton FROM entries e JOIN sites s ON s.id = e.site_id"
                    f" WHERE s.type != 'TPA' AND {ok} AND e.sim_date > ? AND e.sim_date <= ? GROUP BY e.category",
                    ago(30), today_iso,
                )
            }
            officers = query(
                "SELECT o.name, o.shift, s.name AS site_name, COUNT(e.id) AS entries,"
                " ROUND(COALESCE(SUM(e.weight_kg), 0) / 1000.0, 2) AS ton"
                " FROM officers o LEFT JOIN sites s ON s.id = o.site_id"
                f" LEFT JOIN entries e ON e.officer = o.name AND e.sim_date > ? AND e.sim_date <= ? AND {ok}"
                " GROUP BY o.id ORDER BY ton DESC",
                ago(30), today_iso,
            )
            # Foto petugas: akun dengan nama yang sama (tanpa membedakan huruf besar/kecil).
            photos = {
                r["name"].strip().casefold(): r["photo"]
                for r in query("SELECT name, photo FROM users WHERE photo IS NOT NULL ORDER BY id DESC")
            }
            for officer in officers:
                officer["photo"] = _photo_url(photos.get(officer["name"].strip().casefold()))
            return {
                "months": months,
                "sites": sites,
                "officers": officers,
                "capacity_ton": capacity,
                "compare": compare,
                "categories30": [
                    {"category": c, "ton": by_category.get(c, 0.0)} for c in ("organik", "anorganik", "residu")
                ],
            }
        finally:
            conn.close()


PROFILE_MAX_BYTES = 2 * 1024 * 1024
ENTRY_PHOTO_MAX_BYTES = 8 * 1024 * 1024


def _photo_url(filename: Optional[str]) -> Optional[str]:
    return f"/uploads/{filename}" if filename and (UPLOAD_DIR / filename).exists() else None


def _stored_photo(user_id: int) -> Optional[str]:
    with db_lock():
        conn = get_conn()
        try:
            row = conn.execute("SELECT photo FROM users WHERE id = ?", (user_id,)).fetchone()
            return row["photo"] if row else None
        finally:
            conn.close()


@app.get("/api/profile")
def api_profile(user: dict = Depends(require_user)):
    return {"photo": _photo_url(_stored_photo(user["id"]))}


@app.post("/api/profile/photo")
async def api_profile_photo(photo: UploadFile = File(...), user: dict = Depends(require_user)):
    content = await photo.read(PROFILE_MAX_BYTES + 1)
    if len(content) > PROFILE_MAX_BYTES:
        raise HTTPException(413, "Foto maksimal 2 MB.")
    ext = _image_ext(content)
    if ext not in ("jpg", "png", "webp"):
        raise HTTPException(415, "Gunakan foto JPG, PNG, atau WebP.")
    # Nama acak: foto di /uploads tidak boleh bisa ditebak dari nomor akun.
    filename = f"{secrets.token_hex(16)}.{ext}"
    (UPLOAD_DIR / filename).write_bytes(content)
    old = _stored_photo(user["id"])
    with db_lock():
        conn = get_conn()
        try:
            conn.execute("UPDATE users SET photo = ? WHERE id = ?", (filename, user["id"]))
            conn.commit()
        finally:
            conn.close()
    if old:
        (UPLOAD_DIR / old).unlink(missing_ok=True)
    return {"photo": _photo_url(filename)}


@app.get("/api/entries", dependencies=LOGGED_IN)
def api_entries(limit: int = 50):
    with db_lock():
        conn = get_conn()
        try:
            rows = conn.execute(
                """
                SELECT e.*, s.name AS site_name, s.type AS site_type
                FROM entries e JOIN sites s ON e.site_id = s.id
                ORDER BY e.id DESC
                LIMIT ?
                """,
                (max(1, min(limit, 500)),),
            ).fetchall()
            return {"items": [dict(r) for r in rows]}
        finally:
            conn.close()


@app.get("/api/sites", dependencies=LOGGED_IN)
def api_sites():
    with db_lock():
        conn = get_conn()
        try:
            rows = conn.execute("SELECT * FROM sites ORDER BY type, id").fetchall()
            return {"items": [dict(r) for r in rows]}
        finally:
            conn.close()


@app.get("/api/alerts", dependencies=LOGGED_IN)
def api_alerts():
    with db_lock():
        conn = get_conn()
        try:
            rows = conn.execute("SELECT * FROM alerts ORDER BY id DESC LIMIT 100").fetchall()
            return {"items": [dict(r) for r in rows]}
        finally:
            conn.close()


@app.get("/api/devices", dependencies=LOGGED_IN)
def api_devices():
    now = datetime.now(timezone.utc)
    with db_lock():
        conn = get_conn()
        try:
            rows = conn.execute(
                """
                SELECT d.*, s.name AS site_name
                FROM devices d JOIN sites s ON d.site_id = s.id
                ORDER BY d.device_id
                """
            ).fetchall()
            items = []
            for r in rows:
                d = dict(r)
                online = False
                if d["last_seen"]:
                    try:
                        seen_dt = datetime.fromisoformat(d["last_seen"])
                        online = (now - seen_dt).total_seconds() < 45.0
                    except ValueError:
                        online = False
                d["online"] = online
                d["is_wokwi"] = d["site_id"] == "TPS3R-01"
                items.append(d)
            return {"items": items}
        finally:
            conn.close()


@app.get("/api/reconciliation", dependencies=LOGGED_IN)
def api_reconciliation(days: int = 30):
    return get_reconciliation(days)


@app.get("/api/whatif", dependencies=LOGGED_IN)
def api_whatif(pct: float = 0.0):
    return compute_what_if(pct)


@app.get("/api/settings", dependencies=LOGGED_IN)
def api_get_settings():
    with db_lock():
        conn = get_conn()
        try:
            s = get_settings_dict(conn)
            return {
                "capacity_ton": float(s.get("capacity_ton", 1000)),
                "kritis_residu_ton": float(s.get("kritis_residu_ton", 700)),
                "observation_mode": int(float(s.get("observation_mode", 0))),
                "recon_tolerance_pct": float(s.get("recon_tolerance_pct", 5)),
                "sim_date": s.get("sim_date"),
                "day_progress": float(s.get("day_progress", 0)),
            }
        finally:
            conn.close()


@app.put("/api/settings")
def api_put_settings(body: SettingsUpdate, user: dict = Depends(require_admin)):
    with db_lock():
        conn = get_conn()
        try:
            if body.kritis_residu_ton is not None:
                conn.execute(
                    "UPDATE settings SET value = ? WHERE key = 'kritis_residu_ton'",
                    (str(body.kritis_residu_ton),),
                )
            if body.observation_mode is not None:
                conn.execute(
                    "UPDATE settings SET value = ? WHERE key = 'observation_mode'",
                    (str(1 if body.observation_mode else 0),),
                )
            if body.recon_tolerance_pct is not None:
                conn.execute(
                    "UPDATE settings SET value = ? WHERE key = 'recon_tolerance_pct'",
                    (str(body.recon_tolerance_pct),),
                )
            changed = ", ".join(f"{k}={v}" for k, v in body.__dict__.items() if v is not None)
            audit(conn, user["name"], "ubah pengaturan", changed)
            conn.commit()
        finally:
            conn.close()
    return api_get_settings()


@app.post("/api/entries")
async def api_create_entry(
    site_id: str = Form(...),
    category: str = Form(...),
    weight_kg: float = Form(...),
    photo: Optional[UploadFile] = File(None),
    user: dict = Depends(require_user),
):
    if photo is None or not photo.filename:
        raise HTTPException(status_code=400, detail="Foto bukti wajib diunggah.")

    content = await photo.read(ENTRY_PHOTO_MAX_BYTES + 1)
    if len(content) > ENTRY_PHOTO_MAX_BYTES:
        raise HTTPException(status_code=413, detail="Foto bukti maksimal 8 MB.")
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="Foto bukti wajib berisi gambar yang valid.")

    cat = category.lower().strip()
    if cat not in ("organik", "anorganik", "residu"):
        raise HTTPException(status_code=400, detail="Kategori harus organik, anorganik, atau residu.")

    with db_lock():
        conn = get_conn()
        try:
            site = conn.execute("SELECT type FROM sites WHERE id = ?", (site_id,)).fetchone()
        finally:
            conn.close()
    if site and site["type"] == "TPA":
        raise HTTPException(status_code=400, detail="Input manual hanya untuk TPS dan TPS3R.")

    ext = _image_ext(content)
    if ext is None:
        raise HTTPException(status_code=415, detail="Foto harus berformat JPG, PNG, WEBP, atau HEIC.")
    fname = f"{uuid.uuid4().hex}.{ext}"
    fpath = UPLOAD_DIR / fname
    fpath.write_bytes(content)

    entry = record_entry(
        site_id=site_id,
        source="manual",
        category=cat,
        weight_kg=weight_kg,
        photo_path=f"/uploads/{fname}",
        officer=user["name"] if user["role"] == "petugas" else None,
    )
    evaluate_alerts()
    return entry


@app.post("/api/ingest")
def api_ingest(payload: IngestPayload):
    cat = payload.category.lower().strip()
    if cat not in ("organik", "anorganik", "residu"):
        raise HTTPException(status_code=400, detail="Kategori harus organik, anorganik, atau residu.")

    source = payload.source or ("jembatan_timbang" if payload.site_id == "TPA-BENOWO" else "sensor")
    if source not in ("sensor", "simulator", "manual", "jembatan_timbang"):
        source = "sensor"

    if payload.device_id:
        with db_lock():
            conn = get_conn()
            try:
                site = conn.execute("SELECT id FROM sites WHERE id = ?", (payload.site_id,)).fetchone()
                if site:
                    conn.execute(
                        """
                        INSERT INTO devices(device_id, site_id, last_seen, rssi, buffered)
                        VALUES (?, ?, ?, ?, ?)
                        ON CONFLICT(device_id) DO UPDATE SET
                            site_id = excluded.site_id,
                            last_seen = excluded.last_seen,
                            rssi = COALESCE(excluded.rssi, devices.rssi),
                            buffered = excluded.buffered
                        """,
                        (payload.device_id, payload.site_id, now_iso(), payload.rssi, payload.buffered or 0),
                    )
                    conn.commit()
            finally:
                conn.close()

    entry = record_entry(
        site_id=payload.site_id,
        source=source,
        category=cat,
        weight_kg=payload.weight_kg,
        device_id=payload.device_id,
    )
    evaluate_alerts()
    return entry


def _stop_active_replay() -> None:
    """Hentikan replay dan tunggu sampai thread benar-benar selesai. Panggil di bawah _sim_control."""
    global _sim_thread
    _sim_stop.set()
    if _sim_thread is not None:
        _sim_thread.join()
    _sim_thread = None


@app.post("/api/sim/replay", dependencies=ADMIN_ONLY)
def api_sim_replay(req: ReplayRequest):
    global _sim_thread, _sim_stop
    scenario = req.scenario.lower().strip()
    if scenario not in ("normal", "waspada", "kritis"):
        raise HTTPException(status_code=400, detail="Skenario harus normal, waspada, atau kritis.")

    with _sim_control:
        _stop_active_replay()
        _sim_stop = threading.Event()
        with _sim_lock:
            _sim_state.update(
                {"running": True, "scenario": scenario, "phase": "persiapan", "step": 0, "total_steps": 40}
            )
        _sim_thread = threading.Thread(
            target=_run_replay_worker,
            args=(scenario, req.speed, _sim_stop),
            daemon=True,
            name="sigap-replay",
        )
        _sim_thread.start()
    return {"started": True, "scenario": scenario, "speed": req.speed}


@app.post("/api/sim/reset", dependencies=ADMIN_ONLY)
def api_sim_reset():
    with _sim_control:
        _stop_active_replay()
        with db_lock():
            conn = get_conn()
            try:
                _clear_synthetic_data(conn)
                conn.commit()
            finally:
                conn.close()
        evaluate_alerts()  # peringatan dari data asli hari ini muncul kembali
        with _sim_lock:
            _sim_state.update({"running": False, "scenario": None, "phase": "reset", "step": 0, "total_steps": 0})
    return {"reset": True}


@app.get("/api/sim/status", dependencies=LOGGED_IN)
def api_sim_status():
    with _sim_lock:
        return dict(_sim_state)


@app.get("/api/sipsn/export")
def api_sipsn_export(
    date: Optional[str] = None,
    x_api_token: Optional[str] = Header(None, alias="X-API-Token"),
    sigap_session: Optional[str] = Cookie(None),
):
    user = user_from_token(sigap_session)
    is_admin = bool(user and user["role"] == "admin")
    # Sistem eksternal memakai token; admin yang sudah masuk tidak perlu token.
    expected = os.environ.get("SIGAP_SIPSN_TOKEN", "")
    if not is_admin and (not expected or x_api_token != expected):
        raise HTTPException(status_code=401, detail="Token otorisasi X-API-Token tidak valid.")

    with db_lock():
        conn = get_conn()
        try:
            s = get_settings_dict(conn)
            target_date = date or s["sim_date"]
            row = conn.execute(
                """
                SELECT
                    SUM(CASE WHEN s.type = 'TPA' THEN e.weight_kg ELSE 0 END) / 1000.0 AS masuk_tpa_ton,
                    SUM(CASE WHEN s.type IN ('TPS3R', 'TPS') THEN e.weight_kg ELSE 0 END) / 1000.0 AS terkelola_hulu_ton,
                    SUM(CASE WHEN e.category = 'organik' THEN e.weight_kg ELSE 0 END) / 1000.0 AS organik_ton,
                    SUM(CASE WHEN e.category = 'anorganik' THEN e.weight_kg ELSE 0 END) / 1000.0 AS anorganik_ton,
                    SUM(CASE WHEN e.category = 'residu' THEN e.weight_kg ELSE 0 END) / 1000.0 AS residu_ton
                FROM entries e JOIN sites s ON e.site_id = s.id
                WHERE e.sim_date = ? AND e.status IN ('valid', 'ditandai')
                """,
                (target_date,),
            ).fetchone()
            return {
                "format": "SIPSN-KLHK-Interoperabilitas-Tiruan-v1",
                "kabupaten_kota": "Kota Surabaya",
                "tanggal": target_date,
                "catatan": "Data sintetis prototipe SIGAP Sampah (endpoint ekspor tiruan N-05)",
                "tonase_masuk_tpa_ton": round(float(row["masuk_tpa_ton"] or 0.0), 2),
                "tonase_hulu_tercatat_ton": round(float(row["terkelola_hulu_ton"] or 0.0), 2),
                "rincian_kategori_ton": {
                    "organik": round(float(row["organik_ton"] or 0.0), 2),
                    "anorganik": round(float(row["anorganik_ton"] or 0.0), 2),
                    "residu": round(float(row["residu_ton"] or 0.0), 2),
                },
            }
        finally:
            conn.close()


if UPLOAD_DIR.exists():
    app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")

if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
