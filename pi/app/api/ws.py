"""Eventos en vivo.

El navegador no permite enviar cabeceras en un WebSocket, y un token en la URL
queda en los logs: por eso el cliente lo manda como primer mensaje.
"""

import asyncio

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from .auth import token_matches

router = APIRouter()

UNAUTHORIZED = 4401


class Hub:
    def __init__(self) -> None:
        self._clients: set[WebSocket] = set()

    def add(self, socket: WebSocket) -> None:
        self._clients.add(socket)

    def remove(self, socket: WebSocket) -> None:
        self._clients.discard(socket)

    async def broadcast(self, message: dict) -> None:
        async def send(socket: WebSocket) -> None:
            try:
                await asyncio.wait_for(socket.send_json(message), timeout=2)
            except Exception:
                self.remove(socket)

        await asyncio.gather(*(send(s) for s in list(self._clients)))


@router.websocket("/ws")
async def live(socket: WebSocket) -> None:
    await socket.accept()
    expected = socket.app.state.config.api_token
    try:
        message = await asyncio.wait_for(socket.receive_json(), timeout=5)
        token = message["token"] if message.get("type") == "auth" else ""
        if not token_matches(str(token), expected):
            await socket.close(UNAUTHORIZED)
            return
    except WebSocketDisconnect:
        return
    except (asyncio.TimeoutError, ValueError, KeyError, AttributeError):
        await socket.close(UNAUTHORIZED)
        return

    monitor = socket.app.state.monitor
    await socket.send_json({"type": "status", "status": monitor.status()})
    monitor.hub.add(socket)
    try:
        while True:
            await socket.receive_text()  # solo para notar la desconexión
    except WebSocketDisconnect:
        pass
    finally:
        monitor.hub.remove(socket)
