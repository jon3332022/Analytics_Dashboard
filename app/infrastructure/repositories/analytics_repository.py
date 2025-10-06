"""
Analytics event repository implementation.
"""
from typing import List, Optional
from datetime import datetime
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from app.domain.entities import AnalyticsEventEntity
from app.domain.repositories import IAnalyticsEventRepository
from app.db.models import AnalyticsEvent, EventType


class AnalyticsEventRepository(IAnalyticsEventRepository):
    """Analytics event repository implementation."""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    def _to_entity(self, model: AnalyticsEvent) -> AnalyticsEventEntity:
        """Convert database model to domain entity."""
        return AnalyticsEventEntity(
            id=model.id,
            event_type=model.event_type.value,
            user_id=model.user_id,
            session_id=model.session_id,
            page_url=model.page_url,
            referrer=model.referrer,
            user_agent=model.user_agent,
            ip_address=model.ip_address,
            country=model.country,
            city=model.city,
            device_type=model.device_type,
            browser=model.browser,
            os=model.os,
            event_properties=model.event_properties or {},
            timestamp=model.timestamp,
            processed=model.processed,
        )
    
    def _to_model(self, entity: AnalyticsEventEntity) -> AnalyticsEvent:
        """Convert domain entity to database model."""
        return AnalyticsEvent(
            id=entity.id,
            event_type=EventType(entity.event_type),
            user_id=entity.user_id,
            session_id=entity.session_id,
            page_url=entity.page_url,
            referrer=entity.referrer,
            user_agent=entity.user_agent,
            ip_address=entity.ip_address,
            country=entity.country,
            city=entity.city,
            device_type=entity.device_type,
            browser=entity.browser,
            os=entity.os,
            event_properties=entity.event_properties,
            timestamp=entity.timestamp,
            processed=entity.processed,
        )
    
    async def create(self, event: AnalyticsEventEntity) -> AnalyticsEventEntity:
        """Create a new analytics event."""
        db_event = self._to_model(event)
        self.session.add(db_event)
        await self.session.flush()
        await self.session.refresh(db_event)
        return self._to_entity(db_event)
    
    async def create_batch(self, events: List[AnalyticsEventEntity]) -> List[AnalyticsEventEntity]:
        """Create multiple events in batch."""
        db_events = [self._to_model(event) for event in events]
        self.session.add_all(db_events)
        await self.session.flush()
        
        for db_event in db_events:
            await self.session.refresh(db_event)
        
        return [self._to_entity(event) for event in db_events]
    
    async def get_by_id(self, event_id: int) -> Optional[AnalyticsEventEntity]:
        """Get event by ID."""
        result = await self.session.execute(
            select(AnalyticsEvent).where(AnalyticsEvent.id == event_id)
        )
        event = result.scalar_one_or_none()
        return self._to_entity(event) if event else None
    
    async def get_by_session(self, session_id: str) -> List[AnalyticsEventEntity]:
        """Get events by session ID."""
        result = await self.session.execute(
            select(AnalyticsEvent)
            .where(AnalyticsEvent.session_id == session_id)
            .order_by(AnalyticsEvent.timestamp)
        )
        events = result.scalars().all()
        return [self._to_entity(event) for event in events]
    
    async def get_by_user(
        self, 
        user_id: str, 
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> List[AnalyticsEventEntity]:
        """Get events by user ID with optional date filtering."""
        query = select(AnalyticsEvent).where(AnalyticsEvent.user_id == user_id)
        
        if start_date:
            query = query.where(AnalyticsEvent.timestamp >= start_date)
        if end_date:
            query = query.where(AnalyticsEvent.timestamp <= end_date)
        
        query = query.order_by(AnalyticsEvent.timestamp.desc())
        
        result = await self.session.execute(query)
        events = result.scalars().all()
        return [self._to_entity(event) for event in events]
    
    async def get_unprocessed(self, limit: int = 1000) -> List[AnalyticsEventEntity]:
        """Get unprocessed events."""
        result = await self.session.execute(
            select(AnalyticsEvent)
            .where(AnalyticsEvent.processed == False)
            .order_by(AnalyticsEvent.timestamp)
            .limit(limit)
        )
        events = result.scalars().all()
        return [self._to_entity(event) for event in events]
    
    async def mark_processed(self, event_ids: List[int]) -> bool:
        """Mark events as processed."""
        await self.session.execute(
            update(AnalyticsEvent)
            .where(AnalyticsEvent.id.in_(event_ids))
            .values(processed=True)
        )
        await self.session.flush()
        return True
