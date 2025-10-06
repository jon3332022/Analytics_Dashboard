"""
Pydantic schemas for API input/output validation.
"""
from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, EmailStr, Field, ConfigDict


# User Schemas
class UserBase(BaseModel):
    """Base user schema."""
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=100)
    full_name: Optional[str] = None


class UserCreate(UserBase):
    """User creation schema."""
    password: str = Field(..., min_length=8)
    role: str = Field(default="viewer", pattern="^(admin|analyst|viewer)$")


class UserUpdate(BaseModel):
    """User update schema."""
    email: Optional[EmailStr] = None
    username: Optional[str] = Field(None, min_length=3, max_length=100)
    full_name: Optional[str] = None
    role: Optional[str] = Field(None, pattern="^(admin|analyst|viewer)$")
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    """User response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    role: str
    is_active: bool
    is_verified: bool
    created_at: datetime
    last_login: Optional[datetime] = None


# Authentication Schemas
class Token(BaseModel):
    """Token response schema."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Token payload data."""
    user_id: Optional[int] = None
    username: Optional[str] = None


class LoginRequest(BaseModel):
    """Login request schema."""
    username: str
    password: str


# Analytics Event Schemas
class AnalyticsEventCreate(BaseModel):
    """Analytics event creation schema."""
    event_type: str = Field(..., pattern="^(page_view|click|form_submit|conversion|error|custom)$")
    user_id: Optional[str] = None
    session_id: str
    page_url: Optional[str] = None
    referrer: Optional[str] = None
    user_agent: Optional[str] = None
    ip_address: Optional[str] = None
    country: Optional[str] = None
    city: Optional[str] = None
    device_type: Optional[str] = None
    browser: Optional[str] = None
    os: Optional[str] = None
    event_properties: Dict[str, Any] = Field(default_factory=dict)


class AnalyticsEventBatch(BaseModel):
    """Batch analytics events."""
    events: List[AnalyticsEventCreate]


class AnalyticsEventResponse(BaseModel):
    """Analytics event response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    event_type: str
    user_id: Optional[str]
    session_id: str
    page_url: Optional[str]
    timestamp: datetime
    event_properties: Dict[str, Any]


# Dashboard Metrics Schemas
class DashboardMetricsResponse(BaseModel):
    """Dashboard metrics response."""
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


# Custom Report Schemas
class CustomReportCreate(BaseModel):
    """Custom report creation schema."""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    report_type: str
    filters: Dict[str, Any] = Field(default_factory=dict)
    metrics: List[str]
    time_range: Dict[str, Any]
    visualization_config: Dict[str, Any] = Field(default_factory=dict)
    is_public: bool = False
    is_scheduled: bool = False
    schedule_config: Optional[Dict[str, Any]] = None


class CustomReportUpdate(BaseModel):
    """Custom report update schema."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    filters: Optional[Dict[str, Any]] = None
    metrics: Optional[List[str]] = None
    time_range: Optional[Dict[str, Any]] = None
    visualization_config: Optional[Dict[str, Any]] = None
    is_public: Optional[bool] = None
    is_scheduled: Optional[bool] = None
    schedule_config: Optional[Dict[str, Any]] = None


class CustomReportResponse(BaseModel):
    """Custom report response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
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
    created_at: datetime
    updated_at: Optional[datetime]


# User Insights Schemas
class UserInsightResponse(BaseModel):
    """User insight response schema."""
    model_config = ConfigDict(from_attributes=True)
    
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
    engagement_score: Optional[float] = None


# WebSocket Schemas
class WebSocketMessage(BaseModel):
    """WebSocket message schema."""
    type: str
    channel: str
    data: Any
    timestamp: datetime = Field(default_factory=datetime.utcnow)


# Pagination Schemas
class PaginatedResponse(BaseModel):
    """Paginated response schema."""
    items: List[Any]
    total: int
    page: int
    page_size: int
    total_pages: int


# Health Check Schema
class HealthCheckResponse(BaseModel):
    """Health check response."""
    status: str
    version: str
    timestamp: datetime
    database: str
    redis: str
