import pytest

from app.core.security import (
    create_access_token,
    decode_access_token,
    get_password_hash,
    verify_password,
)


def test_password_hash_and_verify():
    hashed = get_password_hash("my_secret_123")
    assert verify_password("my_secret_123", hashed)
    assert not verify_password("wrong_password", hashed)


def test_password_hash_unique():
    h1 = get_password_hash("same_pass")
    h2 = get_password_hash("same_pass")
    assert h1 != h2


def test_create_and_decode_token():
    token = create_access_token(data={"sub": "user-id-123"})
    payload = decode_access_token(token)
    assert payload is not None
    assert payload["sub"] == "user-id-123"
    assert "exp" in payload


def test_decode_invalid_token():
    result = decode_access_token("invalid.token.here")
    assert result is None


def test_decode_tampered_token():
    token = create_access_token(data={"sub": "user-id-123"})
    tampered = token[:-5] + "XXXXX"
    result = decode_access_token(tampered)
    assert result is None
