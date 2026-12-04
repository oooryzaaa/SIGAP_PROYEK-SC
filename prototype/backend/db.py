import os
import sqlite3
import threading
from datetime import date
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

_DB_LOCK = threading.Lock()


def get_db_path() -> Path:
    env_path = os.environ.get("SIGAP_DB")
    if env_path:
        p = Path(env_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        return p
    return BASE_DIR / "sigap.db"


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(str(get_db_path()), check_same_thread=False, timeout=30.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


def db_lock() -> threading.Lock:
    return _DB_LOCK


def init_db() -> None:
    today_iso = date.today().isoformat()
    default_settings = {
        "capacity_ton": "1000",
        "kritis_residu_ton": "700",
        "observation_mode": "0",
        "recon_tolerance_pct": "5",
        "sim_date": today_iso,
        "day_progress": "0",
    }
    with _DB_LOCK:
        conn = get_conn()
        try:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS sites (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    type TEXT NOT NULL CHECK(type IN ('TPS3R', 'TPS', 'TPA')),
                    kelurahan TEXT NOT NULL,
                    mode TEXT NOT NULL CHECK(mode IN ('otomatis', 'manual', 'jembatan_timbang'))
                );

                CREATE TABLE IF NOT EXISTS entries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    site_id TEXT NOT NULL,
                    source TEXT NOT NULL CHECK(source IN ('sensor', 'simulator', 'manual', 'jembatan_timbang')),
                    category TEXT NOT NULL CHECK(category IN ('organik', 'anorganik', 'residu')),
                    weight_kg REAL NOT NULL,
                    sim_date TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    photo_path TEXT,
                    status TEXT NOT NULL CHECK(status IN ('valid', 'ditandai', 'ditolak')),
                    reason TEXT,
                    device_id TEXT,
                    FOREIGN KEY (site_id) REFERENCES sites(id)
                );

                CREATE INDEX IF NOT EXISTS idx_entries_sim_date ON entries(sim_date);
                CREATE INDEX IF NOT EXISTS idx_entries_site_date ON entries(site_id, sim_date);

                CREATE TABLE IF NOT EXISTS devices (
                    device_id TEXT PRIMARY KEY,
                    site_id TEXT NOT NULL,
                    last_seen TEXT,
                    rssi INTEGER,
                    buffered INTEGER DEFAULT 0,
                    FOREIGN KEY (site_id) REFERENCES sites(id)
                );

                CREATE TABLE IF NOT EXISTS alerts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sim_date TEXT NOT NULL,
                    level TEXT NOT NULL CHECK(level IN ('WASPADA', 'KRITIS')),
                    message TEXT NOT NULL,
                    projection_ton REAL NOT NULL,
                    residu_ton REAL NOT NULL,
                    sent INTEGER NOT NULL DEFAULT 0,
                    observation_mode INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL CHECK(role IN ('admin', 'petugas')),
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS sessions (
                    token_hash TEXT PRIMARY KEY,
                    user_id INTEGER NOT NULL,
                    expires_at INTEGER NOT NULL,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                );
                """
            )
            for stmt in (
                "ALTER TABLE sites ADD COLUMN lat REAL",
                "ALTER TABLE sites ADD COLUMN lng REAL",
                "ALTER TABLE entries ADD COLUMN officer TEXT",
                "ALTER TABLE entries ADD COLUMN synthetic INTEGER NOT NULL DEFAULT 0",
                "ALTER TABLE users ADD COLUMN photo TEXT",
            ):
                try:
                    conn.execute(stmt)
                except sqlite3.OperationalError:
                    pass  # kolom sudah ada
            # Baris riwayat dari versi lama belum punya penanda sintetis.
            conn.execute("UPDATE entries SET synthetic = 1 WHERE synthetic = 0 AND reason = 'Data historis terkalibrasi 2025'")
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS officers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    site_id TEXT,
                    shift TEXT,
                    since TEXT
                )
                """
            )
            for k, v in default_settings.items():
                conn.execute(
                    "INSERT OR IGNORE INTO settings(key, value) VALUES (?, ?)",
                    (k, v),
                )
            conn.commit()
        finally:
            conn.close()
