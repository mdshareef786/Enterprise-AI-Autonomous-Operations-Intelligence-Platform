from pydantic import BaseModel


class OverallAnalyticsResponse(BaseModel):
    total_records: int
    total_consumption: float
    average_consumption: float
    maximum_consumption: float
    minimum_consumption: float