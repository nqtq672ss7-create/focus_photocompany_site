import json
import os
import re
import time
import urllib.parse
import urllib.request

ALLOWED_ORIGINS = {
    "https://focus-photocompany.ru",
    "https://www.focus-photocompany.ru",
    "http://localhost:8098",
    "http://127.0.0.1:8098",
}

MAX_API_BASE = "https://platform-api2.max.ru"
SMARTCAPTCHA_VALIDATE_URL = "https://smartcaptcha.yandexcloud.net/validate"

# Warm-container in-memory rate limiter: {key: [timestamps]}
_RATE_BUCKETS: dict[str, list[float]] = {}
_RATE_WINDOW_SEC = 120.0
_RATE_MAX_REQS = 4

# Warm-container recent contact deduplication: {contact_key: last_ts}
_RECENT_CONTACTS: dict[str, float] = {}
_DEDUP_WINDOW_SEC = 600.0

_SPAM_UNAVAILABLE_RE = re.compile(
    r"(?:не\s*(?:отвеча[юе]|возьм[у]|дозвон\w*|смогу\s*ответить)|буду\s*недоступ\w*)",
    re.IGNORECASE,
)
_SPAM_WRITE_RE = re.compile(r"(?:напиш\w*|пиш\w*|свяж\w*)", re.IGNORECASE)
_SPAM_MESSENGER_RE = re.compile(
    r"(?:макс|(?<![a-z])max(?![a-z])|ватс\w*|вотс\w*|ватц\w*|whatsapp|телеграм\w*|telegram|(?<![a-zа-я])тг(?![a-zа-я]))",
    re.IGNORECASE,
)


def _digits_tail10(value: str) -> str:
    digits = re.sub(r"\D+", "", value or "")
    return digits[-10:] if len(digits) >= 10 else ""


def _classify_spam(contact: str, message: str) -> str:
    """Return 'drop', 'warn', or 'ok' based on verified spam-bot templates."""
    msg = (message or "").strip()
    if not msg:
        return "ok"
    has_unavail = bool(_SPAM_UNAVAILABLE_RE.search(msg))
    has_write = bool(_SPAM_WRITE_RE.search(msg))
    has_msg = bool(_SPAM_MESSENGER_RE.search(msg))
    if not (has_unavail and has_write and has_msg):
        return "ok"
    contact_tail = _digits_tail10(contact)
    msg_digits = re.sub(r"\D+", "", msg)
    if contact_tail and contact_tail in msg_digits:
        return "drop"
    return "warn"


def _is_duplicate_contact(contact: str) -> bool:
    key = _digits_tail10(contact) or (contact or "").strip().lower()
    if not key:
        return False
    now = time.time()
    # Prune stale entries to keep memory bounded
    stale = [k for k, ts in _RECENT_CONTACTS.items() if now - ts >= _DEDUP_WINDOW_SEC]
    for k in stale:
        _RECENT_CONTACTS.pop(k, None)
    last_ts = _RECENT_CONTACTS.get(key)
    if last_ts is not None and (now - last_ts) < _DEDUP_WINDOW_SEC:
        return True
    _RECENT_CONTACTS[key] = now
    return False


def _is_rate_limited(key: str) -> bool:
    now = time.time()
    bucket = [t for t in _RATE_BUCKETS.get(key, []) if now - t < _RATE_WINDOW_SEC]
    if len(bucket) >= _RATE_MAX_REQS:
        _RATE_BUCKETS[key] = bucket
        return True
    bucket.append(now)
    _RATE_BUCKETS[key] = bucket
    return False


def _verify_smartcaptcha(server_key: str, token: str, client_ip: str) -> tuple[bool, str]:
    params = {"secret": server_key, "token": token}
    if client_ip:
        params["ip"] = client_ip
    url = f"{SMARTCAPTCHA_VALIDATE_URL}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
            if payload.get("status") == "ok":
                return True, "ok"
            return False, payload.get("message") or "captcha_failed"
    except Exception as exc:
        # Fail-closed on explicit invalid response, fail-open only on Yandex network timeout
        return False, str(exc)


def _cors_headers(origin: str) -> dict:
    allow = origin if origin in ALLOWED_ORIGINS else "https://focus-photocompany.ru"
    return {
        "Access-Control-Allow-Origin": allow,
        "Access-Control-Allow-Methods": "POST, OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type",
        "Content-Type": "application/json; charset=utf-8",
    }


SERVICE_LABELS = {
    "interiors": "Интерьеры",
    "hotels": "Отели и ЖК",
    "video": "Видеопродакшн",
    "aerial": "Аэросъёмка",
    "architecture": "Архитектура",
    "commercial": "Коммерческая съёмка",
    "portrait": "Деловой портрет",
    "reportage": "Репортаж",
    "3d": "3D-туры 360°",
    "other": "Другое",
}


def _format_lead(data: dict) -> str:
    source = data.get("source", "contact")
    if source in ("configurator", "configurator_2packages"):
        lines = [
            "🔥 НОВАЯ ЗАЯВКА ИЗ КАЛЬКУЛЯТОРА (focus-photocompany.ru)",
            "",
            f"📞 Контакт: {data.get('contact', 'Не указан')}",
            f"🏢 Объект: {data.get('objectType', '-')}",
            f"📸 Объём: {data.get('frames', '-')} кадров",
        ]
        if data.get("package"):
            lines.append(f"💡 Пакет: {data.get('package')}")
        if data.get("city"):
            lines.append(f"📍 Локация: {data.get('city')}")
        if data.get("estimate"):
            lines.append(f"💰 Ориентир сметы: {data.get('estimate')}")
        if data.get("tz"):
            lines.append(f"📋 ТЗ: {data.get('tz')}")
        if data.get("payment"):
            lines.append(f"💳 Оплата: {data.get('payment')}")
        if data.get("contract"):
            lines.append(f"📄 Договор: {data.get('contract')}")
        if data.get("rights"):
            lines.append(f"⚖️ Права: {data.get('rights')}")
        if data.get("retouch"):
            lines.append(f"✨ Ретушь: {data.get('retouch')}")
    else:
        raw_service = str(data.get("service") or "-")
        service_label = SERVICE_LABELS.get(raw_service, raw_service)
        lines = [
            "🔥 НОВАЯ ЗАЯВКА С САЙТА (focus-photocompany.ru)",
            "",
            f"👤 Имя: {data.get('name', 'Клиент')}",
            f"📞 Контакт: {data.get('contact', 'Не указан')}",
            f"🎯 Направление: {service_label}",
        ]
        msg = (data.get("message") or "").strip()
        if msg:
            lines.append(f"💬 Комментарий: {msg}")
    return "\n".join(lines)


def _send_to_max(token: str, chat_id: str, text: str) -> tuple[bool, str]:
    qs = urllib.parse.urlencode({"chat_id": chat_id.strip()})
    url = f"{MAX_API_BASE}/messages?{qs}"
    payload = json.dumps({"text": text}, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        method="POST",
        headers={
            "Authorization": token.strip(),
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return (200 <= resp.status < 300), f"HTTP {resp.status}"
    except Exception as exc:
        return False, str(exc)


def handler(event, context):
    headers = event.get("headers") or {}
    origin = headers.get("Origin") or headers.get("origin") or ""
    cors = _cors_headers(origin)

    method = (event.get("httpMethod") or "POST").upper()
    if method == "OPTIONS":
        return {"statusCode": 204, "headers": cors, "body": ""}

    token = os.environ.get("MAX_BOT_TOKEN", "").strip()
    raw_chat_ids = os.environ.get("MAX_CHAT_IDS", "").strip()
    if not token or not raw_chat_ids:
        return {
            "statusCode": 500,
            "headers": cors,
            "body": json.dumps({"ok": False, "error": "MAX env vars not configured"}),
        }

    try:
        body_raw = event.get("body") or "{}"
        if event.get("isBase64Encoded"):
            import base64
            body_raw = base64.b64decode(body_raw).decode("utf-8")
        data = json.loads(body_raw)
    except Exception:
        return {
            "statusCode": 400,
            "headers": cors,
            "body": json.dumps({"ok": False, "error": "Invalid JSON"}),
        }

    contact = str(data.get("contact") or "").strip()[:120]
    if not contact:
        return {
            "statusCode": 400,
            "headers": cors,
            "body": json.dumps({"ok": False, "error": "Missing contact"}),
        }

    # 1. Server-side honeypot, instant-bot timing trap, and known spam template filter (silent drop)
    hp = str(data.get("_hp_company_sec") or "").strip()
    elapsed_ms = data.get("_form_elapsed_ms")
    try:
        too_fast = elapsed_ms is not None and int(elapsed_ms) < 3500
    except (TypeError, ValueError):
        too_fast = False
    raw_message = str(data.get("message") or "").strip()
    spam_verdict = _classify_spam(contact, raw_message)
    if hp or too_fast or spam_verdict == "drop":
        return {
            "statusCode": 200,
            "headers": cors,
            "body": json.dumps({"ok": True, "filtered": True}),
        }

    # 2. Extract client IP, enforce rate limit & 10-min duplicate contact guard
    raw_xff = headers.get("X-Forwarded-For") or headers.get("x-forwarded-for") or ""
    client_ip = raw_xff.split(",")[0].strip() or headers.get("X-Real-Ip") or headers.get("x-real-ip") or ""
    if _is_rate_limited(client_ip or contact):
        return {
            "statusCode": 429,
            "headers": cors,
            "body": json.dumps({"ok": False, "error": "Too many requests"}),
        }
    if _is_duplicate_contact(contact):
        return {
            "statusCode": 200,
            "headers": cors,
            "body": json.dumps({"ok": True, "filtered": True, "duplicate": True}),
        }

    # 3. Verify Yandex SmartCaptcha if SMARTCAPTCHA_SERVER_KEY is configured
    captcha_secret = os.environ.get("SMARTCAPTCHA_SERVER_KEY", "").strip()
    if captcha_secret:
        smart_token = str(data.get("smart_token") or "").strip()
        if not smart_token:
            return {
                "statusCode": 400,
                "headers": cors,
                "body": json.dumps({"ok": False, "error": "Missing captcha token"}),
            }
        ok_cap, cap_info = _verify_smartcaptcha(captcha_secret, smart_token, client_ip)
        if not ok_cap:
            return {
                "statusCode": 403,
                "headers": cors,
                "body": json.dumps({"ok": False, "error": f"Captcha failed: {cap_info}"}),
            }

    # Sanitize field lengths
    data["name"] = str(data.get("name") or "Клиент").strip()[:120]
    data["contact"] = contact
    if data.get("message"):
        data["message"] = str(data.get("message")).strip()[:1500]

    text = _format_lead(data)
    if spam_verdict == "warn":
        text = "⚠️ ВНИМАНИЕ: шаблон похож на бота, проверьте перед звонком\n\n" + text
    chat_ids = [c.strip() for c in raw_chat_ids.split(",") if c.strip()]
    results = []
    any_ok = False
    for cid in chat_ids:
        ok, info = _send_to_max(token, cid, text)
        any_ok = any_ok or ok
        results.append({"chat_id": cid, "ok": ok, "info": info})

    return {
        "statusCode": 200 if any_ok else 502,
        "headers": cors,
        "body": json.dumps({"ok": any_ok, "results": results}, ensure_ascii=False),
    }
