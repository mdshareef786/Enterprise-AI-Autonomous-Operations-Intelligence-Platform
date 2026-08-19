from datetime import datetime

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from jose import JWTError

from app.core.security import decode_access_token


router = APIRouter(
    tags=["WebSocket"],
)


class ConnectionManager:

    def __init__(self):
        self.active_connections: dict[int, list[WebSocket]] = {}

    async def connect(
        self,
        device_id: int,
        websocket: WebSocket,
    ):
        await websocket.accept()

        self.active_connections.setdefault(
            device_id,
            [],
        ).append(websocket)

    def disconnect(
        self,
        device_id: int,
        websocket: WebSocket,
    ):
        connections = self.active_connections.get(
            device_id,
            [],
        )

        if websocket in connections:
            connections.remove(websocket)

        if not connections:
            self.active_connections.pop(
                device_id,
                None,
            )

    async def send_to_device(
        self,
        device_id: int,
        message: dict,
    ):
        connections = self.active_connections.get(
            device_id,
            [],
        )

        disconnected = []

        for websocket in connections:
            try:
                await websocket.send_json(message)

            except Exception:
                disconnected.append(websocket)

        for websocket in disconnected:
            self.disconnect(
                device_id,
                websocket,
            )


manager = ConnectionManager()


def authenticate_websocket(token: str):

    if not token:
        return None

    payload = decode_access_token(token)

    if not payload:
        return None

    user_id = payload.get("sub")

    organization_id = payload.get(
        "organization_id"
    )

    if not user_id or not organization_id:
        return None

    try:
        return {
            "user_id": int(user_id),
            "organization_id": int(
                organization_id
            ),
            "role": payload.get("role"),
        }

    except (TypeError, ValueError):
        return None


@router.websocket(
    "/ws/device/{device_id}"
)
async def device_websocket(
    websocket: WebSocket,
    device_id: int,
):

    token = websocket.query_params.get(
        "token"
    )

    user = authenticate_websocket(token)

    if not user:

        await websocket.close(
            code=1008,
            reason="Invalid or expired authentication token",
        )

        return

    await manager.connect(
        device_id,
        websocket,
    )

    try:

        await websocket.send_json(
            {
                "event": "connection_established",
                "device_id": device_id,
                "user_id": user["user_id"],
                "organization_id": user[
                    "organization_id"
                ],
                "timestamp": datetime.utcnow().isoformat(),
                "message": (
                    "Real-time device connection "
                    "established successfully."
                ),
            }
        )

        while True:

            data = await websocket.receive_json()

            event = data.get(
                "event",
                "client_message",
            )

            await websocket.send_json(
                {
                    "event": "message_received",
                    "device_id": device_id,
                    "message_type": event,
                    "timestamp": datetime.utcnow().isoformat(),
                }
            )

    except WebSocketDisconnect:

        manager.disconnect(
            device_id,
            websocket,
        )

    except Exception:

        manager.disconnect(
            device_id,
            websocket,
        )