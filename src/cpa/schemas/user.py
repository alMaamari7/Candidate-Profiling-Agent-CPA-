"""Pydantic schemas for API request/response bodies."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, EmailStr


class UserCreateRequest(BaseModel):
    """Payload for POST /auth/register."""

    email: EmailStr
    first_name: str
    last_name: str
    password: str
    repeat_password: str
    


class UserCreateResponse(BaseModel):
    """Response for POST /auth/register."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    email: str
    first_name: str
    last_name: str