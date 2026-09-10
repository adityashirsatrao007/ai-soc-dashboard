"""WebSocket routes for real-time updates."""

import json

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.core.security import decode_access_token

router = APIRouter()

connected_clients: list[WebSocket] = []


async def broadcast(message: dict):
    disconnected = []
    for client in connected_clients:
        try:
            await client.send_json(message)
        except Exception:
            disconnected.append(client)
    for client in disconnected:
        connected_clients.remove(client)


@router.websocket("/alerts")
async def alert_stream(websocket: WebSocket):
    # Authenticate WebSocket connection
    token = websocket.query_params.get("token")
    if not token:
        await websocket.close(code=4001, reason="Missing authentication token")
        return

    payload = decode_access_token(token)
    if payload is None:
        await websocket.close(code=4001, reason="Invalid or expired token")
        return

    await websocket.accept()
    connected_clients.append(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        if websocket in connected_clients:
            connected_clients.remove(websocket)


@router.websocket("/logs")
async def log_stream(websocket: WebSocket):
    # Authenticate WebSocket connection
    token = websocket.query_params.get("token")
    if not token:
        await websocket.close(code=4001, reason="Missing authentication token")
        return

    payload = decode_access_token(token)
    if payload is None:
        await websocket.close(code=4001, reason="Invalid or expired token")
        return

    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        pass
