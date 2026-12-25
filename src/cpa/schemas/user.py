"""Pydantic schemas for API request/response bodies."""

from __future__ import annotations

from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    """Payload for POST /auth/register."""

    email: EmailStr
    first_name: str
    last_name: str
    password: str


class UserRead(BaseModel):
    """Public user representation (never includes password)."""

    id: int
    email: str
    first_name: str
    last_name: str