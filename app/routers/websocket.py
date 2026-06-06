from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.core.websocket_manager import wsManager
from app.services.translation import translation_history

router = APIRouter(tags=["websocket"])


@router.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await wsManager.connect(ws)
    try:
        # Send the last 10 translations to the newly connected client
        for item in translation_history[-10:]:
            await ws.send_json(item)

        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        wsManager.disconnect(ws)
