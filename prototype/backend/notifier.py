import json
import logging
import os
import urllib.request

logger = logging.getLogger("sigap.notifier")


def send_telegram_alert(level: str, message: str) -> bool:
    """Kirim notifikasi Telegram bila token & chat_id tersedia; tidak pernah raise."""
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        logger.info("[NOTIFIER] Mode pratinjau lokal (%s): %s", level, message)
        return False

    base = os.environ.get("TELEGRAM_API_URL", "https://api.telegram.org")
    url = f"{base}/bot{token}/sendMessage"
    payload = json.dumps(
        {
            "chat_id": chat_id,
            "text": f"[SIGAP SAMPAH - {level}]\n{message}",
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return 200 <= resp.status < 300
    except Exception as exc:
        logger.warning("[NOTIFIER] Gagal kirim Telegram (%s): %s", level, type(exc).__name__)
        return False
