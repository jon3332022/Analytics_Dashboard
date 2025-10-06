"""
SQLAlchemy database models for Analytics Dashboard.
"""
from datetime import datetime
from enum import Enum as PyEnum
from typing import Optional
from sqlalchemy import (
    Column,
    String,
    Integer,
    Float,
    Boolean,
    DateTime,
    ForeignKey,
    Text,
    JSON,
    Index,
    Enum,
    BigInteger,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.session import Base


class UserRole(str, PyEnum):
    """User roles for RBAC."""
    ADMIN = "admin"
    ANALYST = "analyst"
    VIEWER = "viewer"


class EventType(str, PyEnum):
    """Analytics event types."""
    PAGE_VIEW = "page_view"
    CLICK = "click"
    FORM_SUBMIT = "form_submit"
    CONVERSION = "conversion"
    ERROR = "error"
    CUSTOM = "custom"


class User(Base):
    """User model with role-based access control."""
    
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255))
    role = Column(Enum(UserRole), default=UserRole.VIEWER, nullable=False)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login = Column(DateTime(timezone=True))
    
    # Relationships
    refresh_tokens = relationship("RefreshToken", back_populates="user", cascade="all, delete-orphan")
    custom_reports = relationship("CustomReport", back_populates="creator", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index("idx_user_email_active", "email", "is_active"),
        Index("idx_user_role", "role"),
    )


class RefreshToken(Base):
    """Refresh token for JWT authentication."""
    
    __tablename__ = "refresh_tokens"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    token = Column(String(500), unique=True, index=True, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    revoked = Column(Boolean, default=False)
    
    # Relationships
    user = relationship("User", back_populates="refresh_tokens")
    
    __table_args__ = (
        Index("idx_token_user_expires", "token", "user_id", "expires_at"),
    )


class AnalyticsEvent(Base):
    """Analytics event model for data ingestion."""
    
    __tablename__ = "analytics_events"
    
    id = Column(BigInteger, primary_key=True, index=True)
    event_type = Column(Enum(EventType), nullable=False, index=True)
    user_id = Column(String(255), index=True)  # External user identifier
    session_id = Column(String(255), index=True)
    page_url = Column(Text)
    referrer = Column(Text)
    user_agent = Column(Text)
    ip_address = Column(String(45))
    country = Column(String(100))
    city = Column(String(100))
    device_type = Column(String(50))
    browser = Column(String(100))
    os = Column(String(100))
    event_properties = Column(JSON)  # Flexible properties storage
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)
    processed = Column(Boolean, default=False, index=True)
    
    __table_args__ = (
        Index("idx_event_type_timestamp", "event_type", "timestamp"),
        Index("idx_user_session", "user_id", "session_id"),
        Index("idx_timestamp_processed", "timestamp", "processed"),
        Index("idx_event_properties", "event_properties", postgresql_using="gin"),
    )


class UserSession(Base):
    """User session tracking."""
    
    __tablename__ = "user_sessions"
    
    id = Column(BigInteger, primary_key=True, index=True)
    session_id = Column(String(255), unique=True, index=True, nullable=False)
    user_id = Column(String(255), index=True)
    started_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    ended_at = Column(DateTime(timezone=True))
    duration_seconds = Column(Integer)
    page_views = Column(Integer, default=0)
    events_count = Column(Integer, default=0)
    is_conversion = Column(Boolean, default=False)
    entry_page = Column(Text)
    exit_page = Column(Text)
    referrer = Column(Text)
    device_type = Column(String(50))
    browser = Column(String(100))
    country = Column(String(100))
    
    __table_args__ = (
        Index("idx_session_user_started", "user_id", "started_at"),
        Index("idx_session_conversion", "is_conversion", "started_at"),
    )


class MetricSnapshot(Base):
    """Pre-aggregated metrics for fast dashboard queries."""
    
    __tablename__ = "metric_snapshots"
    
    id = Column(BigInteger, primary_key=True, index=True)
    metric_type = Column(String(100), nullable=False, index=True)
    time_bucket = Column(DateTime(timezone=True), nullable=False, index=True)
    aggregation_level = Column(String(50), nullable=False)  # minute, hour, day
    metric_value = Column(Float, nullable=False)
    metadata = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    __table_args__ = (
        Index("idx_metric_type_bucket", "metric_type", "time_bucket", "aggregation_level"),
        Index("idx_time_bucket_level", "time_bucket", "aggregation_level"),
    )


class CustomReport(Base):
    """Custom report configurations."""
    
    __tablename__ = "custom_reports"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    creator_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"))
    report_type = Column(String(100), nullable=False)
    filters = Column(JSON)  # Filter configuration
    metrics = Column(JSON)  # Metrics to display
    time_range = Column(JSON)  # Time range configuration
    visualization_config = Column(JSON)  # Chart/visualization settings
    is_public = Column(Boolean, default=False)
    is_scheduled = Column(Boolean, default=False)
    schedule_config = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    creator = relationship("User", back_populates="custom_reports")
    
    __table_args__ = (
        Index("idx_report_creator_created", "creator_id", "created_at"),
        Index("idx_report_public", "is_public"),
    )


class UserInsight(Base):
    """Aggregated user insights and behavioral data."""
    
    __tablename__ = "user_insights"
    
    id = Column(BigInteger, primary_key=True, index=True)
    user_id = Column(String(255), index=True, nullable=False)
    date = Column(DateTime(timezone=True), nullable=False, index=True)
    total_sessions = Column(Integer, default=0)
    total_page_views = Column(Integer, default=0)
    total_events = Column(Integer, default=0)
    total_time_spent_seconds = Column(Integer, default=0)
    conversion_count = Column(Integer, default=0)
    avg_session_duration = Column(Float, default=0.0)
    bounce_rate = Column(Float, default=0.0)
    most_visited_pages = Column(JSON)
    device_breakdown = Column(JSON)
    geographic_data = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    __table_args__ = (
        Index("idx_user_date", "user_id", "date"),
        Index("idx_date_conversions", "date", "conversion_count"),
    )
