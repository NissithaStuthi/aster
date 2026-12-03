from datetime import date, timedelta
from typing import Any
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.crud.base import BaseRepository
from app.models.aster_models import (
    AptitudeTest,
    CareerRecommendation,
    Course,
    Notification,
    Placement,
    Resume,
    SavedOpportunity,
    Scholarship,
    StudentProfile,
    User,
)

SAVED_TARGET_COLUMNS = {
    "aptitude_test": "aptitude_test_id",
    "course": "course_id",
    "scholarship": "scholarship_id",
    "placement": "placement_id",
}


class UserRepository(BaseRepository[User]):
    """CRUD operations for student and administrator accounts."""

    def __init__(self) -> None:
        super().__init__(User)

    def get_by_email(self, db: Session, email: str) -> User | None:
        stmt = select(User).where(User.email == email)
        return db.scalars(stmt).first()

    def count_admins(self, db: Session) -> int:
        stmt = select(func.count(User.id)).where(User.role == "admin")
        return int(db.scalar(stmt) or 0)


class StudentProfileRepository(BaseRepository[StudentProfile]):
    """CRUD operations for student career profiles."""

    def __init__(self) -> None:
        super().__init__(StudentProfile)

    def get_by_user_id(self, db: Session, user_id: int) -> StudentProfile | None:
        stmt = select(StudentProfile).where(StudentProfile.user_id == user_id)
        return db.scalars(stmt).first()

    def upsert_for_user(self, db: Session, user_id: int, **fields: Any) -> StudentProfile:
        existing = self.get_by_user_id(db, user_id)
        if existing is None:
            return self.create(db, user_id=user_id, **fields)
        updated = self.update(db, existing.id, **fields)
        assert updated is not None
        return updated


class AptitudeTestRepository(BaseRepository[AptitudeTest]):
    """CRUD operations for aptitude tests."""

    def __init__(self) -> None:
        super().__init__(AptitudeTest)

    def list_by_category(self, db: Session, category: str) -> list[AptitudeTest]:
        stmt = select(AptitudeTest).where(AptitudeTest.category == category)
        return list(db.scalars(stmt).all())

    def list_filtered(
        self,
        db: Session,
        *,
        search: str | None = None,
        category: str | None = None,
        status: str | None = None,
    ) -> list[AptitudeTest]:
        stmt = select(AptitudeTest)
        if category and category != "All":
            stmt = stmt.where(AptitudeTest.category == category)
        if status and status != "All":
            stmt = stmt.where(AptitudeTest.status == status)
        if search and search.strip():
            term = f"%{search.strip()}%"
            stmt = stmt.where(
                or_(
                    AptitudeTest.title.ilike(term),
                    AptitudeTest.organizer.ilike(term),
                    AptitudeTest.stream.ilike(term),
                    AptitudeTest.eligibility.ilike(term),
                    AptitudeTest.summary.ilike(term),
                )
            )
        stmt = stmt.order_by(AptitudeTest.registration_deadline.asc().nullslast(), AptitudeTest.id.asc())
        return list(db.scalars(stmt).all())


class CourseRepository(BaseRepository[Course]):
    """CRUD operations for courses."""

    def __init__(self) -> None:
        super().__init__(Course)

    def list_by_level(self, db: Session, level: str) -> list[Course]:
        stmt = select(Course).where(Course.level == level)
        return list(db.scalars(stmt).all())

    def list_filtered(
        self,
        db: Session,
        *,
        search: str | None = None,
        level: str | None = None,
    ) -> list[Course]:
        stmt = select(Course)
        if level and level != "All":
            stmt = stmt.where(Course.level == level)
        if search and search.strip():
            term = f"%{search.strip()}%"
            stmt = stmt.where(
                or_(
                    Course.title.ilike(term),
                    Course.provider.ilike(term),
                    Course.eligibility.ilike(term),
                    Course.summary.ilike(term),
                )
            )
        stmt = stmt.order_by(Course.admission_deadline.asc().nullslast(), Course.id.asc())
        return list(db.scalars(stmt).all())


class ScholarshipRepository(BaseRepository[Scholarship]):
    """CRUD operations for scholarships."""

    def __init__(self) -> None:
        super().__init__(Scholarship)

    def list_open_after(self, db: Session, reference_date: date) -> list[Scholarship]:
        stmt = (
            select(Scholarship)
            .where(Scholarship.deadline >= reference_date)
            .order_by(Scholarship.deadline.asc())
        )
        return list(db.scalars(stmt).all())

    def list_filtered(
        self,
        db: Session,
        *,
        search: str | None = None,
        category: str | None = None,
    ) -> list[Scholarship]:
        stmt = select(Scholarship)
        if category and category != "All":
            stmt = stmt.where(Scholarship.category == category)
        if search and search.strip():
            term = f"%{search.strip()}%"
            stmt = stmt.where(
                or_(
                    Scholarship.title.ilike(term),
                    Scholarship.provider.ilike(term),
                    Scholarship.eligibility.ilike(term),
                    Scholarship.summary.ilike(term),
                )
            )
        stmt = stmt.order_by(Scholarship.deadline.asc().nullslast(), Scholarship.id.asc())
        return list(db.scalars(stmt).all())

    def list_upcoming_alerts(
        self,
        db: Session,
        *,
        reference_date: date,
        within_days: int = 45,
    ) -> list[Scholarship]:
        cutoff = reference_date + timedelta(days=within_days)
        stmt = (
            select(Scholarship)
            .where(Scholarship.deadline.is_not(None))
            .where(Scholarship.deadline >= reference_date)
            .where(Scholarship.deadline <= cutoff)
            .order_by(Scholarship.deadline.asc())
        )
        return list(db.scalars(stmt).all())


class PlacementRepository(BaseRepository[Placement]):
    """CRUD operations for placement listings."""

    def __init__(self) -> None:
        super().__init__(Placement)

    def list_by_job_type(self, db: Session, job_type: str) -> list[Placement]:
        stmt = select(Placement).where(Placement.job_type == job_type)
        return list(db.scalars(stmt).all())

    def list_filtered(
        self,
        db: Session,
        *,
        search: str | None = None,
        job_type: str | None = None,
        work_mode: str | None = None,
        skill: str | None = None,
    ) -> list[Placement]:
        stmt = select(Placement)
        if job_type and job_type != "All":
            stmt = stmt.where(Placement.job_type == job_type)
        if work_mode and work_mode != "All":
            stmt = stmt.where(Placement.work_mode == work_mode)
        if search and search.strip():
            term = f"%{search.strip()}%"
            stmt = stmt.where(
                or_(
                    Placement.role_title.ilike(term),
                    Placement.company_name.ilike(term),
                    Placement.location.ilike(term),
                    Placement.eligibility.ilike(term),
                    Placement.summary.ilike(term),
                )
            )
        stmt = stmt.order_by(Placement.application_deadline.asc().nullslast(), Placement.id.asc())
        rows = list(db.scalars(stmt).all())
        if skill and skill.strip():
            needle = skill.strip().lower()
            rows = [
                row
                for row in rows
                if any(needle in s.lower() for s in (row.required_skills or []))
            ]
        return rows


class ResumeRepository(BaseRepository[Resume]):
    """CRUD operations for uploaded resume metadata."""

    def __init__(self) -> None:
        super().__init__(Resume)

    def list_for_user(self, db: Session, user_id: int) -> list[Resume]:
        stmt = (
            select(Resume)
            .where(Resume.user_id == user_id)
            .order_by(Resume.uploaded_at.desc())
        )
        return list(db.scalars(stmt).all())


class CareerRecommendationRepository(BaseRepository[CareerRecommendation]):
    """CRUD operations for career recommendations."""

    def __init__(self) -> None:
        super().__init__(CareerRecommendation)

    def list_for_user(self, db: Session, user_id: int) -> list[CareerRecommendation]:
        stmt = (
            select(CareerRecommendation)
            .where(CareerRecommendation.user_id == user_id)
            .order_by(CareerRecommendation.match_score.desc())
        )
        return list(db.scalars(stmt).all())


class SavedOpportunityRepository(BaseRepository[SavedOpportunity]):
    """CRUD operations for student bookmarked listings."""

    def __init__(self) -> None:
        super().__init__(SavedOpportunity)

    def bookmark(
        self,
        db: Session,
        *,
        user_id: int,
        opportunity_type: str,
        target_id: int,
        notes: str | None = None,
    ) -> SavedOpportunity:
        column_name = SAVED_TARGET_COLUMNS.get(opportunity_type)
        if column_name is None:
            raise ValueError(f"Unsupported opportunity_type: {opportunity_type}")
        return self.create(
            db,
            user_id=user_id,
            opportunity_type=opportunity_type,
            notes=notes,
            **{column_name: target_id},
        )

    def list_for_user(self, db: Session, user_id: int) -> list[SavedOpportunity]:
        stmt = (
            select(SavedOpportunity)
            .where(SavedOpportunity.user_id == user_id)
            .order_by(SavedOpportunity.saved_at.desc())
        )
        return list(db.scalars(stmt).all())

    def find_by_target(
        self,
        db: Session,
        *,
        user_id: int,
        opportunity_type: str,
        target_id: int,
    ) -> SavedOpportunity | None:
        column_name = SAVED_TARGET_COLUMNS.get(opportunity_type)
        if column_name is None:
            raise ValueError(f"Unsupported opportunity_type: {opportunity_type}")
        col = getattr(SavedOpportunity, column_name)
        stmt = select(SavedOpportunity).where(
            SavedOpportunity.user_id == user_id,
            col == target_id,
        )
        return db.scalars(stmt).first()

    def remove_bookmark(
        self,
        db: Session,
        *,
        user_id: int,
        opportunity_type: str,
        target_id: int,
    ) -> bool:
        record = self.find_by_target(
            db,
            user_id=user_id,
            opportunity_type=opportunity_type,
            target_id=target_id,
        )
        if record is None:
            return False
        db.delete(record)
        db.commit()
        return True


class NotificationRepository(BaseRepository[Notification]):
    """CRUD operations for student deadline and guidance alerts."""

    def __init__(self) -> None:
        super().__init__(Notification)

    def list_for_user(
        self, db: Session, user_id: int, *, unread_only: bool = False
    ) -> list[Notification]:
        stmt = select(Notification).where(Notification.user_id == user_id)
        if unread_only:
            stmt = stmt.where(Notification.is_read.is_(False))
        stmt = stmt.order_by(Notification.created_at.desc())
        return list(db.scalars(stmt).all())

    def mark_as_read(self, db: Session, notification_id: int) -> Notification | None:
        return self.update(db, notification_id, is_read=True)


user_repo = UserRepository()
profile_repo = StudentProfileRepository()
aptitude_test_repo = AptitudeTestRepository()
course_repo = CourseRepository()
scholarship_repo = ScholarshipRepository()
placement_repo = PlacementRepository()
resume_repo = ResumeRepository()
recommendation_repo = CareerRecommendationRepository()
saved_opportunity_repo = SavedOpportunityRepository()
notification_repo = NotificationRepository()
