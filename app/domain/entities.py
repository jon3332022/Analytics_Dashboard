"""
Domain entities and value objects.
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, Dict, Any, List
from enum import Enum


class Role(str, Enum):
    """User roles enumeration."""
    ADMIN = "admin"
    ANALYST = "analyst"
    VIEWER = "viewer"


@dataclass
class UserEntity:
    """User domain entity."""
    id: int
    email: str
    username: str
    full_name: Optional[str]
    role: Role
    is_active: bool
    is_verified: bool
    created_at: datetime
    last_login: Optional[datetime] = None
    
    def has_permission(self, required_role: Role) -> bool:
        """Check if user has required permission level."""
        role_hierarchy = {
            Role.VIEWER: 1,
            Role.ANALYST: 2,
            Role.ADMIN: 3,
        }
        return role_hierarchy[self.role] >= role_hierarchy[required_role]
    
    def is_admin(self) -> bool:
        """Check if user is admin."""
        return self.role == Role.ADMIN


@dataclass
class AnalyticsEventEntity:
    """Analytics event domain entity."""
    id: Optional[int]
    event_type: str
    user_id: Optional[str]
    session_id: str
    page_url: Optional[str]
    referrer: Optional[str]
    user_agent: Optional[str]
    ip_address: Optional[str]
    country: Optional[str]
    city: Optional[str]
    device_type: Optional[str]
    browser: Optional[str]
    os: Optional[str]
    event_properties: Dict[str, Any]
    timestamp: datetime
    processed: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert entity to dictionary."""
        return {
            "id": self.id,
            "event_type": self.event_type,
            "user_id": self.user_id,
            "session_id": self.session_id,
            "page_url": self.page_url,
            "referrer": self.referrer,
            "timestamp": self.timestamp.isoformat(),
            "event_properties": self.event_properties,
        }


@dataclass
class SessionEntity:
    """User session domain entity."""
    id: Optional[int]
    session_id: str
    user_id: Optional[str]
    started_at: datetime
    ended_at: Optional[datetime]
    duration_seconds: Optional[int]
    page_views: int
    events_count: int
    is_conversion: bool
    entry_page: Optional[str]
    exit_page: Optional[str]
    referrer: Optional[str]
    device_type: Optional[str]
    browser: Optional[str]
    country: Optional[str]
    
    def is_active(self) -> bool:
        """Check if session is still active."""
        return self.ended_at is None
    
    def calculate_duration(self) -> Optional[int]:
        """Calculate session duration in seconds."""
        if self.ended_at and self.started_at:
            return int((self.ended_at - self.started_at).total_seconds())
        return None


@dataclass
class MetricSnapshotEntity:
    """Metric snapshot domain entity."""
    id: Optional[int]
    metric_type: str
    time_bucket: datetime
    aggregation_level: str
    metric_value: float
    metadata: Dict[str, Any]
    created_at: datetime


@dataclass
class CustomReportEntity:
    """Custom report domain entity."""
    id: Optional[int]
    name: str
    description: Optional[str]
    creator_id: Optional[int]
    report_type: str
    filters: Dict[str, Any]
    metrics: List[str]
    time_range: Dict[str, Any]
    visualization_config: Dict[str, Any]
    is_public: bool
    is_scheduled: bool
    schedule_config: Optional[Dict[str, Any]]
    created_at: datetime
    updated_at: Optional[datetime] = None


@dataclass
class UserInsightEntity:
    """User insight domain entity."""
    id: Optional[int]
    user_id: str
    date: datetime
    total_sessions: int
    total_page_views: int
    total_events: int
    total_time_spent_seconds: int
    conversion_count: int
    avg_session_duration: float
    bounce_rate: float
    most_visited_pages: List[Dict[str, Any]]
    device_breakdown: Dict[str, int]
    geographic_data: Dict[str, Any]
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    def calculate_engagement_score(self) -> float:
        """Calculate user engagement score (0-100)."""
        # Simple engagement scoring algorithm
        session_score = min(self.total_sessions * 5, 30)
        time_score = min(self.total_time_spent_seconds / 60, 30)  # Minutes
        conversion_score = min(self.conversion_count * 20, 40)
        return session_score + time_score + conversion_score


@dataclass
class DashboardMetrics:
    """Dashboard metrics aggregate."""
    total_users: int
    active_sessions: int
    total_page_views: int
    total_events: int
    conversion_rate: float
    avg_session_duration: float
    bounce_rate: float
    top_pages: List[Dict[str, Any]]
    traffic_by_source: Dict[str, int]
    device_breakdown: Dict[str, int]
    geographic_distribution: Dict[str, int]
    time_series_data: List[Dict[str, Any]]
