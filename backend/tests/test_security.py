"""Test security utilities."""

from app.core.security import create_access_token, decode_access_token, get_password_hash, verify_password


def test_password_hashing():
    password = "secure_password_123"
    hashed = get_password_hash(password)
    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("wrong_password", hashed)


def test_token_creation_and_decode():
    data = {"sub": "1", "username": "testuser", "role": "analyst"}
    token = create_access_token(data)
    decoded = decode_access_token(token)
    assert decoded is not None
    assert decoded["sub"] == "1"
    assert decoded["username"] == "testuser"


def test_invalid_token():
    decoded = decode_access_token("invalid.token.here")
    assert decoded is None
