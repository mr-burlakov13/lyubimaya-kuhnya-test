"""
Unit tests for security module.
"""
import pytest
from datetime import timedelta

from src.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from src.core.exceptions import UnauthorizedException


def test_hash_password():
    """Test password hashing."""
    password = "testpassword123"
    hashed = hash_password(password)

    assert hashed != password
    assert len(hashed) > 0
    assert verify_password(password, hashed)


def test_verify_password_invalid():
    """Test password verification with wrong password."""
    password = "testpassword123"
    hashed = hash_password(password)

    assert not verify_password("wrongpassword", hashed)


def test_create_access_token():
    """Test access token creation."""
    data = {"sub": "123", "email": "test@example.com"}
    token = create_access_token(data)

    assert isinstance(token, str)
    assert len(token) > 0

    # Decode and verify
    payload = decode_token(token)
    assert payload["sub"] == "123"
    assert payload["email"] == "test@example.com"
    assert payload["type"] == "access"
    assert "exp" in payload


def test_create_refresh_token():
    """Test refresh token creation."""
    data = {"sub": "123"}
    token = create_refresh_token(data)

    assert isinstance(token, str)
    assert len(token) > 0

    # Decode and verify
    payload = decode_token(token)
    assert payload["sub"] == "123"
    assert payload["type"] == "refresh"
    assert "exp" in payload


def test_create_token_with_custom_expiry():
    """Test token creation with custom expiry."""
    data = {"sub": "123"}
    expires_delta = timedelta(minutes=5)
    token = create_access_token(data, expires_delta=expires_delta)

    payload = decode_token(token)
    assert payload["sub"] == "123"


def test_decode_invalid_token():
    """Test decoding invalid token."""
    with pytest.raises(UnauthorizedException):
        decode_token("invalid.token.here")


def test_decode_expired_token():
    """Test decoding expired token."""
    data = {"sub": "123"}
    # Create token that expires immediately
    token = create_access_token(data, expires_delta=timedelta(seconds=-1))

    with pytest.raises(UnauthorizedException):
        decode_token(token)

