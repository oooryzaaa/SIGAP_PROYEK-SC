import math
import sqlite3
from datetime import date, datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

from db import db_lock, get_conn
from notifier import send_telegram_alert

HARD_LIMIT_KG = {
    "TPS3R": 5000.0,
    "TPS": 3000.0,
    "TPA": 15000.0,
}


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def fmt_id(value: float, digits: int = 1) -> str:
    """Angka format Indonesia: 1.623,9."""
    return f"{value:,.{digits}f}".translate(str.maketrans(",.", ".,"))


def clock_progress() -> float:
    """Bagian hari yang sudah berlalu menurut jam lokal server."""
    t = datetime.now()
    return (t.hour * 3600 + t.minute * 60 + t.second) / 86400.0


def get_settings_dict(conn: sqlite3.Connection) -> Dict[str, str]:
    """sim_date selalu hari ini. day_progress mengikuti jam, kecuali hari ini berisi data
    TPA sintetis (replay atau riwayat demo): saat itu progres tersimpan yang dipakai."""
    rows = conn.execute("SELECT key, value FROM settings").fetchall()
    settings = {r["key"]: r["value"] for r in rows}
    settings["sim_date"] = date.today().isoformat()
    simulated = conn.execute(
        "SELECT 1 FROM entries WHERE sim_date = ? AND synthetic = 1 AND site_id = 'TPA-BENOWO' LIMIT 1",
        (settings["sim_date"],),
    ).fetchone()
    if not simulated:
        settings["day_progress"] = str(clock_progress())
    return settings


def get_setting_float(settings: Dict[str, str], key: str, default: float) -> float:
    try:
        return float(settings.get(key, default))
    except (TypeError, ValueError):
        return default


def validate_entry(
    conn: sqlite3.Connection, site_id: str, weight_kg: float
) -> Tuple[str, str]:
    site = conn.execute("SELECT id, type FROM sites WHERE id = ?", (site_id,)).fetchone()
    if not site:
        return "ditolak", f"Titik lokasi '{site_id}' tidak terdaftar."

    if weight_kg <= 0:
        return "ditolak", "Bobot harus lebih besar dari 0 kg."

    site_type = site["type"]
    limit = HARD_LIMIT_KG.get(site_type, 5000.0)
    if weight_kg > limit:
        return (
            "ditolak",
            f"Bobot {fmt_id(weight_kg)} kg melebihi batas wajar {site_type} ({fmt_id(limit, 0)} kg per penimbangan).",
        )

    hist_rows = conn.execute(
        """
        SELECT weight_kg FROM entries
        WHERE site_id = ? AND status IN ('valid', 'ditandai') AND synthetic = 0
        ORDER BY id DESC LIMIT 100
        """,
        (site_id,),
    ).fetchall()
    if len(hist_rows) >= 10:
        vals = [float(r["weight_kg"]) for r in hist_rows]
        mean = sum(vals) / len(vals)
        var = sum((x - mean) ** 2 for x in vals) / len(vals)
        std = math.sqrt(var)
        if std > 0.01:
            z = abs(weight_kg - mean) / std
            if z > 3.0:
                return (
                    "ditandai",
                    f"Bobot {fmt_id(weight_kg)} kg menyimpang dari riwayat titik (z-score {fmt_id(z, 2)} > 3,0).",
                )

    return "valid", "Tervalidasi otomatis dalam rentang wajar."


def record_entry(
    site_id: str,
    source: str,
    category: str,
    weight_kg: float,
    photo_path: Optional[str] = None,
    device_id: Optional[str] = None,
    sim_date_override: Optional[str] = None,
    officer: Optional[str] = None,
    synthetic: bool = False,
) -> Dict[str, Any]:
    with db_lock():
        conn = get_conn()
        try:
            settings = get_settings_dict(conn)
            sim_date = sim_date_override or settings["sim_date"]
            status, reason = validate_entry(conn, site_id, weight_kg)
            created_at = now_iso()
            cur = conn.execute(
                """
                INSERT INTO entries(
                    site_id, source, category, weight_kg, sim_date,
                    created_at, photo_path, status, reason, device_id, officer, synthetic
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    site_id,
                    source,
                    category,
                    round(float(weight_kg), 2),
                    sim_date,
                    created_at,
                    photo_path,
                    status,
                    reason,
                    device_id,
                    officer,
                    int(synthetic),
                ),
            )
            entry_id = cur.lastrowid
            conn.commit()
            row = conn.execute(
                """
                SELECT e.*, s.name AS site_name, s.type AS site_type
                FROM entries e JOIN sites s ON e.site_id = s.id
                WHERE e.id = ?
                """,
                (entry_id,),
            ).fetchone()
            return dict(row)
        finally:
            conn.close()


def has_real_entries(conn: sqlite3.Connection, day: str, tpa_only: bool = False) -> bool:
    """Ada data asli (bukan simulasi) yang terhitung pada tanggal itu."""
    sql = (
        "SELECT 1 FROM entries e JOIN sites s ON s.id = e.site_id"
        " WHERE e.synthetic = 0 AND e.status IN ('valid', 'ditandai') AND e.sim_date = ?"
    )
    if tpa_only:
        sql += " AND s.type = 'TPA'"
    return conn.execute(sql + " LIMIT 1", (day,)).fetchone() is not None


def daily_series(days: int = 30) -> List[Dict[str, Any]]:
    with db_lock():
        conn = get_conn()
        try:
            settings = get_settings_dict(conn)
            cap = get_setting_float(settings, "capacity_ton", 1000.0)
            sim_date = settings["sim_date"]

            rows = conn.execute(
                """
                SELECT
                    e.sim_date,
                    SUM(CASE WHEN s.type = 'TPA' THEN e.weight_kg ELSE 0 END) / 1000.0 AS tpa_ton,
                    SUM(CASE WHEN s.type IN ('TPS3R', 'TPS') THEN e.weight_kg ELSE 0 END) / 1000.0 AS hulu_ton,
                    SUM(CASE WHEN s.type IN ('TPS3R', 'TPS') AND e.category = 'organik' THEN e.weight_kg ELSE 0 END) / 1000.0 AS organik_ton,
                    SUM(CASE WHEN s.type IN ('TPS3R', 'TPS') AND e.category = 'anorganik' THEN e.weight_kg ELSE 0 END) / 1000.0 AS anorganik_ton,
                    SUM(CASE WHEN s.type IN ('TPS3R', 'TPS') AND e.category = 'residu' THEN e.weight_kg ELSE 0 END) / 1000.0 AS residu_hulu_ton
                FROM entries e
                JOIN sites s ON e.site_id = s.id
                WHERE e.status IN ('valid', 'ditandai') AND e.sim_date <= ?
                GROUP BY e.sim_date
                ORDER BY e.sim_date DESC
                LIMIT ?
                """,
                (sim_date, days),
            ).fetchall()

            result = []
            for r in reversed(rows):
                tpa = round(float(r["tpa_ton"] or 0.0), 2)
                hulu = round(float(r["hulu_ton"] or 0.0), 2)
                residu_tpa = round(max(0.0, tpa - cap), 2)
                result.append(
                    {
                        "sim_date": r["sim_date"],
                        "tpa_ton": tpa,
                        "hulu_ton": hulu,
                        "residu_ton": residu_tpa,
                        "organik_ton": round(float(r["organik_ton"] or 0.0), 2),
                        "anorganik_ton": round(float(r["anorganik_ton"] or 0.0), 2),
                        "residu_hulu_ton": round(float(r["residu_hulu_ton"] or 0.0), 2),
                    }
                )
            return result
        finally:
            conn.close()


def _compute_summary_unlocked(conn: sqlite3.Connection) -> Dict[str, Any]:
    settings = get_settings_dict(conn)
    cap = get_setting_float(settings, "capacity_ton", 1000.0)
    kritis_thresh = get_setting_float(settings, "kritis_residu_ton", 700.0)
    day_progress = get_setting_float(settings, "day_progress", 0.0)
    obs_mode = int(get_setting_float(settings, "observation_mode", 0))
    sim_date = settings["sim_date"]

    today_row = conn.execute(
        """
        SELECT
            SUM(CASE WHEN s.type = 'TPA' THEN e.weight_kg ELSE 0 END) / 1000.0 AS tpa_ton,
            SUM(CASE WHEN s.type IN ('TPS3R', 'TPS') THEN e.weight_kg ELSE 0 END) / 1000.0 AS hulu_ton
        FROM entries e
        JOIN sites s ON e.site_id = s.id
        WHERE e.sim_date = ? AND e.status IN ('valid', 'ditandai')
        """,
        (sim_date,),
    ).fetchone()

    masuk_hari_ini = round(float((today_row["tpa_ton"] if today_row else 0.0) or 0.0), 2)
    hulu_hari_ini = round(float((today_row["hulu_ton"] if today_row else 0.0) or 0.0), 2)

    hist_rows = conn.execute(
        """
        SELECT SUM(e.weight_kg) / 1000.0 AS tpa_ton
        FROM entries e
        JOIN sites s ON e.site_id = s.id
        WHERE e.sim_date < ? AND s.type = 'TPA' AND e.status IN ('valid', 'ditandai')
        GROUP BY e.sim_date
        ORDER BY e.sim_date DESC
        LIMIT 30
        """,
        (sim_date,),
    ).fetchall()

    if hist_rows:
        rata2_30 = round(
            sum(float(r["tpa_ton"] or 0.0) for r in hist_rows) / len(hist_rows), 2
        )
    else:
        rata2_30 = 1623.95

    # Sebelum seperempat hari ekstrapolasi belum layak. Tonase yang sudah melewati
    # rata-rata tetap dihitung apa adanya karena itu batas bawah proyeksi.
    if masuk_hari_ini > 0 and (day_progress >= 0.25 or masuk_hari_ini > rata2_30):
        divisor = min(day_progress, 1.0) if day_progress >= 0.25 else 1.0
        proyeksi = round(masuk_hari_ini / divisor, 2)
        residu_proyeksi = round(max(0.0, proyeksi - cap), 2)
        collecting = False
    else:
        proyeksi = None
        residu_proyeksi = None
        collecting = True

    status = "NORMAL"
    if proyeksi is not None:
        if residu_proyeksi > kritis_thresh:
            status = "KRITIS"
        elif proyeksi > rata2_30:
            status = "WASPADA"

    return {
        "sim_date": sim_date,
        "day_progress": round(day_progress, 3),
        "masuk_hari_ini": masuk_hari_ini,
        "hulu_hari_ini": hulu_hari_ini,
        "proyeksi": proyeksi,
        "proyeksi_label": "mengumpulkan data" if collecting else f"{fmt_id(proyeksi, 2)} ton",
        "rata2_30": rata2_30,
        "residu_proyeksi": residu_proyeksi,
        "residu_hari_ini": round(max(0.0, masuk_hari_ini - cap), 2),
        "kapasitas": cap,
        "kritis_residu_ton": kritis_thresh,
        "observation_mode": obs_mode,
        "status": status,
        "history_days": len(hist_rows),
    }


def get_summary() -> Dict[str, Any]:
    with db_lock():
        conn = get_conn()
        try:
            return _compute_summary_unlocked(conn)
        finally:
            conn.close()


def evaluate_alerts() -> List[Dict[str, Any]]:
    created_alerts: List[Dict[str, Any]] = []
    to_notify: List[Tuple[int, str, str]] = []

    with db_lock():
        conn = get_conn()
        try:
            summary = _compute_summary_unlocked(conn)
            proyeksi = summary["proyeksi"]
            if proyeksi is None:
                return []

            sim_date = summary["sim_date"]
            rata2_30 = summary["rata2_30"]
            residu_proyeksi = summary["residu_proyeksi"]
            kritis_thresh = summary["kritis_residu_ton"]
            obs_mode = summary["observation_mode"]

            existing_levels = {
                r["level"]
                for r in conn.execute(
                    "SELECT level FROM alerts WHERE sim_date = ?", (sim_date,)
                ).fetchall()
            }

            candidates: List[Tuple[str, str]] = []
            if proyeksi > rata2_30 and "WASPADA" not in existing_levels:
                candidates.append(
                    (
                        "WASPADA",
                        f"Proyeksi tonase masuk TPA Benowo hari ini ({fmt_id(proyeksi)} ton) melampaui rata-rata 30 hari ({fmt_id(rata2_30)} ton).",
                    )
                )
            if residu_proyeksi > kritis_thresh and "KRITIS" not in existing_levels:
                candidates.append(
                    (
                        "KRITIS",
                        f"Proyeksi residu tertimbun TPA Benowo ({fmt_id(residu_proyeksi)} ton/hari) melampaui ambang KRITIS DLH ({fmt_id(kritis_thresh)} ton/hari). Perlu mitigasi penumpukan landfill.",
                    )
                )

            ts = now_iso()
            for level, msg in candidates:
                cur = conn.execute(
                    """
                    INSERT INTO alerts(
                        sim_date, level, message, projection_ton, residu_ton,
                        sent, observation_mode, created_at
                    ) VALUES (?, ?, ?, ?, ?, 0, ?, ?)
                    """,
                    (sim_date, level, msg, proyeksi, residu_proyeksi, obs_mode, ts),
                )
                alert_id = cur.lastrowid
                if obs_mode == 0:
                    to_notify.append((alert_id, level, msg))
                created_alerts.append(
                    {
                        "id": alert_id,
                        "sim_date": sim_date,
                        "level": level,
                        "message": msg,
                        "projection_ton": proyeksi,
                        "residu_ton": residu_proyeksi,
                        "sent": 0,
                        "observation_mode": obs_mode,
                        "created_at": ts,
                    }
                )
            conn.commit()
        finally:
            conn.close()

    # Kirim Telegram di luar lock DB. sent=1 hanya bila Telegram benar-benar menerima.
    for alert_id, level, msg in to_notify:
        if not send_telegram_alert(level, msg):
            continue
        with db_lock():
            conn = get_conn()
            try:
                conn.execute("UPDATE alerts SET sent = 1 WHERE id = ?", (alert_id,))
                conn.commit()
            finally:
                conn.close()
        for a in created_alerts:
            if a["id"] == alert_id:
                a["sent"] = 1

    return created_alerts


def get_reconciliation(days: int = 30) -> Dict[str, Any]:
    with db_lock():
        conn = get_conn()
        try:
            settings = get_settings_dict(conn)
            tol_pct = get_setting_float(settings, "recon_tolerance_pct", 5.0)
            sim_date = settings["sim_date"]
            rows = conn.execute(
                """
                SELECT
                    e.sim_date,
                    SUM(CASE WHEN s.type IN ('TPS3R', 'TPS') THEN e.weight_kg ELSE 0 END) / 1000.0 AS hulu_ton,
                    SUM(CASE WHEN s.type = 'TPA' THEN e.weight_kg ELSE 0 END) / 1000.0 AS tpa_ton
                FROM entries e
                JOIN sites s ON e.site_id = s.id
                WHERE e.status IN ('valid', 'ditandai') AND e.sim_date <= ?
                GROUP BY e.sim_date
                ORDER BY e.sim_date DESC
                LIMIT ?
                """,
                (sim_date, days),
            ).fetchall()

            items = []
            anomaly_count = 0
            for r in reversed(rows):
                hulu = round(float(r["hulu_ton"] or 0.0), 2)
                tpa = round(float(r["tpa_ton"] or 0.0), 2)
                diff = round(hulu - tpa, 2)
                diff_pct = round((abs(diff) / tpa * 100.0) if tpa > 0 else 0.0, 2)
                anomaly = diff_pct > tol_pct and tpa > 0
                if anomaly:
                    anomaly_count += 1
                items.append(
                    {
                        "sim_date": r["sim_date"],
                        "hulu_ton": hulu,
                        "tpa_ton": tpa,
                        "selisih_ton": diff,
                        "selisih_pct": diff_pct,
                        "anomali": anomaly,
                    }
                )
            return {
                "tolerance_pct": tol_pct,
                "anomaly_count": anomaly_count,
                "items": items,
            }
        finally:
            conn.close()


def compute_what_if(pct: float) -> Dict[str, Any]:
    pct_clamped = max(0.0, min(100.0, float(pct)))
    summary = get_summary()
    baseline_masuk = summary["rata2_30"] or 1623.95
    cap = summary["kapasitas"] or 1000.0

    masuk = round(baseline_masuk * (1.0 - pct_clamped / 100.0), 2)
    residu = round(max(0.0, masuk - cap), 2)

    return {
        "pengurangan_pct": round(pct_clamped, 2),
        "baseline_masuk_ton": baseline_masuk,
        "kapasitas_ton": cap,
        "masuk_ton": masuk,
        "residu_ton": residu,
        "catatan": (
            f"Simulasi ilustratif dari basis {fmt_id(baseline_masuk, 2)} ton/hari. Target Perwali 64/2018 (35,29%, "
            f"terhadap timbulan) bila diterapkan langsung menyisakan residu "
            f"{fmt_id(max(0.0, baseline_masuk * (1.0 - 0.3529) - cap))} ton/hari; pengurangan "
            f"{fmt_id(max(0.0, 1.0 - cap / baseline_masuk) * 100)}% menurunkan tonase masuk ke {fmt_id(cap, 0)} ton."
        ),
        "referensi": [
            {
                "label": "Target Perwali 64/2018 (35,29%)",
                "pct": 35.29,
                "masuk_ton": round(baseline_masuk * (1.0 - 0.3529), 2),
                "residu_ton": round(max(0.0, baseline_masuk * (1.0 - 0.3529) - cap), 2),
            },
            {
                "label": "Titik Impas Kapasitas Gasifikasi (38,4%)",
                "pct": 38.4,
                "masuk_ton": round(baseline_masuk * (1.0 - 0.384), 2),
                "residu_ton": round(max(0.0, baseline_masuk * (1.0 - 0.384) - cap), 2),
            },
        ],
    }
