from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import uuid4

import bcrypt
import jwt

from app.core.config import get_settings

PASSWORD_ROUNDS = 10

def _normalize_excel_password(raw_password: Any) -> str:
    """Mengubah password dari Excel menjadi string yang benar, menghilangkan .0 jika ada."""
    if raw_password is None:
        return ""
    # Jika terbaca sebagai float (misal: 123123.0), ubah ke int dulu agar .0 hilang
    if isinstance(raw_password, float) and raw_password.is_integer():
        return str(int(raw_password))
    # Jika string yang berbentuk float integer (misal: "123123.0"), normalize juga
    s = str(raw_password).strip()
    try:
        f = float(s)
        if f.is_integer() and "." in s:
            return str(int(f))
    except (ValueError, OverflowError):
        pass
    return s


def hash_password(password: str) -> str:
    password = _normalize_excel_password(password)
    return bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt(rounds=PASSWORD_ROUNDS),
    ).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        if not password_hash.startswith("$2"):
            return False
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except ValueError:
        return False
    except bcrypt.error:
        return False


def create_access_token(
    subject: str,
    expires_delta: timedelta | None = None,
    extra_claims: dict[str, Any] | None = None,
) -> str:
    settings = get_settings()
    expires_at = datetime.now(UTC) + (
        expires_delta or timedelta(minutes=settings.access_token_expire_minutes)
    )
    payload: dict[str, Any] = {"sub": subject, "exp": expires_at, "jti": uuid4().hex}
    if extra_claims:
        payload.update(extra_claims)
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> dict[str, Any]:
    settings = get_settings()
    return jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
