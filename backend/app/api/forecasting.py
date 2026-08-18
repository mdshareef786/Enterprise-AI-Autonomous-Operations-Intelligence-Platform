from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.dependencies import (
    get_current_user,
    get_database,
)
from app.ml.forecasting.forecast_service import (
    generate_forecast,
)
from app.models.user import User
from app.schemas.forecasting import (
    ForecastResponse,
)


router = APIRouter(
    prefix="/forecasting",
    tags=["Forecasting"],
)


@router.get(
    "/device/{device_id}",
    response_model=ForecastResponse,
)
def forecast_device(
    device_id: int,
    horizon_hours: int = 24,
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(
        get_database
    ),
):

    try:

        return generate_forecast(
            db=db,
            organization_id=current_user.organization_id,
            device_id=device_id,
            horizon_hours=horizon_hours,
        )

    except ValueError as exc:

        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )