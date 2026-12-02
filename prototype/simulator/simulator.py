import argparse
import json
import os
import random
import time
import urllib.request

import paho.mqtt.client as mqtt

TPS3R_SIM_SITES = [f"TPS3R-{i:02d}" for i in range(2, 10)]
CATEGORIES = [("organik", 0.60), ("anorganik", 0.20), ("residu", 0.20)]


def pick_category(rng: random.Random) -> str:
    r = rng.random()
    acc = 0.0
    for cat, prob in CATEGORIES:
        acc += prob
        if r <= acc:
            return cat
    return "residu"


def post_http(base_url: str, payload: dict) -> None:
    url = base_url.rstrip("/") + "/api/ingest"
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=5) as resp:
        resp.read()


def main() -> None:
    parser = argparse.ArgumentParser(description="Simulator IoT & Jembatan Timbang SIGAP Sampah")
    parser.add_argument("--mode", choices=["mqtt", "http"], default="mqtt", help="Mode kirim data")
    parser.add_argument("--base-url", default="http://127.0.0.1:8000", help="URL backend untuk mode http")
    parser.add_argument("--interval", type=float, default=3.0, help="Interval kirim dalam detik")
    parser.add_argument("--mqtt-host", default=os.environ.get("MQTT_HOST", "broker.hivemq.com"))
    parser.add_argument("--mqtt-port", type=int, default=int(os.environ.get("MQTT_PORT", "1883")))
    parser.add_argument("--max-cycles", type=int, default=0, help="0 = berjalan terus, >0 = berhenti setelah N siklus")
    args = parser.parse_args()

    rng = random.Random()
    mqtt_client = None

    if args.mode == "mqtt":
        mqtt_client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"sigap-sim-{rng.randint(1000,9999)}")
        mqtt_client.connect(args.mqtt_host, args.mqtt_port, keepalive=60)
        mqtt_client.loop_start()
        print(f"[SIMULATOR] Mode MQTT terhubung ke {args.mqtt_host}:{args.mqtt_port}")
    else:
        print(f"[SIMULATOR] Mode HTTP menarget {args.base_url}")

    seq = 0
    cycle = 0
    try:
        while True:
            cycle += 1
            count = rng.randint(1, 3)
            chosen_sites = rng.sample(TPS3R_SIM_SITES, count)

            for site_id in chosen_sites:
                seq += 1
                device_id = f"SS-{site_id}"
                cat = pick_category(rng)
                weight_kg = round(rng.uniform(120.0, 480.0), 2)
                payload = {
                    "device_id": device_id,
                    "site_id": site_id,
                    "source": "simulator",
                    "category": cat,
                    "weight_kg": weight_kg,
                    "seq": seq,
                    "uptime_ms": int(time.monotonic() * 1000),
                }
                if args.mode == "mqtt" and mqtt_client is not None:
                    topic = f"sigap-kel7-its/tps3r/{site_id}/weight"
                    mqtt_client.publish(topic, json.dumps(payload), qos=1)
                else:
                    post_http(args.base_url, payload)
                print(f"[SIMULATOR] {site_id} ({cat}): {weight_kg} kg")

            # 1 rit jembatan timbang TPA Benowo
            seq += 1
            tpa_kg = round(rng.uniform(6200.0, 9800.0), 2)
            tpa_payload = {
                "device_id": "WB-TPA-01",
                "site_id": "TPA-BENOWO",
                "source": "jembatan_timbang",
                "category": "residu",
                "weight_kg": tpa_kg,
                "seq": seq,
                "uptime_ms": int(time.monotonic() * 1000),
            }
            if args.mode == "mqtt" and mqtt_client is not None:
                mqtt_client.publish("sigap-kel7-its/tpa/TPA-BENOWO/weight", json.dumps(tpa_payload), qos=1)
            else:
                post_http(args.base_url, tpa_payload)
            print(f"[SIMULATOR] TPA-BENOWO rit: {tpa_kg} kg")

            # Heartbeat semua perangkat TPS3R simulasi (TPS3R-02..09)
            for site_id in TPS3R_SIM_SITES:
                device_id = f"SS-{site_id}"
                hb = {
                    "device_id": device_id,
                    "site_id": site_id,
                    "rssi": rng.randint(-78, -52),
                    "buffered": 0,
                    "uptime_ms": int(time.monotonic() * 1000),
                }
                if args.mode == "mqtt" and mqtt_client is not None:
                    mqtt_client.publish(f"sigap-kel7-its/tps3r/{site_id}/status", json.dumps(hb), qos=1)

            if args.max_cycles > 0 and cycle >= args.max_cycles:
                break
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\n[SIMULATOR] Dihentikan.")
    finally:
        if mqtt_client is not None:
            mqtt_client.loop_stop()
            mqtt_client.disconnect()


if __name__ == "__main__":
    main()
