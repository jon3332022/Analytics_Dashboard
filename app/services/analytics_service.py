"""
Analytics service for data ingestion and metrics aggregation.
"""
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from sqlalchemy import func, select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from app.domain.entities import AnalyticsEventEntity, DashboardMetrics
from app.db.models import AnalyticsEvent, UserSession, EventType
from app.infrastructure.cache import redis_service
from app.infrastructure.websocket import ws_manager
from app.core.logging import logger


class AnalyticsService:
    """Service for analytics data processing and aggregation."""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def ingest_event(self, event_data: Dict[str, Any]) -> AnalyticsEventEntity:
        """Ingest a single analytics event."""
        event = AnalyticsEvent(
            event_type=EventType(event_data["event_type"]),
            user_id=event_data.get("user_id"),
            session_id=event_data["session_id"],
            page_url=event_data.get("page_url"),
            referrer=event_data.get("referrer"),
            user_agent=event_data.get("user_agent"),
            ip_address=event_data.get("ip_address"),
            country=event_data.get("country"),
            city=event_data.get("city"),
            device_type=event_data.get("device_type"),
            browser=event_data.get("browser"),
            os=event_data.get("os"),
            event_properties=event_data.get("event_properties", {}),
            timestamp=datetime.utcnow(),
        )
        
        self.session.add(event)
        await self.session.flush()
        await self.session.refresh(event)
        
        # Invalidate cache
        await redis_service.delete("dashboard:metrics:real_time")
        
        # Broadcast to WebSocket clients
        await ws_manager.publish_update("metrics", {
            "type": "event",
            "event_type": event.event_type.value,
            "timestamp": event.timestamp.isoformat(),
        })
        
        logger.info(f"Ingested event: {event.event_type.value} for session {event.session_id}")
        
        return AnalyticsEventEntity(
            id=event.id,
            event_type=event.event_type.value,
            user_id=event.user_id,
            session_id=event.session_id,
            page_url=event.page_url,
            referrer=event.referrer,
            user_agent=event.user_agent,
            ip_address=event.ip_address,
            country=event.country,
            city=event.city,
            device_type=event.device_type,
            browser=event.browser,
            os=event.os,
            event_properties=event.event_properties,
            timestamp=event.timestamp,
            processed=event.processed,
        )
    
    async def ingest_batch(self, events_data: List[Dict[str, Any]]) -> List[AnalyticsEventEntity]:
        """Ingest multiple events in batch."""
        events = []
        for event_data in events_data:
            event = AnalyticsEvent(
                event_type=EventType(event_data["event_type"]),
                user_id=event_data.get("user_id"),
                session_id=event_data["session_id"],
                page_url=event_data.get("page_url"),
                referrer=event_data.get("referrer"),
                user_agent=event_data.get("user_agent"),
                ip_address=event_data.get("ip_address"),
                country=event_data.get("country"),
                city=event_data.get("city"),
                device_type=event_data.get("device_type"),
                browser=event_data.get("browser"),
                os=event_data.get("os"),
                event_properties=event_data.get("event_properties", {}),
                timestamp=datetime.utcnow(),
            )
            events.append(event)
        
        self.session.add_all(events)
        await self.session.flush()
        
        # Invalidate cache
        await redis_service.delete("dashboard:metrics:real_time")
        
        logger.info(f"Ingested batch of {len(events)} events")
        
        return [
            AnalyticsEventEntity(
                id=e.id,
                event_type=e.event_type.value,
                user_id=e.user_id,
                session_id=e.session_id,
                page_url=e.page_url,
                referrer=e.referrer,
                user_agent=e.user_agent,
                ip_address=e.ip_address,
                country=e.country,
                city=e.city,
                device_type=e.device_type,
                browser=e.browser,
                os=e.os,
                event_properties=e.event_properties,
                timestamp=e.timestamp,
                processed=e.processed,
            )
            for e in events
        ]
    
    async def get_real_time_metrics(self) -> DashboardMetrics:
        """Get real-time dashboard metrics."""
        # Try cache first
        cached = await redis_service.get_json("dashboard:metrics:real_time")
        if cached:
            return DashboardMetrics(**cached)
        
        # Calculate metrics from last 24 hours
        time_threshold = datetime.utcnow() - timedelta(hours=24)
        
        # Total unique users
        user_count = await self.session.execute(
            select(func.count(func.distinct(AnalyticsEvent.user_id)))
            .where(AnalyticsEvent.timestamp >= time_threshold)
            .where(AnalyticsEvent.user_id.isnot(None))
        )
        total_users = user_count.scalar() or 0
        
        # Active sessions
        active_sessions_count = await self.session.execute(
            select(func.count(UserSession.id))
            .where(UserSession.ended_at.is_(None))
        )
        active_sessions = active_sessions_count.scalar() or 0
        
        # Total page views
        page_views = await self.session.execute(
            select(func.count(AnalyticsEvent.id))
            .where(AnalyticsEvent.event_type == EventType.PAGE_VIEW)
            .where(AnalyticsEvent.timestamp >= time_threshold)
        )
        total_page_views = page_views.scalar() or 0
        
        # Total events
        events_count = await self.session.execute(
            select(func.count(AnalyticsEvent.id))
            .where(AnalyticsEvent.timestamp >= time_threshold)
        )
        total_events = events_count.scalar() or 0
        
        # Conversion rate
        conversions = await self.session.execute(
            select(func.count(AnalyticsEvent.id))
            .where(AnalyticsEvent.event_type == EventType.CONVERSION)
            .where(AnalyticsEvent.timestamp >= time_threshold)
        )
        total_conversions = conversions.scalar() or 0
        conversion_rate = (total_conversions / total_users * 100) if total_users > 0 else 0.0
        
        # Average session duration
        avg_duration = await self.session.execute(
            select(func.avg(UserSession.duration_seconds))
            .where(UserSession.duration_seconds.isnot(None))
            .where(UserSession.started_at >= time_threshold)
        )
        avg_session_duration = float(avg_duration.scalar() or 0.0)
        
        metrics = DashboardMetrics(
            total_users=total_users,
            active_sessions=active_sessions,
            total_page_views=total_page_views,
            total_events=total_events,
            conversion_rate=round(conversion_rate, 2),
            avg_session_duration=round(avg_session_duration, 2),
            bounce_rate=0.0,  # Simplified
            top_pages=[],
            traffic_by_source={},
            device_breakdown={},
            geographic_distribution={},
            time_series_data=[],
        )
        
        # Cache for 1 minute
        await redis_service.set_json("dashboard:metrics:real_time", metrics.__dict__, ttl=60)
        
        return metrics
