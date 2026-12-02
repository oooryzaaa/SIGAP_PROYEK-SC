import logging
import os
import random
import threading
import time
import uuid
from contextlib import asynccontextmanager
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, File, Form, Header, HTTPException, UploadFile
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from db import UPLOAD_DIR, db_lock, get_conn, init_db
from logic import (
    compute_what_if,
    daily_series,
    evaluate_alerts,
    get_reconciliation,
    get_settings_dict,
    get_summary,
    now_iso,
    record_entry,
)
from mqtt_client import start_mqtt, stop_mqtt
from seed import seed_sites

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("sigap.app")

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"

_sim_lock = threading.Lock()
_sim_stop = threading.Event()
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
    seed_sites()
    start_mqtt()
    yield
    _sim_stop.set()
    stop_mqtt()


app = FastAPI(title="SIGAP Sampah PoC API", lifespan=lifespan)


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


def _clear_synthetic_data(conn) -> None:
    # Pertahankan entri sensor asli (misalnya dari Wokwi) dan bersihkan data sintetis/simulasi lama
    conn.execute("DELETE FROM entries WHERE source != 'sensor'")
    conn.execute("DELETE FROM alerts")
    today_iso = date.today().isoformat()
    conn.execute("UPDATE settings SET value = ? WHERE key = 'sim_date'", (today_iso,))
    conn.execute("UPDATE settings SET value = '0' WHERE key = 'day_progress'")


def _run_replay_worker(scenario: str, speed: float) -> None:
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
        with _sim_lock:
            _sim_state.update(
                {"running": True, "scenario": scenario, "phase": "persiapan", "step": 0, "total_steps": 40}
            )

        with db_lock():
            conn = get_conn()
            try:
                _clear_synthetic_data(conn)
                conn.commit()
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
            if _sim_stop.is_set():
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
                            created_at, photo_path, status, reason, device_id
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        rows_to_insert,
                    )
                    conn.commit()
                finally:
                    conn.close()

            with _sim_lock:
                _sim_state.update({"phase": f"replay_riwayat ({d_iso})", "step": step_idx})

            time.sleep(min(0.6, 2.0 / spd))

        # Fase hari berjalan (10 langkah bertahap, total ~60s / speed)
        today_steps = 10
        per_step_tpa_kg = (target_tpa_ton * 1000.0) / today_steps
        per_step_hulu_kg = per_step_tpa_kg * 0.99  # hulu ~ TPA untuk hari ini

        for step in range(1, today_steps + 1):
            if _sim_stop.is_set():
                return

            progress = round(step / today_steps, 2)
            # Pecah per rit (~8.000 kg/rit) agar masih lolos validasi rit TPA <= 15.000 kg
            rit_count = max(1, round(per_step_tpa_kg / 8000.0))
            rit_kg = round(per_step_tpa_kg / rit_count, 2)
            for _ in range(rit_count):
                record_entry("TPA-BENOWO", "jembatan_timbang", "residu", rit_kg, device_id="WB-TPA-01", sim_date_override=today_iso)

            # Sebar hulu ke 9 TPS3R dan sebagian TPS
            cat_props = [("organik", 0.60), ("anorganik", 0.20), ("residu", 0.20)]
            tps3r_each = (per_step_hulu_kg * 0.65) / len(tps3r_ids)
            for sid in tps3r_ids:
                # 1 entri per TPS3R per langkah agar tidak membanjiri DB
                cat, _ = cat_props[(step + int(sid[-2:])) % 3]
                record_entry(sid, "simulator", cat, round(tps3r_each, 2), device_id=f"SS-{sid}", sim_date_override=today_iso)

            tps_subset = tps_ids[(step - 1) % len(tps_ids) : ((step - 1) % len(tps_ids)) + 3] or tps_ids[:3]
            tps_each = (per_step_hulu_kg * 0.35) / len(tps_subset)
            for sid in tps_subset:
                cat, _ = cat_props[step % 3]
                record_entry(sid, "simulator", cat, round(tps_each, 2), sim_date_override=today_iso)

            with db_lock():
                conn = get_conn()
                try:
                    conn.execute(
                        "UPDATE settings SET value = ? WHERE key = 'day_progress'",
                        (str(progress),),
                    )
                    conn.commit()
                finally:
                    conn.close()

            evaluate_alerts()

            with _sim_lock:
                _sim_state.update({"phase": f"hari_ini ({int(progress*100)}%)", "step": 30 + step})

            time.sleep(min(6.0, 6.0 / spd))

    finally:
        with _sim_lock:
            _sim_state.update({"running": False, "phase": "selesai"})


@app.get("/api/summary")
def api_summary():
    return get_summary()


@app.get("/api/daily")
def api_daily(days: int = 30):
    return {"days": days, "items": daily_series(days)}


@app.get("/api/entries")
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


@app.get("/api/sites")
def api_sites():
    with db_lock():
        conn = get_conn()
        try:
            rows = conn.execute("SELECT * FROM sites ORDER BY type, id").fetchall()
            return {"items": [dict(r) for r in rows]}
        finally:
            conn.close()


@app.get("/api/alerts")
def api_alerts():
    with db_lock():
        conn = get_conn()
        try:
            rows = conn.execute("SELECT * FROM alerts ORDER BY id DESC LIMIT 100").fetchall()
            return {"items": [dict(r) for r in rows]}
        finally:
            conn.close()


@app.get("/api/devices")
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


@app.get("/api/reconciliation")
def api_reconciliation(days: int = 30):
    return get_reconciliation(days)


@app.get("/api/whatif")
def api_whatif(pct: float = 0.0):
    return compute_what_if(pct)


@app.get("/api/settings")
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
def api_put_settings(body: SettingsUpdate):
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
):
    if photo is None or not photo.filename:
        raise HTTPException(status_code=400, detail="Foto bukti wajib diunggah.")

    content = await photo.read()
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="Foto bukti wajib berisi gambar yang valid.")

    cat = category.lower().strip()
    if cat not in ("organik", "anorganik", "residu"):
        raise HTTPException(status_code=400, detail="Kategori harus organik, anorganik, atau residu.")

    ext = Path(photo.filename).suffix or ".jpg"
    fname = f"{uuid.uuid4().hex}{ext}"
    fpath = UPLOAD_DIR / fname
    fpath.write_bytes(content)

    # Pastikan progress minimal 1.0 bila diinput manual di luar replay agar metrik tetap terhitung
    with db_lock():
        conn = get_conn()
        try:
            s = get_settings_dict(conn)
            if float(s.get("day_progress", 0)) == 0.0:
                conn.execute("UPDATE settings SET value = '1' WHERE key = 'day_progress'")
                conn.commit()
        finally:
            conn.close()

    entry = record_entry(
        site_id=site_id,
        source="manual",
        category=cat,
        weight_kg=weight_kg,
        photo_path=f"/uploads/{fname}",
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
    global _sim_thread
    _sim_stop.set()
    if _sim_thread is not None and _sim_thread.is_alive():
        _sim_thread.join(timeout=3.0)
    _sim_thread = None


@app.post("/api/sim/replay")
def api_sim_replay(req: ReplayRequest):
    global _sim_thread
    scenario = req.scenario.lower().strip()
    if scenario not in ("normal", "waspada", "kritis"):
        raise HTTPException(status_code=400, detail="Skenario harus normal, waspada, atau kritis.")

    _stop_active_replay()
    _sim_stop.clear()

    t = threading.Thread(
        target=_run_replay_worker,
        args=(scenario, req.speed),
        daemon=True,
        name="sigap-replay",
    )
    _sim_thread = t
    t.start()
    return {"started": True, "scenario": scenario, "speed": req.speed}


@app.post("/api/sim/reset")
def api_sim_reset():
    _stop_active_replay()
    with db_lock():
        conn = get_conn()
        try:
            _clear_synthetic_data(conn)
            conn.commit()
        finally:
            conn.close()
    with _sim_lock:
        _sim_state.update({"running": False, "scenario": None, "phase": "reset", "step": 0, "total_steps": 0})
    return {"reset": True}


@app.get("/api/sim/status")
def api_sim_status():
    with _sim_lock:
        return dict(_sim_state)


@app.get("/api/sipsn/export")
def api_sipsn_export(
    date: Optional[str] = None,
    x_api_token: Optional[str] = Header(None, alias="X-API-Token"),
):
    if x_api_token != "demo-sipsn-token":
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
