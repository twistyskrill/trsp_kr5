import os

from fastapi import FastAPI, WebSocket, WebSocketDisconnect

from app.routers import admin, tasks, users
from app.schemas import HealthResponse, RoomUsersResponse, WsErrorMessage, WsMessageIn, WsUserEvent
from app.storage import ROOM_MANAGER

app = FastAPI(
    title="KR5 FastAPI App",
    openapi_tags=[
        {"name": "tasks", "description": "Task management routes"},
        {"name": "users", "description": "User routes"},
        {"name": "admin", "description": "Admin routes"},
    ],
)

app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)


@app.get("/health", response_model=HealthResponse)
def health() -> dict[str, str]:
    return {"status": "ok", "env": os.getenv("APP_ENV", "local")}


@app.get("/rooms/{room_id}/users", response_model=RoomUsersResponse)
def get_room_users(room_id: str) -> dict[str, object]:
    return {"room_id": room_id, "users": ROOM_MANAGER.get_users(room_id)}


@app.websocket("/ws/rooms/{room_id}")
async def websocket_room(room_id: str, websocket: WebSocket) -> None:
    username = websocket.query_params.get("username", "")
    if not username.strip():
        await websocket.close(code=1008)
        return

    await ROOM_MANAGER.connect(room_id=room_id, username=username, websocket=websocket)
    await ROOM_MANAGER.broadcast(
        room_id,
        WsUserEvent(type="user_joined", room_id=room_id, username=username).model_dump(),
    )

    try:
        while True:
            payload = WsMessageIn.model_validate(await websocket.receive_json())
            if payload.type != "message":
                continue

            if len(payload.text) > 300:
                await websocket.send_json(WsErrorMessage(detail="Message is too long").model_dump())
                continue

            await ROOM_MANAGER.broadcast(
                room_id,
                {
                    "type": "message",
                    "room_id": room_id,
                    "username": username,
                    "text": payload.text,
                },
            )
    except WebSocketDisconnect:
        ROOM_MANAGER.disconnect(room_id=room_id, username=username, websocket=websocket)
