from fastapi import WebSocket


class WebSocketManager:
    """Manage WebSocket connections and broadcasting messages to connected clients."""

    def __init__(self):
        self.clients: list[WebSocket] = []

    async def connect(self, ws: WebSocket):
        await ws.accept()
        self.clients.append(ws)

    def disconnect(self, ws: WebSocket):
        if ws in self.clients:
            self.clients.remove(ws)

    async def broadcast(self, dados: dict):
        """Send data to all connected clients."""
        disconnecteds = []
        for client in self.clients:
            try:
                await client.send_json(dados)
            except Exception:
                disconnecteds.append(client)
        for c in disconnecteds:
            self.disconnect(c)


# Global instance of WebSocketManager to be used across the application
wsManager = WebSocketManager()
