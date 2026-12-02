from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field


class ExtractedEducation(BaseModel):
    degree: str | None = None
    branch: str | None = None
    institution: str | None = None
    graduation_year: int | None = None
    cgpa: float | None = Field(default=None, ge=0.0, le=10.0)
    entries: list[str] = Field(default_factory=list)


class ParsedResumePayload(BaseModel):
    education: ExtractedEducation = Field(default_factory=ExtractedEducation)
    programming_languages: list[str] = Field(default_factory=list)
    tools_and_frameworks: list[str] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    all_skills: list[str] = Field(default_factory=list)
    projects: list[str] = Field(default_factory=list)
    experience: list[str] = Field(default_factory=list)
    has_internship: bool = False
    internship_company: str | None = None
    certifications: list[str] = Field(default_factory=list)


class ResumeAnalysisOut(BaseModel):
    id: int
    file_name: str
    file_type: str
    file_size_bytes: int
    parse_status: str
    uploaded_at: datetime
    extracted_text: str
    parsed_data: ParsedResumePayload


class ResumeConfirmRequest(BaseModel):
    """Corrected/verified resume extraction submitted by the student."""

    parsed_data: ParsedResumePayload
    sync_to_profile: bool = True
