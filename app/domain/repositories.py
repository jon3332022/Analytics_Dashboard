"""
Repository interfaces (ports) for Clean Architecture.
"""
from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional, Dict, Any
from app.domain.entities import (
    UserEntity,
    AnalyticsEventEntity,
    SessionEntity,
    MetricSnapshotEntity,
    CustomReportEntity,
    UserInsightEntity,
    DashboardMetrics,
)


class IUserRepository(ABC):
    """User repository interface."""
    
    @abstractmethod
    async def create(self, user: UserEntity) -> UserEntity:
        """Create a new user."""
        pass
    
    @abstractmethod
    async def get_by_id(self, user_id: int) -> Optional[UserEntity]:
        """Get user by ID."""
        pass
    
    @abstractmethod
    async def get_by_email(self, email: str) -> Optional[UserEntity]:
        """Get user by email."""
        pass
    
    @abstractmethod
    async def get_by_username(self, username: str) -> Optional[UserEntity]:
        """Get user by username."""
        pass
    
    @abstractmethod
    async def update(self, user: UserEntity) -> UserEntity:
        """Update user."""
        pass
    
    @abstractmethod
    async def delete(self, user_id: int) -> bool:
        """Delete user."""
        pass
    
    @abstractmethod
    async def list_all(self, skip: int = 0, limit: int = 100) -> List[UserEntity]:
        """List all users."""
        pass


class IAnalyticsEventRepository(ABC):
    """Analytics event repository interface."""
    
    @abstractmethod
    async def create(self, event: AnalyticsEventEntity) -> AnalyticsEventEntity:
        """Create a new analytics event."""
        pass
    
    @abstractmethod
    async def create_batch(self, events: List[AnalyticsEventEntity]) -> List[AnalyticsEventEntity]:
        """Create multiple events in batch."""
        pass
    
    @abstractmethod
    async def get_by_id(self, event_id: int) -> Optional[AnalyticsEventEntity]:
        """Get event by ID."""
        pass
    
    @abstractmethod
    async def get_by_session(self, session_id: str) -> List[AnalyticsEventEntity]:
        """Get events by session ID."""
        pass
    
    @abstractmethod
    async def get_by_user(
        self, 
        user_id: str, 
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> List[AnalyticsEventEntity]:
        """Get events by user ID with optional date filtering."""
        pass
    
    @abstractmethod
    async def get_unprocessed(self, limit: int = 1000) -> List[AnalyticsEventEntity]:
        """Get unprocessed events."""
        pass
    
    @abstractmethod
    async def mark_processed(self, event_ids: List[int]) -> bool:
        """Mark events as processed."""
        pass


class ISessionRepository(ABC):
    """Session repository interface."""
    
    @abstractmethod
    async def create(self, session: SessionEntity) -> SessionEntity:
        """Create a new session."""
        pass
    
    @abstractmethod
    async def get_by_id(self, session_id: str) -> Optional[SessionEntity]:
        """Get session by ID."""
        pass
    
    @abstractmethod
    async def update(self, session: SessionEntity) -> SessionEntity:
        """Update session."""
        pass
    
    @abstractmethod
    async def get_active_sessions(self) -> List[SessionEntity]:
        """Get all active sessions."""
        pass
    
    @abstractmethod
    async def get_by_user(
        self, 
        user_id: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> List[SessionEntity]:
        """Get sessions by user ID."""
        pass


class IMetricSnapshotRepository(ABC):
    """Metric snapshot repository interface."""
    
    @abstractmethod
    async def create(self, snapshot: MetricSnapshotEntity) -> MetricSnapshotEntity:
        """Create a new metric snapshot."""
        pass
    
    @abstractmethod
    async def create_batch(self, snapshots: List[MetricSnapshotEntity]) -> List[MetricSnapshotEntity]:
        """Create multiple snapshots in batch."""
        pass
    
    @abstractmethod
    async def get_by_metric_type(
        self,
        metric_type: str,
        start_date: datetime,
        end_date: datetime,
        aggregation_level: str = "hour"
    ) -> List[MetricSnapshotEntity]:
        """Get snapshots by metric type and time range."""
        pass
    
    @abstractmethod
    async def get_latest(self, metric_type: str) -> Optional[MetricSnapshotEntity]:
        """Get latest snapshot for a metric type."""
        pass


class ICustomReportRepository(ABC):
    """Custom report repository interface."""
    
    @abstractmethod
    async def create(self, report: CustomReportEntity) -> CustomReportEntity:
        """Create a new custom report."""
        pass
    
    @abstractmethod
    async def get_by_id(self, report_id: int) -> Optional[CustomReportEntity]:
        """Get report by ID."""
        pass
    
    @abstractmethod
    async def update(self, report: CustomReportEntity) -> CustomReportEntity:
        """Update report."""
        pass
    
    @abstractmethod
    async def delete(self, report_id: int) -> bool:
        """Delete report."""
        pass
    
    @abstractmethod
    async def get_by_creator(self, creator_id: int) -> List[CustomReportEntity]:
        """Get reports by creator."""
        pass
    
    @abstractmethod
    async def get_public_reports(self) -> List[CustomReportEntity]:
        """Get all public reports."""
        pass


class IUserInsightRepository(ABC):
    """User insight repository interface."""
    
    @abstractmethod
    async def create(self, insight: UserInsightEntity) -> UserInsightEntity:
        """Create a new user insight."""
        pass
    
    @abstractmethod
    async def create_batch(self, insights: List[UserInsightEntity]) -> List[UserInsightEntity]:
        """Create multiple insights in batch."""
        pass
    
    @abstractmethod
    async def get_by_user(
        self,
        user_id: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> List[UserInsightEntity]:
        """Get insights by user ID."""
        pass
    
    @abstractmethod
    async def get_top_users(
        self,
        metric: str = "total_events",
        limit: int = 10,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> List[UserInsightEntity]:
        """Get top users by specific metric."""
        pass


class IDashboardRepository(ABC):
    """Dashboard metrics repository interface."""
    
    @abstractmethod
    async def get_real_time_metrics(self) -> DashboardMetrics:
        """Get real-time dashboard metrics."""
        pass
    
    @abstractmethod
    async def get_metrics_for_period(
        self,
        start_date: datetime,
        end_date: datetime
    ) -> DashboardMetrics:
        """Get dashboard metrics for a specific time period."""
        pass
