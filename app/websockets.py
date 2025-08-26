
from typing import Dict, List
from fastapi import WebSocket, WebSocketDisconnect
from .roles import Role

class ConnectionManager:
    def __init__(self):
        self.clients: Dict[int, WebSocket] = {}
        self.workers: Dict[int, WebSocket] = {}

    async def connect(self, user_id: int, role: Role, websocket: WebSocket):
        await websocket.accept()
        if role == Role.worker:
            self.workers[user_id] = websocket
        else:
            self.clients[user_id] = websocket

    def disconnect(self, user_id: int, role: Role):
        if role == Role.worker:
            self.workers.pop(user_id, None)
        else:
            self.clients.pop(user_id, None)

    async def send_to_client(self, user_id: int, message: dict):
        ws = self.clients.get(user_id)
        if ws:
            await ws.send_json(message)

    async def broadcast_to_workers(self, worker_ids: List[int], message: dict):
        for wid in worker_ids:
            ws = self.workers.get(wid)
            if ws:
                await ws.send_json(message)

manager = ConnectionManager()
