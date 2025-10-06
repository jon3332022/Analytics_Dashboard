"""
Seed script for demo data generation.
"""
import asyncio
import random
from datetime import datetime, timedelta
from faker import Faker
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from app.db.models import (
    Base, User, UserRole, AnalyticsEvent, EventType,
    UserSession, MetricSnapshot
)
from app.services.auth_service import auth_service
from app.core.config import settings


fake = Faker()


async def create_demo_users(session: AsyncSession, count: int = 10):
    """Create demo users."""
    print(f"Creating {count} demo users...")
    
    # Create admin user
    admin = User(
        email="admin@analytics.com",
        username="admin",
        hashed_password=auth_service.get_password_hash("admin123"),
        full_name="Admin User",
        role=UserRole.ADMIN,
        is_active=True,
        is_verified=True,
    )
    session.add(admin)
    
    # Create analyst user
    analyst = User(
        email="analyst@analytics.com",
        username="analyst",
        hashed_password=auth_service.get_password_hash("analyst123"),
        full_name="Analyst User",
        role=UserRole.ANALYST,
        is_active=True,
        is_verified=True,
    )
    session.add(analyst)
    
    # Create viewer user
    viewer = User(
        email="viewer@analytics.com",
        username="viewer",
        hashed_password=auth_service.get_password_hash("viewer123"),
        full_name="Viewer User",
        role=UserRole.VIEWER,
        is_active=True,
        is_verified=True,
    )
    session.add(viewer)
    
    # Create additional random users
    for i in range(count - 3):
        user = User(
            email=fake.email(),
            username=f"user{i}_{fake.user_name()}",
            hashed_password=auth_service.get_password_hash("password123"),
            full_name=fake.name(),
            role=random.choice([UserRole.VIEWER, UserRole.ANALYST]),
            is_active=True,
            is_verified=random.choice([True, False]),
        )
        session.add(user)
    
    await session.flush()
    print("Demo users created!")


async def create_demo_sessions(session: AsyncSession, count: int = 100):
    """Create demo user sessions."""
    print(f"Creating {count} demo sessions...")
    
    devices = ["desktop", "mobile", "tablet"]
    browsers = ["Chrome", "Firefox", "Safari", "Edge"]
    countries = ["US", "UK", "Canada", "Germany", "France", "Japan"]
    
    sessions = []
    for i in range(count):
        started = datetime.utcnow() - timedelta(days=random.randint(0, 30))
        duration = random.randint(30, 3600)
        ended = started + timedelta(seconds=duration) if random.random() > 0.2 else None
        
        user_session = UserSession(
            session_id=f"session-{i}-{fake.uuid4()}",
            user_id=f"user-{random.randint(1, 1000)}",
            started_at=started,
            ended_at=ended,
            duration_seconds=duration if ended else None,
            page_views=random.randint(1, 20),
            events_count=random.randint(5, 50),
            is_conversion=random.random() > 0.7,
            entry_page=f"/{random.choice(['home', 'products', 'about', 'contact'])}",
            exit_page=f"/{random.choice(['checkout', 'products', 'blog', 'support'])}" if ended else None,
            referrer=random.choice([None, "google.com", "facebook.com", "twitter.com"]),
            device_type=random.choice(devices),
            browser=random.choice(browsers),
            country=random.choice(countries),
        )
        sessions.append(user_session)
    
    session.add_all(sessions)
    await session.flush()
    print("Demo sessions created!")


async def create_demo_events(session: AsyncSession, count: int = 1000):
    """Create demo analytics events."""
    print(f"Creating {count} demo events...")
    
    event_types = list(EventType)
    pages = ["/home", "/products", "/about", "/contact", "/blog", "/pricing", "/checkout"]
    devices = ["desktop", "mobile", "tablet"]
    browsers = ["Chrome", "Firefox", "Safari", "Edge"]
    os_list = ["macOS", "Windows", "Linux", "iOS", "Android"]
    countries = ["US", "UK", "Canada", "Germany", "France"]
    cities = ["New York", "London", "Toronto", "Berlin", "Paris"]
    
    events = []
    batch_size = 100
    
    for i in range(count):
        timestamp = datetime.utcnow() - timedelta(days=random.randint(0, 7))
        
        event = AnalyticsEvent(
            event_type=random.choice(event_types),
            user_id=f"user-{random.randint(1, 1000)}",
            session_id=f"session-{random.randint(1, 100)}",
            page_url=random.choice(pages),
            referrer=random.choice([None, *pages]),
            user_agent=fake.user_agent(),
            ip_address=fake.ipv4(),
            country=random.choice(countries),
            city=random.choice(cities),
            device_type=random.choice(devices),
            browser=random.choice(browsers),
            os=random.choice(os_list),
            event_properties={
                "custom_prop": fake.word(),
                "value": random.randint(1, 100),
            },
            timestamp=timestamp,
            processed=random.choice([True, False]),
        )
        events.append(event)
        
        # Batch insert for performance
        if len(events) >= batch_size:
            session.add_all(events)
            await session.flush()
            events = []
            print(f"  Created {i + 1}/{count} events...")
    
    # Insert remaining events
    if events:
        session.add_all(events)
        await session.flush()
    
    print("Demo events created!")


async def create_demo_metrics(session: AsyncSession):
    """Create demo metric snapshots."""
    print("Creating demo metric snapshots...")
    
    metric_types = [
        "page_views",
        "unique_users",
        "conversions",
        "session_duration",
        "bounce_rate",
    ]
    
    metrics = []
    
    # Create hourly metrics for the last 7 days
    for days_ago in range(7):
        for hour in range(24):
            timestamp = datetime.utcnow() - timedelta(days=days_ago, hours=hour)
            
            for metric_type in metric_types:
                metric = MetricSnapshot(
                    metric_type=metric_type,
                    time_bucket=timestamp.replace(minute=0, second=0, microsecond=0),
                    aggregation_level="hour",
                    metric_value=float(random.randint(100, 10000)),
                    metadata={"source": "demo"},
                )
                metrics.append(metric)
    
    session.add_all(metrics)
    await session.flush()
    print("Demo metrics created!")


async def seed_database():
    """Main seeding function."""
    print("Starting database seeding...")
    
    engine = create_async_engine(
        settings.database_url,
        echo=False,
    )
    
    AsyncSessionLocal = async_sessionmaker(
        engine,
        expire_on_commit=False,
    )
    
    async with engine.begin() as conn:
        print("Creating database tables...")
        await conn.run_sync(Base.metadata.create_all)
    
    async with AsyncSessionLocal() as session:
        try:
            await create_demo_users(session, count=10)
            await create_demo_sessions(session, count=100)
            await create_demo_events(session, count=1000)
            await create_demo_metrics(session)
            
            await session.commit()
            print("\n✅ Database seeding completed successfully!")
        except Exception as e:
            await session.rollback()
            print(f"\n❌ Error during seeding: {e}")
            raise
    
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed_database())
