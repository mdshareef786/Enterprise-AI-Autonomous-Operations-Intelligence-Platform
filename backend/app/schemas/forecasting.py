from datetime import datetime

from pydantic import BaseModel


class ForecastPoint(BaseModel):
    timestamp: datetime
    predicted_value: float
    lower_bound: float
    upper_bound: float


class ForecastResponse(BaseModel):
    device_id: int
    horizon_hours: int
    model: str
    historical_points: int
    forecast_points: int
    forecast: list[ForecastPoint]