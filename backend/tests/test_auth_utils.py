import uuid

from backend.auth.jwt import create_access_token, decode_access_token
from backend.auth.password import hash_password, verify_password


def test_password_hashing_roundtrip() -> None:
    hashed = hash_password("securepassword123")
    assert verify_password("securepassword123", hashed)
    assert not verify_password("wrongpassword", hashed)


def test_access_token_roundtrip() -> None:
    user_id = uuid.uuid4()
    token = create_access_token(user_id)
    decoded = decode_access_token(token)
    assert decoded == user_id
