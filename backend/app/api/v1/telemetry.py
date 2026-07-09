from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import asyncio
import random
import json
import time

router = APIRouter()

@router.websocket("/stream")
async def websocket_telemetry(websocket: WebSocket):
    await websocket.accept()
    base_glucose = 95.0
    try:
        while True:
            # Fluctuación aleatoria pero natural de la glucosa base en mg/dL
            base_glucose += random.uniform(-1.5, 1.8)
            # Mantenerla en rangos realistas (70 - 140 mg/dL)
            if base_glucose < 75: base_glucose = 75
            if base_glucose > 135: base_glucose = 135
            
            payload = {
                "metric": "glucose_mg_dl",
                "value": round(base_glucose, 1),
                "timestamp": int(time.time() * 1000) # milliseconds
            }
            await websocket.send_text(json.dumps(payload))
            await asyncio.sleep(1.5) # Empujar datos cada 1.5 segundos
    except WebSocketDisconnect:
        print("Cliente de telemetría desconectado")
