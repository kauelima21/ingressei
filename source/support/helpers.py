import re
import zoneinfo
from datetime import datetime
from typing import Type, TypeVar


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


def error_response(code: str, message: str, details: list[dict] = None) -> dict:
    error: dict = {"code": code, "message": message}
    if details:
        error["details"] = details
    return {"error": error}
