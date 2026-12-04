"""Isi riwayat sintetis satu tahun (terkalibrasi angka 2025) untuk demonstrasi dasbor.

    python backend/history.py

Aman diulang: hanya baris sintetis (riwayat dan replay) yang diganti. Input petugas dan sensor tidak disentuh.
"""

import math
import random
from datetime import date, timedelta

from db import db_lock, get_conn, init_db
from logic import evaluate_alerts
from seed import seed_sites

MARK = "Data historis terkalibrasi 2025"
TODAY_PROGRESS = 0.6

# Nama rekaan, bukan orang asli.
OFFICERS = [
    "Bambang Sutrisno", "Siti Rahmawati", "Agus Prasetyo", "Dewi Lestari", "Hendra Wijaya", "Rina Kusuma",
    "Slamet Riyadi", "Nur Aini", "Joko Santoso", "Fitri Handayani", "Wahyu Hidayat", "Yuni Astuti",
]


def seed_year(days: int = 365) -> int:
    init_db()
    seed_sites()
    rng = random.Random(2025)
    today = date.today()
    tps3r = [f"TPS3R-{i:02d}" for i in range(1, 10)]
    tps = [f"TPS-KEL-{i:02d}" for i in range(1, 13)]
    categories = [("organik", 0.60), ("anorganik", 0.20), ("residu", 0.20)]
    weight = {sid: rng.uniform(0.75, 1.25) for sid in tps3r + tps}

    factors = []
    for back in range(days, -1, -1):
        d = today - timedelta(days=back)
        base = 1.03 if d.weekday() < 5 else 0.95
        if d.month in (12, 1, 2, 3):
            base += 0.03  # musim hujan
        factors.append((d, base + rng.uniform(-0.03, 0.03)))
    scale = 1623.95 / (sum(f for _, f in factors) / len(factors))

    rows = []
    for d, factor in factors:
        is_today = d == today
        share = TODAY_PROGRESS if is_today else 1.0
        iso = d.isoformat()
        ts = f"{iso}T{'08' if is_today else '16'}:00:00+00:00"
        tpa = factor * scale * share
        # Selisih besar sesekali agar halaman Pencocokan punya temuan.
        hulu = tpa * (0.88 if (today - d).days % 47 == 4 else 1 + rng.uniform(-0.02, 0.02))
        rows.append(("TPA-BENOWO", "jembatan_timbang", "residu", round(tpa * 1000, 2), iso, ts, "WB-TPA-01", None))
        for group, portion, source in ((tps3r, 0.65, "simulator"), (tps, 0.35, "manual")):
            total = sum(weight[s] for s in group)
            for n, sid in enumerate(group):
                kg = hulu * 1000 * portion * weight[sid] / total
                device = f"SS-{sid}" if source == "simulator" else None
                officer = OFFICERS[n % len(OFFICERS)] if source == "manual" else None
                for cat, prop in categories:
                    # 3 hari terakhir dipecah per muatan wajar (tampil di daftar setoran terbaru).
                    recent = (today - d).days < 3
                    parts = math.ceil(kg * prop / (2700 if source == "manual" else 4500)) if recent else 1
                    for part in range(parts):
                        at = f"{iso}T{(0 if is_today else 1) + part % 8:02d}:{(n * 7 + part * 11) % 60:02d}:00+00:00" if recent else ts
                        rows.append((sid, source, cat, round(kg * prop / parts, 2), iso, at, device, officer))

    rows.sort(key=lambda r: r[5])  # id mengikuti waktu
    with db_lock():
        conn = get_conn()
        try:
            conn.execute("DELETE FROM entries WHERE synthetic = 1")
            # Hari yang sudah punya data jembatan timbang asli tidak diberi angka TPA sintetis.
            real_days = {
                r[0]
                for r in conn.execute(
                    "SELECT DISTINCT sim_date FROM entries WHERE synthetic = 0 AND site_id = 'TPA-BENOWO' AND status IN ('valid', 'ditandai')"
                )
            }
            rows = [r for r in rows if not (r[0] == "TPA-BENOWO" and r[4] in real_days)]
            progress = 1 if today.isoformat() in real_days else TODAY_PROGRESS
            conn.executemany(
                "INSERT INTO entries(site_id, source, category, weight_kg, sim_date, created_at, status, reason, device_id, officer, synthetic) "
                "VALUES (?, ?, ?, ?, ?, ?, 'valid', ?, ?, ?, 1)",
                [r[:6] + (MARK,) + r[6:] for r in rows],
            )
            for n, name in enumerate(OFFICERS):
                conn.execute(
                    "INSERT OR IGNORE INTO officers(name, site_id, shift, since) VALUES (?, ?, ?, ?)",
                    (name, tps[n], "Pagi" if n % 2 == 0 else "Sore", (today - timedelta(days=days - n * 3)).isoformat()),
                )
            for key, value in (("sim_date", today.isoformat()), ("day_progress", str(progress))):
                conn.execute("UPDATE settings SET value = ? WHERE key = ?", (value, key))
            conn.execute("DELETE FROM alerts WHERE sim_date = ?", (today.isoformat(),))
            conn.commit()
        finally:
            conn.close()
    evaluate_alerts()  # agar daftar peringatan sesuai dengan status hari ini
    return len(rows)


if __name__ == "__main__":
    print(f"{seed_year()} baris riwayat dibuat.")
