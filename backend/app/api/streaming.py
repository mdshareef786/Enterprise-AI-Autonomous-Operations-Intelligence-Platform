from fastapi import APIRouter

from app.schemas.streaming import (
    StreamEventCreate,
    StreamEventResponse,
)

from app.services.streaming_service import (
    StreamingService,
)


router = APIRouter(
    prefix="/stream",
    tags=["Real-Time Streaming"],
)


@router.post(
    "/events",
    response_model=StreamEventResponse,
)
async def ingest_event(
    event: StreamEventCreate,
):

    result = StreamingService.process_event(
        event
    )

    return result