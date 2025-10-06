"""
Analytics data ingestion router.
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.schemas import (
    AnalyticsEventCreate,
    AnalyticsEventBatch,
    AnalyticsEventResponse
)
from app.services.analytics_service import AnalyticsService
from app.core.logging import logger


router = APIRouter(prefix="/events", tags=["analytics-events"])


@router.post("/", response_model=AnalyticsEventResponse, status_code=status.HTTP_201_CREATED)
async def ingest_event(
    event: AnalyticsEventCreate,
    db: AsyncSession = Depends(get_db)
) -> dict:
    """Ingest a single analytics event."""
    service = AnalyticsService(db)
    
    try:
        result = await service.ingest_event(event.model_dump())
        return result.to_dict()
    except Exception as e:
        logger.error(f"Error ingesting event: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to ingest event"
        )


@router.post("/batch", response_model=List[AnalyticsEventResponse], status_code=status.HTTP_201_CREATED)
async def ingest_events_batch(
    batch: AnalyticsEventBatch,
    db: AsyncSession = Depends(get_db)
) -> List[dict]:
    """Ingest multiple analytics events in batch."""
    service = AnalyticsService(db)
    
    try:
        events_data = [event.model_dump() for event in batch.events]
        results = await service.ingest_batch(events_data)
        return [event.to_dict() for event in results]
    except Exception as e:
        logger.error(f"Error ingesting batch: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to ingest batch"
        )
