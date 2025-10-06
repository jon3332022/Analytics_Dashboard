"""
Dashboard metrics router.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.db.models import User
from app.schemas import DashboardMetricsResponse
from app.services.analytics_service import AnalyticsService
from app.api.dependencies import get_current_active_user, require_role


router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/metrics", response_model=DashboardMetricsResponse)
async def get_dashboard_metrics(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> dict:
    """Get real-time dashboard metrics."""
    service = AnalyticsService(db)
    metrics = await service.get_real_time_metrics()
    
    return {
        "total_users": metrics.total_users,
        "active_sessions": metrics.active_sessions,
        "total_page_views": metrics.total_page_views,
        "total_events": metrics.total_events,
        "conversion_rate": metrics.conversion_rate,
        "avg_session_duration": metrics.avg_session_duration,
        "bounce_rate": metrics.bounce_rate,
        "top_pages": metrics.top_pages,
        "traffic_by_source": metrics.traffic_by_source,
        "device_breakdown": metrics.device_breakdown,
        "geographic_distribution": metrics.geographic_distribution,
        "time_series_data": metrics.time_series_data,
    }
