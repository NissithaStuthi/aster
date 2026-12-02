from datetime import date, datetime
from typing import Literal
from pydantic import BaseModel, Field, field_validator

TestStatus = Literal["Open", "Upcoming", "Closing Soon", "Closed"]


class AptitudeTestBase(BaseModel):
    title: str = Field(..., min_length=2, max_length=200)
    organizer: str = Field(..., min_length=2, max_length=180)
    category: str = Field(..., min_length=2, max_length=80)
    stream: str = Field(..., min_length=2, max_length=120)
    status: TestStatus = "Open"
    exam_date: date | None = None
    registration_deadline: date | None = None
    mode: str = Field(..., min_length=2, max_length=80)
    duration: str | None = Field(default=None, max_length=100)
    exam_pattern: str | None = Field(default=None, max_length=2000)
    eligibility: str = Field(..., min_length=3, max_length=2000)
    summary: str = Field(..., min_length=5, max_length=2000)
    syllabus: list[str] = Field(default_factory=list)
    official_url: str | None = Field(default=None, max_length=500)

    @field_validator("official_url")
    @classmethod
    def validate_official_url(cls, value: str | None) -> str | None:
        if value is None or not value.strip():
            return None
        cleaned = value.strip()
        if not (cleaned.startswith("https://") or cleaned.startswith("http://")):
            raise ValueError("Official registration URL must start with http:// or https://")
        return cleaned

    @field_validator("syllabus", mode="before")
    @classmethod
    def clean_syllabus(cls, value: list[str] | None) -> list[str]:
        if not value:
            return []
        return [str(item).strip() for item in value if str(item).strip()]


class AptitudeTestCreate(AptitudeTestBase):
    """Schema for creating an aptitude test entry (Admin only)."""


class AptitudeTestUpdate(BaseModel):
    """Schema for partially or fully updating an aptitude test entry (Admin only)."""

    title: str | None = Field(default=None, min_length=2, max_length=200)
    organizer: str | None = Field(default=None, min_length=2, max_length=180)
    category: str | None = Field(default=None, min_length=2, max_length=80)
    stream: str | None = Field(default=None, min_length=2, max_length=120)
    status: TestStatus | None = None
    exam_date: date | None = None
    registration_deadline: date | None = None
    mode: str | None = Field(default=None, min_length=2, max_length=80)
    duration: str | None = Field(default=None, max_length=100)
    exam_pattern: str | None = Field(default=None, max_length=2000)
    eligibility: str | None = Field(default=None, min_length=3, max_length=2000)
    summary: str | None = Field(default=None, min_length=5, max_length=2000)
    syllabus: list[str] | None = None
    official_url: str | None = Field(default=None, max_length=500)

    @field_validator("official_url")
    @classmethod
    def validate_official_url(cls, value: str | None) -> str | None:
        return AptitudeTestBase.validate_official_url(value)

    @field_validator("syllabus", mode="before")
    @classmethod
    def clean_syllabus(cls, value: list[str] | None) -> list[str] | None:
        if value is None:
            return None
        return [str(item).strip() for item in value if str(item).strip()]


class AptitudeTestOut(BaseModel):
    id: int
    title: str
    organizer: str
    category: str
    stream: str
    status: str
    exam_date: date | None = None
    registration_deadline: date | None = None
    mode: str
    duration: str | None = None
    exam_pattern: str | None = None
    eligibility: str
    summary: str
    syllabus: list[str] = []
    official_url: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}
