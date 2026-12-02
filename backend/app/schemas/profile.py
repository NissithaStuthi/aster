from datetime import datetime
from typing import Literal
from pydantic import BaseModel, EmailStr, Field, field_validator


WorkMode = Literal["Remote", "Hybrid", "On-site", "Flexible"]


class StudentProfileUpdate(BaseModel):
    """Validated payload for updating the 7-section Student Career Profile."""

    # 1. Basic information
    full_name: str = Field(..., min_length=2, max_length=150)
    phone: str | None = Field(default=None, max_length=30)
    location: str | None = Field(default=None, max_length=120)

    # 2. Education
    degree: str | None = Field(default=None, max_length=120)
    branch: str | None = Field(default=None, max_length=120)
    institution: str | None = Field(default=None, max_length=200)
    graduation_year: int | None = Field(default=None, ge=2000, le=2035)
    cgpa: float | None = Field(default=None, ge=0.0, le=10.0)

    # 3. Technical skills
    skills: list[str] = Field(default_factory=list)
    programming_languages: list[str] = Field(default_factory=list)
    tools: list[str] = Field(default_factory=list)

    # 4. Projects
    project_completed: bool = False
    project_name: str | None = Field(default=None, max_length=200)
    projects_summary: str | None = Field(default=None, max_length=2000)

    # 5. Experience
    has_internship: bool = False
    internship_company: str | None = Field(default=None, max_length=200)
    experience_summary: str | None = Field(default=None, max_length=2000)

    # 6. Job preferences
    preferred_location: str | None = Field(default=None, max_length=150)
    work_mode: WorkMode | None = None
    willing_to_relocate: bool = False

    # 7. Resume & goals
    career_goals: str | None = Field(default=None, max_length=2000)
    career_interests: list[str] = Field(default_factory=list)

    @field_validator("skills", "programming_languages", "tools", "career_interests", mode="before")
    @classmethod
    def clean_string_list(cls, value: list[str] | None) -> list[str]:
        if not value:
            return []
        cleaned: list[str] = []
        seen: set[str] = set()
        for item in value:
            text = str(item).strip()
            if text and text.lower() not in seen:
                seen.add(text.lower())
                cleaned.append(text)
        return cleaned


class ResumeMetadataOut(BaseModel):
    id: int
    file_name: str
    file_type: str
    file_size_bytes: int
    parse_status: str
    uploaded_at: datetime


class SectionCompletionOut(BaseModel):
    key: str
    label: str
    completed: bool


class ProfileCompletionOut(BaseModel):
    percentage: int
    completed_sections: int
    total_sections: int
    sections: list[SectionCompletionOut]
    missing_items: list[str]


class StudentProfileResponse(BaseModel):
    user_id: int
    email: EmailStr
    full_name: str
    phone: str | None = None
    location: str | None = None
    degree: str | None = None
    branch: str | None = None
    institution: str | None = None
    graduation_year: int | None = None
    cgpa: float | None = None
    skills: list[str] = []
    programming_languages: list[str] = []
    tools: list[str] = []
    project_completed: bool = False
    project_name: str | None = None
    projects_summary: str | None = None
    has_internship: bool = False
    internship_company: str | None = None
    experience_summary: str | None = None
    preferred_location: str | None = None
    work_mode: str | None = None
    willing_to_relocate: bool = False
    career_goals: str | None = None
    career_interests: list[str] = []
    latest_resume: ResumeMetadataOut | None = None
    completion: ProfileCompletionOut
