"""Domain layer initialization."""
from app.domain.entities import (
    UserEntity,
    AnalyticsEventEntity,
    SessionEntity,
    MetricSnapshotEntity,
    CustomReportEntity,
    UserInsightEntity,
    DashboardMetrics,
    Role,
)
from app.domain.repositories import (
    IUserRepository,
    IAnalyticsEventRepository,
    ISessionRepository,
    IMetricSnapshotRepository,
    ICustomReportRepository,
    IUserInsightRepository,
    IDashboardRepository,
)

__all__ = [
    "UserEntity",
    "AnalyticsEventEntity",
    "SessionEntity",
    "MetricSnapshotEntity",
    "CustomReportEntity",
    "UserInsightEntity",
    "DashboardMetrics",
    "Role",
    "IUserRepository",
    "IAnalyticsEventRepository",
    "ISessionRepository",
    "IMetricSnapshotRepository",
    "ICustomReportRepository",
    "IUserInsightRepository",
    "IDashboardRepository",
]
