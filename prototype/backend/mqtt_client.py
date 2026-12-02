import json
import logging
import os
import threading
import time
from typing import Optional

import paho.mqtt.client as mqtt

from db import db_lock, get_conn
from logic import evaluate_alerts, now_iso, record_entry

logger = logging.getLogger("sigap.mqtt")

_client: Optional[mqtt.Client] = None
_stop_event = threading.Event()
_thread: Optional[threading.Thread] = None


def _upsert_device(device_id: str, site_id: str, rssi: Optional[int], buffered: int) -> None:
    with db_lock():
        conn = get_conn()
        try:
            site = conn.execute("SELECT id FROM sites WHERE id = ?", (site_id,)).fetchone()
            if not site:
                return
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
                (device_id, site_id, now_iso(), rssi, buffered),
            )
            conn.commit()
        finally:
            conn.close()


def _handle_message(topic: str, payload_bytes: bytes) -> None:
    try:
        data = json.loads(payload_bytes.decode("utf-8"))
    except Exception as exc:
        logger.warning("[MQTT] Payload JSON tidak valid pada %s: %s", topic, exc)
        return

    parts = topic.split("/")
    if topic.endswith("/status"):
        device_id = str(data.get("device_id", "")).strip()
        site_id = str(data.get("site_id") or (parts[2] if len(parts) >= 4 else "")).strip()
        if not device_id or not site_id:
            return
        rssi = data.get("rssi")
        buffered = int(data.get("buffered", 0) or 0)
        _upsert_device(device_id, site_id, int(rssi) if rssi is not None else None, buffered)
        return

    if topic.endswith("/weight"):
        site_id = str(data.get("site_id") or (parts[2] if len(parts) >= 4 else "")).strip()
        device_id = str(data.get("device_id", "")).strip() or None
        source = str(data.get("source") or ("jembatan_timbang" if site_id == "TPA-BENOWO" else "sensor")).strip()
        category = str(data.get("category", "residu")).lower().strip()
        if category not in ("organik", "anorganik", "residu"):
            category = "residu"
        try:
            weight_kg = float(data.get("weight_kg", 0))
        except (TypeError, ValueError):
            return

        if device_id and site_id:
            _upsert_device(device_id, site_id, None, 0)

        record_entry(
            site_id=site_id,
            source=source if source in ("sensor", "simulator", "manual", "jembatan_timbang") else "sensor",
            category=category,
            weight_kg=weight_kg,
            device_id=device_id,
        )
        evaluate_alerts()


def _on_connect(client, userdata, flags, reason_code, properties=None):
    if reason_code == 0:
        logger.info("[MQTT] Terhubung ke broker, subscribe sigap-kel7-its/#")
        client.subscribe("sigap-kel7-its/#", qos=1)
    else:
        logger.warning("[MQTT] Gagal konek ke broker: rc=%s", reason_code)


def _on_message(client, userdata, msg):
    _handle_message(msg.topic, msg.payload)


def _mqtt_worker() -> None:
    host = os.environ.get("MQTT_HOST", "broker.hivemq.com")
    port = int(os.environ.get("MQTT_PORT", "1883"))

    while not _stop_event.is_set():
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        client.on_connect = _on_connect
        client.on_message = _on_message
        try:
            client.connect(host, port, keepalive=60)
            client.loop_start()
            while not _stop_event.is_set():
                time.sleep(1.0)
            client.loop_stop()
            client.disconnect()
            break
        except Exception as exc:
            logger.warning("[MQTT] Broker %s:%s tidak terjangkau (%s), coba lagi 10 detik...", host, port, exc)
            _stop_event.wait(10.0)


def start_mqtt() -> None:
    global _thread
    if os.environ.get("SIGAP_NO_MQTT", "0") == "1":
        logger.info("[MQTT] Dinonaktifkan via SIGAP_NO_MQTT=1")
        return
    if _thread and _thread.is_alive():
        return
    _stop_event.clear()
    _thread = threading.Thread(target=_mqtt_worker, daemon=True, name="sigap-mqtt")
    _thread.start()


def stop_mqtt() -> None:
    _stop_event.set()
