from datetime import date, datetime
from pydantic import BaseModel

from app.schemas.aptitude_test import AptitudeTestOut
from app.schemas.course_scholarship import OpportunityType, ScholarshipAlertOut
from app.schemas.guidance import CareerGuidanceResponse, CourseRecommendationOut
from app.schemas.placement import PlacementOut
from app.schemas.profile import StudentProfileResponse
from app.schemas.resume import ResumeAnalysisOut


class NotificationOut(BaseModel):
    id: int
    title: str
    message: str
    notification_type: str
    due_date: date | None = None
    is_read: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class ResolvedSavedOpportunityOut(BaseModel):
    id: int
    opportunity_type: OpportunityType
    target_id: int
    title: str
    subtitle: str
    deadline: date | None = None
    url: str | None = None
    saved_at: datetime


class DashboardSummaryOut(BaseModel):
    profile_summary: StudentProfileResponse
    career_guidance: CareerGuidanceResponse
    resume_analysis: ResumeAnalysisOut | None = None
    matching_placements: list[PlacementOut]
    scholarship_alerts: list[ScholarshipAlertOut]
    upcoming_tests: list[AptitudeTestOut]
    recommended_courses: list[CourseRecommendationOut]
    saved_opportunities: list[ResolvedSavedOpportunityOut]
    notifications: list[NotificationOut]
    unread_notifications_count: int
