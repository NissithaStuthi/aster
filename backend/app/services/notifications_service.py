from datetime import date, timedelta
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.crud import notification_repo
from app.models.aster_models import AptitudeTest, Notification, Scholarship, User


def sync_student_notifications(
    db: Session,
    *,
    user: User,
    upcoming_scholarships: list[Scholarship],
    upcoming_tests: list[AptitudeTest],
    top_role_name: str | None,
) -> list[Notification]:
    """Ensure timely deadline and guidance alerts exist in notifications without duplicates."""
    existing = notification_repo.list_for_user(db, user.id)
    existing_keys = {(n.notification_type, n.title) for n in existing}
    today = date.today()
    cutoff = today + timedelta(days=30)

    for sch in upcoming_scholarships:
        if sch.deadline and today <= sch.deadline <= cutoff:
            title = f"Scholarship Deadline: {sch.title}"
            if ("scholarship_deadline", title) not in existing_keys:
                days_left = (sch.deadline - today).days
                notification_repo.create(
                    db,
                    user_id=user.id,
                    title=title,
                    message=f"{sch.provider} ({sch.amount}) closes in {days_left} days on {sch.deadline}.",
                    notification_type="scholarship_deadline",
                    scholarship_id=sch.id,
                    due_date=sch.deadline,
                )
                existing_keys.add(("scholarship_deadline", title))

    for test in upcoming_tests:
        if test.registration_deadline and today <= test.registration_deadline <= cutoff:
            title = f"Exam Registration: {test.title}"
            if ("exam_alert", title) not in existing_keys:
                days_left = (test.registration_deadline - today).days
                notification_repo.create(
                    db,
                    user_id=user.id,
                    title=title,
                    message=f"Registration closes in {days_left} days ({test.registration_deadline}).",
                    notification_type="exam_alert",
                    aptitude_test_id=test.id,
                    due_date=test.registration_deadline,
                )
                existing_keys.add(("exam_alert", title))

    if top_role_name:
        title = f"Top Role Match: {top_role_name}"
        if ("recommendation", title) not in existing_keys:
            notification_repo.create(
                db,
                user_id=user.id,
                title=title,
                message=f"Your profile and skills align strongly with {top_role_name}. Review your roadmap.",
                notification_type="recommendation",
            )

    return notification_repo.list_for_user(db, user.id)


def mark_all_notifications_read(db: Session, user_id: int) -> int:
    """Mark all unread notifications for the user as read and return updated count."""
    stmt = (
        update(Notification)
        .where(Notification.user_id == user_id, Notification.is_read.is_(False))
        .values(is_read=True)
    )
    result = db.execute(stmt)
    db.commit()
    return int(result.rowcount or 0)


def get_unread_count(db: Session, user_id: int) -> int:
    stmt = select(Notification).where(
        Notification.user_id == user_id, Notification.is_read.is_(False)
    )
    return len(list(db.scalars(stmt).all()))
