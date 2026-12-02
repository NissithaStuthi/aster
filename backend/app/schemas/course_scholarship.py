from datetime import date, datetime
from typing import Literal
from pydantic import BaseModel, Field, field_validator

CourseStatus = Literal["Enrolling", "Open", "Closing Soon", "Closed"]
ScholarshipStatus = Literal["Open", "Closing Soon", "Upcoming", "Closed"]
OpportunityType = Literal["aptitude_test", "course", "scholarship", "placement"]


def validate_optional_http_url(value: str | None) -> str | None:
    """Validate that a provided URL uses http:// or https://."""
    if value is None or not value.strip():
        return None
    cleaned = value.strip()
    if not (cleaned.startswith("https://") or cleaned.startswith("http://")):
        raise ValueError("URL must start with http:// or https://")
    return cleaned


def clean_str_list(value: list[str] | None) -> list[str]:
    if not value:
        return []
    return [str(item).strip() for item in value if str(item).strip()]


class CourseBase(BaseModel):
    title: str = Field(..., min_length=2, max_length=200)
    provider: str = Field(..., min_length=2, max_length=180)
    level: str = Field(..., min_length=2, max_length=60)
    mode: str = Field(..., min_length=2, max_length=80)
    duration: str = Field(..., min_length=2, max_length=80)
    fees: str | None = Field(default=None, max_length=100)
    status: CourseStatus = "Enrolling"
    admission_deadline: date | None = None
    eligibility: str = Field(..., min_length=3, max_length=2000)
    skills_covered: list[str] = Field(default_factory=list)
    summary: str = Field(..., min_length=5, max_length=2000)
    highlights: list[str] = Field(default_factory=list)
    course_url: str | None = Field(default=None, max_length=500)

    @field_validator("course_url")
    @classmethod
    def check_url(cls, value: str | None) -> str | None:
        return validate_optional_http_url(value)

    @field_validator("skills_covered", "highlights", mode="before")
    @classmethod
    def check_lists(cls, value: list[str] | None) -> list[str]:
        return clean_str_list(value)


class CourseCreate(CourseBase):
    """Schema for creating a course (Admin only)."""


class CourseUpdate(BaseModel):
    """Schema for updating a course (Admin only)."""

    title: str | None = Field(default=None, min_length=2, max_length=200)
    provider: str | None = Field(default=None, min_length=2, max_length=180)
    level: str | None = Field(default=None, min_length=2, max_length=60)
    mode: str | None = Field(default=None, min_length=2, max_length=80)
    duration: str | None = Field(default=None, min_length=2, max_length=80)
    fees: str | None = Field(default=None, max_length=100)
    status: CourseStatus | None = None
    admission_deadline: date | None = None
    eligibility: str | None = Field(default=None, min_length=3, max_length=2000)
    skills_covered: list[str] | None = None
    summary: str | None = Field(default=None, min_length=5, max_length=2000)
    highlights: list[str] | None = None
    course_url: str | None = Field(default=None, max_length=500)

    @field_validator("course_url")
    @classmethod
    def check_url(cls, value: str | None) -> str | None:
        return validate_optional_http_url(value)

    @field_validator("skills_covered", "highlights", mode="before")
    @classmethod
    def check_lists(cls, value: list[str] | None) -> list[str] | None:
        return None if value is None else clean_str_list(value)


class CourseOut(BaseModel):
    id: int
    title: str
    provider: str
    level: str
    mode: str
    duration: str
    fees: str | None = None
    status: str
    admission_deadline: date | None = None
    eligibility: str
    skills_covered: list[str] = []
    summary: str
    highlights: list[str] = []
    course_url: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ScholarshipBase(BaseModel):
    title: str = Field(..., min_length=2, max_length=200)
    provider: str = Field(..., min_length=2, max_length=180)
    category: str = Field(..., min_length=2, max_length=80)
    amount: str = Field(..., min_length=1, max_length=100)
    status: ScholarshipStatus = "Open"
    deadline: date | None = None
    eligibility: str = Field(..., min_length=3, max_length=2000)
    summary: str = Field(..., min_length=5, max_length=2000)
    required_documents: list[str] = Field(default_factory=list)
    application_url: str | None = Field(default=None, max_length=500)

    @field_validator("application_url")
    @classmethod
    def check_url(cls, value: str | None) -> str | None:
        return validate_optional_http_url(value)

    @field_validator("required_documents", mode="before")
    @classmethod
    def check_docs(cls, value: list[str] | None) -> list[str]:
        return clean_str_list(value)


class ScholarshipCreate(ScholarshipBase):
    """Schema for creating a scholarship (Admin only)."""


class ScholarshipUpdate(BaseModel):
    """Schema for updating a scholarship (Admin only)."""

    title: str | None = Field(default=None, min_length=2, max_length=200)
    provider: str | None = Field(default=None, min_length=2, max_length=180)
    category: str | None = Field(default=None, min_length=2, max_length=80)
    amount: str | None = Field(default=None, min_length=1, max_length=100)
    status: ScholarshipStatus | None = None
    deadline: date | None = None
    eligibility: str | None = Field(default=None, min_length=3, max_length=2000)
    summary: str | None = Field(default=None, min_length=5, max_length=2000)
    required_documents: list[str] | None = None
    application_url: str | None = Field(default=None, max_length=500)

    @field_validator("application_url")
    @classmethod
    def check_url(cls, value: str | None) -> str | None:
        return validate_optional_http_url(value)

    @field_validator("required_documents", mode="before")
    @classmethod
    def check_docs(cls, value: list[str] | None) -> list[str] | None:
        return None if value is None else clean_str_list(value)


class ScholarshipOut(BaseModel):
    id: int
    title: str
    provider: str
    category: str
    amount: str
    status: str
    deadline: date | None = None
    eligibility: str
    summary: str
    required_documents: list[str] = []
    application_url: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ScholarshipAlertOut(BaseModel):
    scholarship_id: int
    title: str
    provider: str
    amount: str
    deadline: date
    days_remaining: int
    urgency: Literal["urgent", "upcoming"]
    application_url: str | None = None


class SavedOpportunityCreate(BaseModel):
    opportunity_type: OpportunityType
    target_id: int = Field(..., gt=0)
    notes: str | None = Field(default=None, max_length=500)


class SavedOpportunityOut(BaseModel):
    id: int
    opportunity_type: OpportunityType
    target_id: int
    notes: str | None = None
    saved_at: datetime
