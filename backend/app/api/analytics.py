from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import (
    get_current_user,
    get_database,
)
from app.models.user import User
from app.schemas.analytics import OverallAnalyticsResponse
from app.services.analytics_service import (
    get_overall_analytics,
)


router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"],
)


@router.get(
    "/overview",
    response_model=OverallAnalyticsResponse,
)
def analytics_overview(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_database),
):
    return get_overall_analytics(
        db=db,
        organization_id=current_user.organization_id,
    )