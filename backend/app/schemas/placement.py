from datetime import date, datetime
from typing import Literal
from pydantic import BaseModel, Field, field_validator

from app.schemas.course_scholarship import clean_str_list, validate_optional_http_url

PlacementStatus = Literal["Active", "Closing Soon", "Closed"]
WorkMode = Literal["Remote", "Hybrid", "On-site", "Flexible"]


class PlacementBase(BaseModel):
    role_title: str = Field(..., min_length=2, max_length=200)
    company_name: str = Field(..., min_length=2, max_length=180)
    job_type: str = Field(..., min_length=2, max_length=60)
    location: str = Field(..., min_length=2, max_length=150)
    work_mode: WorkMode = "Hybrid"
    compensation: str | None = Field(default=None, max_length=100)
    status: PlacementStatus = "Active"
    application_deadline: date | None = None
    experience_required: str = Field(..., min_length=2, max_length=120)
    eligibility: str = Field(..., min_length=3, max_length=2000)
    required_skills: list[str] = Field(default_factory=list)
    summary: str = Field(..., min_length=5, max_length=2000)
    selection_stages: list[str] = Field(default_factory=list)
    apply_url: str | None = Field(default=None, max_length=500)

    @field_validator("apply_url")
    @classmethod
    def check_url(cls, value: str | None) -> str | None:
        return validate_optional_http_url(value)

    @field_validator("required_skills", "selection_stages", mode="before")
    @classmethod
    def check_lists(cls, value: list[str] | None) -> list[str]:
        return clean_str_list(value)


class PlacementCreate(PlacementBase):
    """Schema for creating a placement opportunity (Admin only)."""


class PlacementUpdate(BaseModel):
    """Schema for updating a placement opportunity (Admin only)."""

    role_title: str | None = Field(default=None, min_length=2, max_length=200)
    company_name: str | None = Field(default=None, min_length=2, max_length=180)
    job_type: str | None = Field(default=None, min_length=2, max_length=60)
    location: str | None = Field(default=None, min_length=2, max_length=150)
    work_mode: WorkMode | None = None
    compensation: str | None = Field(default=None, max_length=100)
    status: PlacementStatus | None = None
    application_deadline: date | None = None
    experience_required: str | None = Field(default=None, min_length=2, max_length=120)
    eligibility: str | None = Field(default=None, min_length=3, max_length=2000)
    required_skills: list[str] | None = None
    summary: str | None = Field(default=None, min_length=5, max_length=2000)
    selection_stages: list[str] | None = None
    apply_url: str | None = Field(default=None, max_length=500)

    @field_validator("apply_url")
    @classmethod
    def check_url(cls, value: str | None) -> str | None:
        return validate_optional_http_url(value)

    @field_validator("required_skills", "selection_stages", mode="before")
    @classmethod
    def check_lists(cls, value: list[str] | None) -> list[str] | None:
        return None if value is None else clean_str_list(value)


class PlacementOut(BaseModel):
    id: int
    role_title: str
    company_name: str
    job_type: str
    location: str
    work_mode: str
    compensation: str | None = None
    status: str
    application_deadline: date | None = None
    experience_required: str
    eligibility: str
    required_skills: list[str] = []
    summary: str
    selection_stages: list[str] = []
    apply_url: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}
