from pydantic import BaseModel


class EducationAnalysisOut(BaseModel):
    degree: str | None = None
    branch: str | None = None
    institution: str | None = None
    graduation_year: int | None = None
    cgpa: float | None = None
    standing: str


class SkillAnalysisOut(BaseModel):
    programming_languages: list[str]
    tools_and_frameworks: list[str]
    core_skills: list[str]
    total_unique_skills: int


class ExperienceEvaluationOut(BaseModel):
    project_completed: bool
    project_count: int
    has_internship: bool
    internship_company: str | None = None
    readiness_level: str


class ScoreBreakdownOut(BaseModel):
    skills_score: float
    education_score: float
    experience_score: float


class CourseRecommendationOut(BaseModel):
    id: int
    title: str
    provider: str
    duration: str
    fees: str | None = None
    addresses_skills: list[str]
    course_url: str | None = None


class CertificationSuggestionOut(BaseModel):
    title: str
    reason: str


class MatchingPlacementOut(BaseModel):
    id: int
    role_title: str
    company_name: str
    location: str
    work_mode: str
    compensation: str | None = None
    apply_url: str | None = None


class RecommendedRoleOut(BaseModel):
    recommended_role: str
    career_path: str
    match_score: float
    score_breakdown: ScoreBreakdownOut
    matched_skills: list[str]
    missing_skills: list[str]
    recommended_courses: list[CourseRecommendationOut]
    suggested_certifications: list[CertificationSuggestionOut]
    matching_placement: MatchingPlacementOut | None = None
    rationale: str


class RoadmapPhaseOut(BaseModel):
    phase: str
    title: str
    focus: str
    action_items: list[str]


class CareerGuidanceResponse(BaseModel):
    student_name: str
    career_goals: str | None = None
    education_analysis: EducationAnalysisOut
    skill_analysis: SkillAnalysisOut
    experience_evaluation: ExperienceEvaluationOut
    recommended_roles: list[RecommendedRoleOut]
    learning_roadmap: list[RoadmapPhaseOut]
