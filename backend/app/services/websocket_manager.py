from collections import defaultdict

from fastapi import WebSocket


class WebSocketManager:

    def __init__(self):
        self.connections: dict[int, set[WebSocket]] = (
            defaultdict(set)
        )

    async def connect(
        self,
        websocket: WebSocket,
        organization_id: int,
    ):
        await websocket.accept()

        self.connections[
            organization_id
        ].add(websocket)

    def disconnect(
        self,
        websocket: WebSocket,
        organization_id: int,
    ):
        connections = self.connections.get(
            organization_id
        )

        if not connections:
            return

        connections.discard(websocket)

        if not connections:
            self.connections.pop(
                organization_id,
                None,
            )

    async def broadcast(
        self,
        message: dict,
        organization_id: int,
    ):
        connections = self.connections.get(
            organization_id,
            set(),
        )

        disconnected = []

        for websocket in list(connections):

            try:

                await websocket.send_json(
                    message
                )

            except Exception:

                disconnected.append(
                    websocket
                )

        for websocket in disconnected:

            self.disconnect(
                websocket=websocket,
                organization_id=organization_id,
            )


websocket_manager = WebSocketManager()