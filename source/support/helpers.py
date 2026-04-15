import hashlib
import hmac
import os
import re
import secrets
import time
import zoneinfo
from datetime import datetime
from typing import Type, TypeVar

CSRF_SECRET = os.getenv("CSRF_SECRET", secrets.token_hex(32))
CSRF_TTL = 3600


def is_valid_email(email: str) -> bool:
    # This pattern covers most common email formats
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.fullmatch(pattern, email) is not None


def validate_password(password: str) -> list[dict]:
    errors = []

    if not password or len(password) < 8:
        errors.append({"field": "password", "message": "Mínimo de 8 caracteres"})
    if not re.search(r"[a-z]", password or ""):
        errors.append({"field": "password", "message": "Ao menos um caractere minúsculo"})
    if not re.search(r"[A-Z]", password or ""):
        errors.append({"field": "password", "message": "Ao menos um caractere maiúsculo"})
    if not re.search(r"\d", password or ""):
        errors.append({"field": "password", "message": "Ao menos um dígito"})
    if not re.search(r"[@$!%*?&]", password or ""):
        errors.append({"field": "password", "message": "Ao menos um caractere especial"})

    return errors


MONTHS_SHORT = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]
MONTHS_FULL = [
    "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
    "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"
]


def format_date(iso_date: str) -> str:
    """25 Mai 2026 - 14:00"""
    dt = datetime.fromisoformat(iso_date)
    return f"{dt.day:02d} {MONTHS_SHORT[dt.month - 1]} {dt.year} - {dt.hour:02d}:{dt.minute:02d}"


def format_date_full(iso_date: str) -> str:
    """25 de Maio de 2026 - 14:00"""
    dt = datetime.fromisoformat(iso_date)
    return f"{dt.day} de {MONTHS_FULL[dt.month - 1]} de {dt.year} - {dt.hour:02d}:{dt.minute:02d}"


def format_date_short(iso_date: str) -> str:
    """12 Abr 2026"""
    dt = datetime.fromisoformat(iso_date)
    return f"{dt.day:02d} {MONTHS_SHORT[dt.month - 1]} {dt.year}"


def is_past_date(iso_date: str) -> bool:
    tz = zoneinfo.ZoneInfo("America/Sao_Paulo")
    dt = datetime.fromisoformat(iso_date)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=tz)
    now = datetime.now(tz)
    return dt < now


def passwords_match(password: str, password_confirm: str):
    if not password or not password_confirm:
        return False

    if password != password_confirm:
        return False

    return True


T = TypeVar("T")

def load_schema(dataclass: Type[T], input_schema: dict) -> T | None:
    try:
        return dataclass(**input_schema)
    except TypeError:
        return None


def success_response(data: dict | list, meta: dict = None) -> dict:
    response = {"data": data}
    if meta:
        response["meta"] = meta
    return response


def _csrf_sign(timestamp: str) -> str:
    return hmac.new(CSRF_SECRET.encode(), timestamp.encode(), hashlib.sha256).hexdigest()


def csrf_token() -> str:
    ts = str(int(time.time()))
    signature = _csrf_sign(ts)
    return f"{ts}.{signature}"


def csrf_input() -> str:
    return f'<input type="hidden" name="_csrf_token" value="{csrf_token()}">'


def csrf_verify(token: str) -> bool:
    if not token or "." not in token:
        return False

    ts, signature = token.split(".", 1)

    if not hmac.compare_digest(signature, _csrf_sign(ts)):
        return False

    if int(time.time()) - int(ts) > CSRF_TTL:
        return False

    return True


def error_response(code: str, message: str, details: list[dict] = None) -> dict:
    error: dict = {"code": code, "message": message}
    if details:
        error["details"] = details
    return {"error": error}
