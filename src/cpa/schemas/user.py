"""Pydantic schemas for API request/response bodies."""

from __future__ import annotations

from pydantic import BaseModel, EmailStr


class UserCreateRequest(BaseModel):
    """Payload for POST /auth/register."""

    email: EmailStr
    first_name: str
    last_name: str
    password: str
    


class UserCreateResponse(BaseModel):
    """Response for POST /auth/register."""

    id: int
    email: str
    first_name: str
    last_name: str