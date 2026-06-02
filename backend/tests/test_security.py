from __future__ import annotations

from app.core.config import get_settings
from app.core.security import PASSWORD_ROUNDS, create_access_token, decode_access_token, hash_password, verify_password


def test_hash_password_returns_bcrypt_hash_with_cost_10() -> None:
    hashed = hash_password("super-secret")

    assert hashed.startswith("$2")
    assert f"${PASSWORD_ROUNDS:02d}$" in hashed


def test_verify_password_accepts_valid_bcrypt_hash() -> None:
    hashed = hash_password("super-secret")

    assert verify_password("super-secret", hashed) is True
    assert verify_password("wrong-secret", hashed) is False


def test_verify_password_rejects_legacy_pbkdf2_hash() -> None:
    legacy_hash = "pbkdf2_sha256$390000$abcdef0123456789$deadbeef"

    assert verify_password("super-secret", legacy_hash) is False


def test_verify_password_rejects_invalid_hash_format() -> None:
    assert verify_password("super-secret", "not-a-valid-hash") is False


def test_create_access_token_includes_revocation_identifier(monkeypatch) -> None:
    monkeypatch.setenv("JWT_SECRET_KEY", "test-secret-key-with-more-than-32-bytes")
    get_settings.cache_clear()
    token = create_access_token("123", extra_claims={"role": "student"})
    payload = decode_access_token(token)

    assert payload["sub"] == "123"
    assert payload["jti"]
    assert payload["role"] == "student"
    get_settings.cache_clear()
