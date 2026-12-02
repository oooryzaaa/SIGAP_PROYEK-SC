import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

PROTO_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = PROTO_DIR / "backend"
SIM_SCRIPT = PROTO_DIR / "simulator" / "simulator.py"
BASE_URL = "http://127.0.0.1:8765"


def http_req(path: str, method: str = "GET", data=None, headers=None):
    url = BASE_URL + path
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, resp.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8")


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


def main():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_sigap.db"
        env = os.environ.copy()
        env["SIGAP_NO_MQTT"] = "1"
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
                    c, _ = http_req("/api/summary")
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

            # 2. POST /api/entries tanpa foto -> 400; foto + 120 kg -> valid; 999999 kg -> ditolak
            c, res = multipart_entry("TPS-KEL-01", "organik", 120.0, with_photo=False)
            assert c == 400, f"Expected 400 without photo, got {c}"
            c, res = multipart_entry("TPS-KEL-01", "organik", 120.0, with_photo=True)
            assert c == 200 and res["status"] == "valid", f"Expected valid entry, got {c} {res}"
            c, res = multipart_entry("TPS-KEL-01", "residu", 999999.0, with_photo=True)
            assert c == 200 and res["status"] == "ditolak", f"Expected ditolak entry, got {c} {res}"
            print("[OK] Validasi POST /api/entries (tanpa foto 400, 120 kg valid, 999999 kg ditolak)")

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
            assert all(a["sent"] == 1 for a in alerts_krit["items"]), "Expected sent=1 when observation_mode=0"
            print("[OK] Replay kritis -> WASPADA & KRITIS (sent=1)")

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
            c_no, _ = http_req("/api/sipsn/export")
            assert c_no == 401, f"Expected 401 without token, got {c_no}"
            c_ok, exp_data = http_json("/api/sipsn/export", headers={"X-API-Token": "demo-sipsn-token"})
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
