from db import db_lock, get_conn

SITES = [
    ("TPS3R-01", "TPS3R 01 (Wokwi Smart Scale)", "TPS3R", "Kelurahan 1", "otomatis"),
    ("TPS3R-02", "TPS3R 02", "TPS3R", "Kelurahan 2", "otomatis"),
    ("TPS3R-03", "TPS3R 03", "TPS3R", "Kelurahan 3", "otomatis"),
    ("TPS3R-04", "TPS3R 04", "TPS3R", "Kelurahan 4", "otomatis"),
    ("TPS3R-05", "TPS3R 05", "TPS3R", "Kelurahan 5", "otomatis"),
    ("TPS3R-06", "TPS3R 06", "TPS3R", "Kelurahan 6", "otomatis"),
    ("TPS3R-07", "TPS3R 07", "TPS3R", "Kelurahan 7", "otomatis"),
    ("TPS3R-08", "TPS3R 08", "TPS3R", "Kelurahan 8", "otomatis"),
    ("TPS3R-09", "TPS3R 09", "TPS3R", "Kelurahan 9", "otomatis"),
    ("TPS-KEL-01", "TPS Klaster A", "TPS", "Kelurahan A", "manual"),
    ("TPS-KEL-02", "TPS Klaster B", "TPS", "Kelurahan B", "manual"),
    ("TPS-KEL-03", "TPS Klaster C", "TPS", "Kelurahan C", "manual"),
    ("TPS-KEL-04", "TPS Klaster D", "TPS", "Kelurahan D", "manual"),
    ("TPS-KEL-05", "TPS Klaster E", "TPS", "Kelurahan E", "manual"),
    ("TPS-KEL-06", "TPS Klaster F", "TPS", "Kelurahan F", "manual"),
    ("TPS-KEL-07", "TPS Klaster G", "TPS", "Kelurahan G", "manual"),
    ("TPS-KEL-08", "TPS Klaster H", "TPS", "Kelurahan H", "manual"),
    ("TPS-KEL-09", "TPS Klaster I", "TPS", "Kelurahan I", "manual"),
    ("TPS-KEL-10", "TPS Klaster J", "TPS", "Kelurahan J", "manual"),
    ("TPS-KEL-11", "TPS Klaster K", "TPS", "Kelurahan K", "manual"),
    ("TPS-KEL-12", "TPS Klaster L", "TPS", "Kelurahan L", "manual"),
    ("TPA-BENOWO", "Jembatan Timbang TPA Benowo", "TPA", "Romokalisari", "jembatan_timbang"),
]


def seed_sites() -> None:
    with db_lock():
        conn = get_conn()
        try:
            for row in SITES:
                conn.execute(
                    """
                    INSERT OR IGNORE INTO sites(id, name, type, kelurahan, mode)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    row,
                )
            for i in range(1, 10):
                site_id = f"TPS3R-{i:02d}"
                device_id = f"SS-{site_id}"
                conn.execute(
                    """
                    INSERT OR IGNORE INTO devices(device_id, site_id, last_seen, rssi, buffered)
                    VALUES (?, ?, NULL, NULL, 0)
                    """,
                    (device_id, site_id),
                )
            conn.commit()
        finally:
            conn.close()
