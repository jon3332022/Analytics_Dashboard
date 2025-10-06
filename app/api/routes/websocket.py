"""
WebSocket router for real-time updates.
"""
import json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from app.infrastructure.websocket import ws_manager
from app.core.logging import logger


router = APIRouter(prefix="/ws", tags=["websocket"])


@router.websocket("/metrics")
async def websocket_metrics(websocket: WebSocket):
    """WebSocket endpoint for real-time metrics updates."""
    await ws_manager.connect(websocket, "metrics")
    
    try:
        # Send initial connection message
        await ws_manager.send_json({
            "type": "connection",
            "status": "connected",
            "channel": "metrics"
        }, websocket)
        
        # Keep connection alive and listen for messages
        while True:
            data = await websocket.receive_text()
            
            # Handle client messages (e.g., subscription updates)
            try:
                message = json.loads(data)
                if message.get("type") == "ping":
                    await ws_manager.send_json({"type": "pong"}, websocket)
            except json.JSONDecodeError:
                logger.warning(f"Invalid JSON received: {data}")
    
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket, "metrics")
        logger.info("WebSocket disconnected from metrics channel")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        ws_manager.disconnect(websocket, "metrics")


@router.websocket("/dashboards/{dashboard_id}")
async def websocket_dashboard(websocket: WebSocket, dashboard_id: str):
    """WebSocket endpoint for specific dashboard updates."""
    channel = f"dashboard:{dashboard_id}"
    await ws_manager.connect(websocket, channel)
    
    try:
        await ws_manager.send_json({
            "type": "connection",
            "status": "connected",
            "channel": channel,
            "dashboard_id": dashboard_id
        }, websocket)
        
        while True:
            data = await websocket.receive_text()
            
            try:
                message = json.loads(data)
                if message.get("type") == "ping":
                    await ws_manager.send_json({"type": "pong"}, websocket)
            except json.JSONDecodeError:
                logger.warning(f"Invalid JSON received: {data}")
    
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket, channel)
        logger.info(f"WebSocket disconnected from {channel}")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        ws_manager.disconnect(websocket, channel)
