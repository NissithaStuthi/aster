from typing import Literal
from pydantic import BaseModel, EmailStr, Field


class StudentRegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    branch: str | None = Field(default=None, max_length=120)
    institution: str | None = Field(default=None, max_length=200)
    graduation_year: int | None = Field(default=None, ge=2000, le=2035)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)


class UserOut(BaseModel):
    id: int
    email: EmailStr
    role: Literal["student", "admin"]
    full_name: str | None = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut
