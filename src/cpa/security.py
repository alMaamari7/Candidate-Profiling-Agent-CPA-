"""Password hashing and verification."""

from __future__ import annotations

from typing import cast

from passlib.context import CryptContext

_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")



def hash_password(password: str) -> str:
    """Hash a plain-text password with bcrypt."""
    return cast(str, _pwd_context.hash(password))


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Return True if plain_password matches the stored hash."""
    return cast(bool, _pwd_context.verify(plain_password, hashed_password))