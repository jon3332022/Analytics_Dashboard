"""
WebSocket connection manager for real-time updates.
"""
import json
from typing import Dict, Set, Any
from fastapi import WebSocket, WebSocketDisconnect
from app.core.logging import logger
from app.infrastructure.cache import redis_service


class WebSocketManager:
    """Manage WebSocket connections and broadcasts."""
    
    def __init__(self) -> None:
        # Store active connections by channel
        self.active_connections: Dict[str, Set[WebSocket]] = {}
        self._redis_listener_task = None
    
    async def connect(self, websocket: WebSocket, channel: str = "default") -> None:
        """Accept and register a WebSocket connection."""
        await websocket.accept()
        
        if channel not in self.active_connections:
            self.active_connections[channel] = set()
        
        self.active_connections[channel].add(websocket)
        logger.info(f"WebSocket connected to channel: {channel}. Total: {len(self.active_connections[channel])}")
    
    def disconnect(self, websocket: WebSocket, channel: str = "default") -> None:
        """Remove a WebSocket connection."""
        if channel in self.active_connections:
            self.active_connections[channel].discard(websocket)
            logger.info(f"WebSocket disconnected from channel: {channel}. Remaining: {len(self.active_connections[channel])}")
            
            # Clean up empty channels
            if not self.active_connections[channel]:
                del self.active_connections[channel]
    
    async def send_personal_message(self, message: str, websocket: WebSocket) -> None:
        """Send message to specific WebSocket."""
        try:
            await websocket.send_text(message)
        except WebSocketDisconnect:
            logger.warning("WebSocket disconnected during send")
        except Exception as e:
            logger.error(f"Error sending WebSocket message: {e}")
    
    async def send_json(self, data: Any, websocket: WebSocket) -> None:
        """Send JSON data to specific WebSocket."""
        try:
            await websocket.send_json(data)
        except WebSocketDisconnect:
            logger.warning("WebSocket disconnected during JSON send")
        except Exception as e:
            logger.error(f"Error sending WebSocket JSON: {e}")
    
    async def broadcast(self, message: str, channel: str = "default") -> None:
        """Broadcast message to all connections in a channel."""
        if channel not in self.active_connections:
            return
        
        disconnected = set()
        for connection in self.active_connections[channel]:
            try:
                await connection.send_text(message)
            except WebSocketDisconnect:
                disconnected.add(connection)
            except Exception as e:
                logger.error(f"Error broadcasting to WebSocket: {e}")
                disconnected.add(connection)
        
        # Remove disconnected WebSockets
        for connection in disconnected:
            self.disconnect(connection, channel)
    
    async def broadcast_json(self, data: Any, channel: str = "default") -> None:
        """Broadcast JSON data to all connections in a channel."""
        if channel not in self.active_connections:
            return
        
        disconnected = set()
        for connection in self.active_connections[channel]:
            try:
                await connection.send_json(data)
            except WebSocketDisconnect:
                disconnected.add(connection)
            except Exception as e:
                logger.error(f"Error broadcasting JSON to WebSocket: {e}")
                disconnected.add(connection)
        
        # Remove disconnected WebSockets
        for connection in disconnected:
            self.disconnect(connection, channel)
    
    async def broadcast_to_all_channels(self, message: str) -> None:
        """Broadcast message to all channels."""
        for channel in list(self.active_connections.keys()):
            await self.broadcast(message, channel)
    
    async def get_connection_count(self, channel: str = "default") -> int:
        """Get number of active connections in a channel."""
        return len(self.active_connections.get(channel, set()))
    
    async def get_total_connections(self) -> int:
        """Get total number of active connections across all channels."""
        return sum(len(connections) for connections in self.active_connections.values())
    
    async def publish_update(self, channel: str, data: Any) -> None:
        """Publish update via Redis and broadcast to WebSockets."""
        # Publish to Redis for multi-instance support
        message = json.dumps(data) if not isinstance(data, str) else data
        await redis_service.publish(f"ws:{channel}", message)
        
        # Broadcast directly to connected clients
        await self.broadcast_json(data, channel)
    
    async def start_redis_listener(self) -> None:
        """Start listening to Redis pub/sub for cross-instance updates."""
        try:
            pubsub = await redis_service.subscribe("ws:*")
            if pubsub:
                logger.info("Started Redis WebSocket listener")
                async for message in pubsub.listen():
                    if message["type"] == "message":
                        channel = message["channel"].replace("ws:", "")
                        data = json.loads(message["data"])
                        await self.broadcast_json(data, channel)
        except Exception as e:
            logger.error(f"Error in Redis WebSocket listener: {e}")


# Global WebSocket manager
ws_manager = WebSocketManager()
