from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_student
from app.models.aster_models import User
from app.schemas.guidance import CareerGuidanceResponse
from app.services.career_recommender import generate_career_guidance

router = APIRouter(prefix="/api/v1/guidance", tags=["Career Guidance"])


@router.get("/recommendations", response_model=CareerGuidanceResponse)
def get_career_recommendations(
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
) -> CareerGuidanceResponse:
    """Analyze student profile and resume to generate career recommendations and a roadmap."""
    report = generate_career_guidance(db, current_user)
    return CareerGuidanceResponse.model_validate(report)
