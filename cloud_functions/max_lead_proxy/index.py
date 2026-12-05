import json
import os
import urllib.parse
import urllib.request

ALLOWED_ORIGINS = {
    "https://focus-photocompany.ru",
    "https://www.focus-photocompany.ru",
    "http://localhost:8098",
    "http://127.0.0.1:8098",
}

MAX_API_BASE = "https://platform-api2.max.ru"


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

    contact = str(data.get("contact") or "").strip()
    if not contact:
        return {
            "statusCode": 400,
            "headers": cors,
            "body": json.dumps({"ok": False, "error": "Missing contact"}),
        }

    text = _format_lead(data)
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
