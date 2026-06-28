import asyncio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import logging
import json

logger = logging.getLogger(__name__)

router = APIRouter()

class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

manager = ConnectionManager()

@router.websocket("/ingest/{job_id}")
async def ingestion_stream(websocket: WebSocket, job_id: str):
    await manager.connect(websocket)
    try:
        # Mock streaming some progress
        for step in ["extracting_entities", "embedding", "building_graph", "completed"]:
             await asyncio.sleep(0.5)
             await manager.send_personal_message(json.dumps({
                 "step": step,
                 "progress": 0.5,
                 "job_id": job_id
             }), websocket)
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        
@router.websocket("/query")
async def query_stream(websocket: WebSocket):
    await manager.connect(websocket)
    try:
         while True:
             data = await websocket.receive_text()
             await manager.send_personal_message(json.dumps({"step": "entity_extraction", "entities": ["X"]}), websocket)
             await asyncio.sleep(0.5)
             await manager.send_personal_message(json.dumps({"step": "generating", "tokens": 150}), websocket)
             
    except WebSocketDisconnect:
         manager.disconnect(websocket)
