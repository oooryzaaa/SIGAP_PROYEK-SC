import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import time
import http.cookiejar
import urllib.error
import urllib.request
from pathlib import Path

PROTO_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = PROTO_DIR / "backend"
SIM_SCRIPT = PROTO_DIR / "simulator" / "simulator.py"
BASE_URL = "http://127.0.0.1:8765"
OPENER = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))


def http_req(path: str, method: str = "GET", data=None, headers=None):
    url = BASE_URL + path
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with OPENER.open(req, timeout=10) as resp:
            return resp.status, resp.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8")


def urllib_status_without_cookie(path: str) -> int:
    try:
        with urllib.request.urlopen(BASE_URL + path, timeout=10) as resp:
            return resp.status
    except urllib.error.HTTPError as e:
        return e.code


def http_json(path: str, method: str = "GET", body=None, headers=None):
    hdrs = dict(headers or {})
    raw = None
    if body is not None:
        raw = json.dumps(body).encode("utf-8")
        hdrs["Content-Type"] = "application/json"
    code, text = http_req(path, method=method, data=raw, headers=hdrs)
    return code, json.loads(text) if text else None


def multipart_entry(site_id: str, category: str, weight_kg: float, with_photo: bool = True):
    boundary = "----SIGAPTestBoundary7MA4YWxkTrZu0gW"
    parts = []
    for k, v in [("site_id", site_id), ("category", category), ("weight_kg", str(weight_kg))]:
        parts.append(
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode("utf-8")
        )
    if with_photo:
        # 1x1 PNG minimal bytes
        png_bytes = (
            b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
            b"\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc```\x00\x00"
            b"\x00\x04\x00\x01\xf6\x178U\x00\x00\x00\x00IEND\xaeB`\x82"
        )
        parts.append(
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"photo\"; filename=\"bukti.png\"\r\n"
            f"Content-Type: image/png\r\n\r\n".encode("utf-8") + png_bytes + b"\r\n"
        )
    parts.append(f"--{boundary}--\r\n".encode("utf-8"))
    body = b"".join(parts)
    headers = {"Content-Type": f"multipart/form-data; boundary={boundary}"}
    code, text = http_req("/api/entries", method="POST", data=body, headers=headers)
    return code, json.loads(text)


def wait_replay_done():
    deadline = time.time() + 60.0
    while time.time() < deadline:
        code, st = http_json("/api/sim/status")
        assert code == 200
        if not st["running"]:
            return
        time.sleep(0.25)
    raise AssertionError("Replay tidak selesai dalam 60 detik")


# Dijalankan di proses terpisah: jalur pesan MQTT asli, jam dipalsukan, Telegram ditiru lokal.
PURE_MQTT = """
import json, os, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import db, logic, mqtt_client, seed

status = [500]
class Stub(BaseHTTPRequestHandler):
    def do_POST(self):
        self.rfile.read(int(self.headers["Content-Length"]))
        self.send_response(status[0]); self.end_headers()
    def log_message(self, *a): pass
srv = HTTPServer(("127.0.0.1", 0), Stub)
threading.Thread(target=srv.serve_forever, daemon=True).start()
os.environ.update(TELEGRAM_BOT_TOKEN="uji", TELEGRAM_CHAT_ID="1", TELEGRAM_API_URL=f"http://127.0.0.1:{srv.server_port}")

db.init_db(); seed.seed_sites()
def rits(n):
    for _ in range(n):
        mqtt_client._handle_message("sigap-kel7-its/tpa/TPA-BENOWO/weight", json.dumps(
            {"device_id": "WB-TPA-01", "site_id": "TPA-BENOWO", "weight_kg": 10000}).encode())
def alerts():
    conn = db.get_conn()
    try: return {r["level"]: r["sent"] for r in conn.execute("SELECT level, sent FROM alerts")}
    finally: conn.close()

logic.clock_progress = lambda: 0.1
rits(5); assert alerts() == {}, alerts()
logic.clock_progress = lambda: 0.5
rits(78); assert alerts() == {"WASPADA": 0}, alerts()   # 830 t, proyeksi 1.660; Telegram 500
status[0] = 200
rits(3); assert alerts() == {"WASPADA": 0, "KRITIS": 1}, alerts()   # 860 t, residu proyeksi 720
srv.shutdown()
"""


def main():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_sigap.db"
        env = os.environ.copy()
        env["SIGAP_NO_MQTT"] = "1"
        env["SIGAP_SIPSN_TOKEN"] = "token-uji-sipsn"
        env["SIGAP_DB"] = str(db_path)

        server_log = open(Path(tmpdir) / "uvicorn.log", "w", encoding="utf-8")
        server = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "app:app", "--host", "127.0.0.1", "--port", "8765"],
            cwd=str(BACKEND_DIR),
            env=env,
            stdout=server_log,
            stderr=subprocess.STDOUT,
            text=True,
        )

        try:
            # Tunggu server siap
            ready = False
            for _ in range(40):
                try:
                    c, _ = http_req("/")
                    if c == 200:
                        ready = True
                        break
                except Exception:
                    pass
                time.sleep(0.25)
            assert ready, "Server FastAPI gagal siap"

            # 1. GET / dan /pwa.html
            c, _ = http_req("/")
            assert c == 200, f"GET / status {c}"
            c, _ = http_req("/pwa.html")
            assert c == 200, f"GET /pwa.html status {c}"
            print("[OK] Frontend / dan /pwa.html = 200")

            # Auth: API tertutup tanpa sesi, daftar = petugas, admin lewat CLI
            for p in ("/api/summary", "/api/entries"):
                assert http_req(p)[0] == 401, f"{p} harus 401 tanpa login"
            c, res = http_json("/api/auth/register", method="POST", body={"name": "Uji Petugas", "email": "petugas@uji.id", "password": "rahasia-uji-1"})
            assert c == 200 and res["role"] == "petugas", (c, res)
            assert http_json("/api/auth/me")[0] == 200
            assert http_json("/api/sim/reset", method="POST")[0] == 403
            http_json("/api/auth/logout", method="POST")
            assert http_json("/api/auth/me")[0] == 401
            c, _ = http_json("/api/auth/login", method="POST", body={"email": "petugas@uji.id", "password": "salah-sandi"})
            assert c == 401
            env_admin = dict(env, SIGAP_PASSWORD="rahasia-uji-2")
            subprocess.run([sys.executable, str(PROTO_DIR / "scripts" / "create_user.py"), "Uji Admin", "admin@uji.id", "admin"], env=env_admin, check=True, capture_output=True)
            c, res = http_json("/api/auth/login", method="POST", body={"email": "admin@uji.id", "password": "rahasia-uji-2"})
            assert c == 200 and res["role"] == "admin", (c, res)
            print("[OK] Auth: 401 tanpa sesi, daftar, peran, logout, login admin")

            # 2. POST /api/entries tanpa foto -> 400; foto + 120 kg -> valid; 999999 kg -> ditolak
            c, res = multipart_entry("TPS-KEL-01", "organik", 120.0, with_photo=False)
            assert c == 400, f"Expected 400 without photo, got {c}"
            c, res = multipart_entry("TPS-KEL-01", "organik", 120.0, with_photo=True)
            assert c == 200 and res["status"] == "valid", f"Expected valid entry, got {c} {res}"
            c, res = multipart_entry("TPS-KEL-01", "residu", 999999.0, with_photo=True)
            assert c == 200 and res["status"] == "ditolak", f"Expected ditolak entry, got {c} {res}"
            print("[OK] Validasi POST /api/entries (tanpa foto 400, 120 kg valid, 999999 kg ditolak)")

            c, res = multipart_entry("TPA-BENOWO", "residu", 100.0)
            assert c == 400, f"Input manual ke TPA harus ditolak, got {c}"

            # 3. POST /api/ingest payload sensor -> muncul di /api/entries dengan source sensor
            c, res = http_json(
                "/api/ingest",
                method="POST",
                body={
                    "device_id": "SS-TPS3R-01",
                    "site_id": "TPS3R-01",
                    "category": "organik",
                    "weight_kg": 240.0,
                    "rssi": -55,
                    "buffered": 0,
                },
            )
            assert c == 200 and res["source"] == "sensor"
            _, entries_res = http_json("/api/entries?limit=20")
            assert any(e["source"] == "sensor" and e["site_id"] == "TPS3R-01" for e in entries_res["items"])
            print("[OK] POST /api/ingest sensor masuk ke /api/entries")

            # 4. Replay normal -> 0 alert
            http_json("/api/sim/replay", method="POST", body={"scenario": "normal", "speed": 20.0})
            wait_replay_done()
            _, alerts_norm = http_json("/api/alerts")
            assert len(alerts_norm["items"]) == 0, f"Expected 0 alerts on normal, got {alerts_norm['items']}"
            print("[OK] Replay normal -> 0 alert")

            # 5. Reset & Replay waspada -> hanya WASPADA
            http_json("/api/sim/reset", method="POST")
            http_json("/api/sim/replay", method="POST", body={"scenario": "waspada", "speed": 20.0})
            wait_replay_done()
            _, alerts_wasp = http_json("/api/alerts")
            _, replayed = http_json("/api/entries?limit=200")
            rejected = [e for e in replayed["items"] if e["source"] == "simulator" and e["status"] == "ditolak"]
            assert not rejected, f"Replay tidak boleh menghasilkan setoran ditolak: {rejected[:1]}"
            levels_w = {a["level"] for a in alerts_wasp["items"]}
            assert levels_w == {"WASPADA"}, f"Expected only WASPADA, got {levels_w}"
            print("[OK] Replay waspada -> hanya WASPADA")

            # 6. Reset & Replay kritis -> WASPADA dan KRITIS
            http_json("/api/sim/reset", method="POST")
            http_json("/api/sim/replay", method="POST", body={"scenario": "kritis", "speed": 20.0})
            wait_replay_done()
            _, alerts_krit = http_json("/api/alerts")
            levels_k = {a["level"] for a in alerts_krit["items"]}
            assert levels_k == {"WASPADA", "KRITIS"}, f"Expected WASPADA+KRITIS, got {levels_k}"
            assert all(a["sent"] == 0 for a in alerts_krit["items"]), "Tanpa token Telegram sent harus 0"
            print("[OK] Replay kritis -> WASPADA & KRITIS (sent=0 tanpa token)")

            # 7. observation_mode=1 + replay kritis -> alert dengan sent=0
            http_json("/api/settings", method="PUT", body={"observation_mode": 1})
            http_json("/api/sim/reset", method="POST")
            http_json("/api/sim/replay", method="POST", body={"scenario": "kritis", "speed": 20.0})
            wait_replay_done()
            _, alerts_obs = http_json("/api/alerts")
            assert len(alerts_obs["items"]) == 2
            assert all(a["sent"] == 0 and a["observation_mode"] == 1 for a in alerts_obs["items"])
            print("[OK] Mode pengamatan=1 -> alert tersimpan dengan sent=0")

            # 8. Rekonsiliasi & What-If
            _, recon = http_json("/api/reconciliation?days=31")
            assert recon["anomaly_count"] >= 1, f"Expected >=1 anomaly, got {recon}"
            _, wi = http_json("/api/whatif?pct=38.4")
            assert abs(wi["residu_ton"]) <= 5.0, f"Expected residu ~0, got {wi}"
            print(f"[OK] Rekonsiliasi (anomali={recon['anomaly_count']}) & What-If 38,4% (residu={wi['residu_ton']})")

            # 9. SIPSN export auth
            c_no = urllib_status_without_cookie("/api/sipsn/export")
            assert c_no == 401, f"Expected 401 without token, got {c_no}"
            c_ok, exp_data = http_json("/api/sipsn/export", headers={"X-API-Token": "token-uji-sipsn"})
            assert c_ok == 200 and exp_data["kabupaten_kota"] == "Kota Surabaya"
            print("[OK] /api/sipsn/export (401 tanpa token, 200 dengan token)")

            # 10. Simulator mode HTTP selama 1 siklus
            sim_proc = subprocess.run(
                [
                    sys.executable,
                    str(SIM_SCRIPT),
                    "--mode",
                    "http",
                    "--base-url",
                    BASE_URL,
                    "--interval",
                    "0.2",
                    "--max-cycles",
                    "1",
                ],
                capture_output=True,
                text=True,
                timeout=15,
            )
            assert sim_proc.returncode == 0, f"Simulator failed: {sim_proc.stderr}"
            _, entries_after_sim = http_json("/api/entries?limit=30")
            assert any(e["source"] == "simulator" for e in entries_after_sim["items"])
            print("[OK] Simulator --mode http menghasilkan entri simulator")

            # 11. Unggahan: bukan gambar 415, terlalu besar 413, nama foto profil acak
            def upload(path, content, fields=()):
                b = "----SIGAPUpload"
                body = b"".join(f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode() for k, v in fields)
                body += f"--{b}\r\nContent-Disposition: form-data; name=\"photo\"; filename=\"a.png\"\r\n\r\n".encode() + content + f"\r\n--{b}--\r\n".encode()
                code, text = http_req(path, method="POST", data=body, headers={"Content-Type": f"multipart/form-data; boundary={b}"})
                return code, json.loads(text)

            png = b"\x89PNG\r\n\x1a\n" + b"0" * 64
            fields = (("site_id", "TPS-KEL-01"), ("category", "organik"), ("weight_kg", "100"))
            assert upload("/api/entries", b"bukan gambar", fields)[0] == 415
            assert upload("/api/entries", png + b"0" * (8 * 1024 * 1024), fields)[0] == 413
            c, prof = upload("/api/profile/photo", png)
            assert c == 200 and "profile" not in prof["photo"] and len(Path(prof["photo"]).stem) == 32, prof
            (BACKEND_DIR / "uploads" / Path(prof["photo"]).name).unlink()
            print("[OK] Unggahan: 415, 413, nama foto profil acak")

            # 12. Petugas tercatat sebagai officer
            http_json("/api/auth/logout", method="POST")
            http_json("/api/auth/login", method="POST", body={"email": "petugas@uji.id", "password": "rahasia-uji-1"})
            c, res = upload("/api/entries", png, fields)
            assert c == 200 and res["officer"] == "Uji Petugas", res
            http_json("/api/auth/logout", method="POST")
            http_json("/api/auth/login", method="POST", body={"email": "admin@uji.id", "password": "rahasia-uji-2"})
            print("[OK] POST /api/entries petugas mengisi officer")

            # 13. Reset/replay tidak menghapus data asli; replay lalu reset beruntun tidak meninggalkan sisa
            def rows(where):
                conn = sqlite3.connect(db_path)
                try:
                    return conn.execute(f"SELECT COUNT(*), COALESCE(SUM(weight_kg), 0) FROM entries WHERE {where}").fetchone()
                finally:
                    conn.close()

            for source in ("jembatan_timbang", "simulator"):
                http_json("/api/ingest", method="POST", body={"site_id": "TPA-BENOWO", "source": source, "weight_kg": 8000})
            real_before = rows("synthetic = 0")
            http_json("/api/sim/replay", method="POST", body={"scenario": "kritis", "speed": 20.0})
            wait_replay_done()
            assert rows("synthetic = 0") == real_before, "Replay menghapus/menambah data asli"
            assert rows("synthetic = 1 AND site_id = 'TPA-BENOWO' AND sim_date = date('now', 'localtime')")[0] == 0
            http_json("/api/sim/replay", method="POST", body={"scenario": "normal", "speed": 0.25})
            time.sleep(0.5)
            assert http_json("/api/sim/reset", method="POST")[0] == 200
            time.sleep(1.0)
            assert rows("synthetic = 1")[0] == 0, "Sisa baris sintetis setelah reset"
            assert rows("synthetic = 0") == real_before, "Reset menghapus data asli"
            now = time.localtime()
            clock = (now.tm_hour * 3600 + now.tm_min * 60 + now.tm_sec) / 86400
            assert abs(http_json("/api/summary")[1]["day_progress"] - clock) < 0.01, "Progres harus mengikuti jam"
            print("[OK] Replay/reset hanya menyentuh data sintetis")

            # 14. Riwayat: aman diulang setelah replay, setoran wajar tetap valid
            def run_history():
                subprocess.run([sys.executable, str(BACKEND_DIR / "history.py")], env=env, check=True, capture_output=True)

            run_history()
            total = rows("1")
            http_json("/api/sim/replay", method="POST", body={"scenario": "waspada", "speed": 20.0})
            wait_replay_done()
            run_history()
            assert rows("1") == total, ("history.py menghitung ganda", total, rows("1"))
            for kg in (50.0, 120.0, 250.0):
                c, res = multipart_entry("TPS-KEL-02", "organik", kg)
                assert c == 200 and res["status"] == "valid", res
            print("[OK] history.py aman diulang; 50-250 kg valid")

            # 15. /api/insights sesuai kontrak
            c, ins = http_json("/api/insights")
            assert c == 200 and set(ins) == {"months", "sites", "officers", "capacity_ton", "compare", "categories30"}, ins.keys()
            assert set(ins["months"][0]) == {"month", "avg_ton", "total_ton", "days", "over_days"}
            assert set(ins["officers"][0]) == {"name", "shift", "site_name", "entries", "ton", "photo"}
            assert set(ins["compare"]) == {"last30_avg_ton", "prev30_avg_ton"} and len(ins["sites"]) == 5
            assert [x["category"] for x in ins["categories30"]] == ["organik", "anorganik", "residu"]
            print("[OK] /api/insights sesuai kontrak")

            # 16. Format angka Indonesia pada peringatan dan catatan what-if
            _, wi = http_json("/api/whatif?pct=10")
            assert re.search(r"\d\.\d{3},\d{2} ton/hari", wi["catatan"]), wi["catatan"]
            _, al = http_json("/api/alerts")
            assert all(re.search(r"\d\.\d{3},\d ton", a["message"]) for a in al["items"] if a["level"] == "WASPADA"), al
            print("[OK] Format angka Indonesia")

            # 17. F-05: persetujuan, bukti wajib, verifikasi admin, poin, audit log
            def report(proof=True):
                b = "----SIGAPReport"
                body = b"".join(
                    f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode()
                    for k, v in (("reporter_type", "rw"), ("reporter_name", "RW Uji"), ("kelurahan", "Kelurahan A"), ("sorted_kg", "25"))
                )
                if proof:
                    body += f"--{b}\r\nContent-Disposition: form-data; name=\"proof\"; filename=\"r.png\"\r\n\r\n".encode() + png + b"\r\n"
                code, text = http_req("/api/layanan/reports", method="POST", data=body + f"--{b}--\r\n".encode(), headers={"Content-Type": f"multipart/form-data; boundary={b}"})
                return code, json.loads(text)

            def login(email, password):
                http_json("/api/auth/logout", method="POST")
                assert http_json("/api/auth/login", method="POST", body={"email": email, "password": password})[0] == 200

            assert http_req("/layanan.html")[0] == 200
            assert urllib_status_without_cookie("/api/layanan/reports") == 401
            login("petugas@uji.id", "rahasia-uji-1")
            assert report(proof=False)[0] == 400
            assert report()[0] == 403, "Tanpa persetujuan harus ditolak"
            assert http_json("/api/layanan/consent", method="POST")[1]["agreed"]
            c, rep = report()
            assert c == 200 and rep["status"] == "menunggu", rep
            assert http_json(f"/api/layanan/reports/{rep['id']}/verify", method="POST", body={"status": "disetujui"})[0] == 403
            assert http_req("/api/layanan/audit")[0] == 403
            login("admin@uji.id", "rahasia-uji-2")
            assert http_json(f"/api/layanan/reports/{rep['id']}/verify", method="POST", body={"status": "disetujui"})[0] == 200
            _, rk = http_json("/api/layanan/rekap")
            assert rk["mockup"] and rk["kpi"] and rk["poin"][0]["poin"] == 25, rk["poin"]
            actions = {a["action"] for a in http_json("/api/layanan/audit")[1]["items"]}
            assert {"kirim laporan", "laporan disetujui", "setuju pemrosesan data", "ubah pengaturan"} <= actions, actions
            for item in http_json("/api/layanan/reports")[1]["items"]:
                (BACKEND_DIR / "uploads" / Path(item["proof_path"]).name).unlink(missing_ok=True)
            print("[OK] F-05 laporan kepatuhan, persetujuan, audit log; rekap mockup")

            # 18. MQTT murni dari DB kosong + status Telegram yang jujur
            pure = dict(env, SIGAP_DB=str(Path(tmpdir) / "mqtt.db"))
            subprocess.run([sys.executable, "-c", PURE_MQTT], cwd=str(BACKEND_DIR), env=pure, check=True, timeout=300)
            print("[OK] MQTT murni dari DB kosong: alarm muncul; sent=1 hanya bila Telegram menerima")

            print("\nALL CHECKS PASSED")
        finally:
            server.terminate()
            try:
                server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server.kill()
            server_log.close()


if __name__ == "__main__":
    main()
