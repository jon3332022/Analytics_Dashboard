# 📘 Quick Reference Guide

## Essential Commands Cheat Sheet

### 🚀 Getting Started

```bash
# Initial setup (one-time)
python scripts/init_env.py        # Create .env with secure key
./setup.sh                         # Install dependencies & setup DB

# Start with Docker (recommended)
docker-compose up -d               # Start all services
docker-compose logs -f app         # View logs
docker-compose down                # Stop all services

# Start locally (development)
poetry run uvicorn app.main:app --reload
```

### 🔍 Health Checks

```bash
# Check if services are running
curl http://localhost:8000/health

# Check Docker services
docker-compose ps

# Check PostgreSQL
docker-compose exec postgres pg_isready

# Check Redis
docker-compose exec redis redis-cli ping
```

### 🔐 Authentication

```bash
# Register new user
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "newuser",
    "password": "securepass123",
    "role": "viewer"
  }'

# Login
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=admin123"

# Save the access_token from response
export TOKEN="your_access_token_here"

# Use token in requests
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v1/dashboard/metrics
```

### 📊 Data Ingestion

```bash
# Ingest single event
curl -X POST "http://localhost:8000/api/v1/events/" \
  -H "Content-Type: application/json" \
  -d '{
    "event_type": "page_view",
    "session_id": "sess-123",
    "user_id": "user-456",
    "page_url": "/products"
  }'

# Batch ingestion
curl -X POST "http://localhost:8000/api/v1/events/batch" \
  -H "Content-Type: application/json" \
  -d '{
    "events": [
      {"event_type": "page_view", "session_id": "s1", "page_url": "/home"},
      {"event_type": "click", "session_id": "s1", "page_url": "/cta"}
    ]
  }'
```

### 🗄️ Database Operations

```bash
# Create migration
alembic revision --autogenerate -m "Add new table"

# Run migrations
alembic upgrade head

# Rollback
alembic downgrade -1

# Seed demo data
python scripts/seed_data.py

# Access PostgreSQL directly
docker-compose exec postgres psql -U analytics_user -d analytics_db
```

### 🧪 Testing

```bash
# Run all tests
poetry run pytest

# Run with coverage
poetry run pytest --cov=app --cov-report=html

# Run specific test
poetry run pytest tests/test_auth.py::test_login_user -v

# Watch mode (auto-rerun on changes)
poetry run ptw
```

### 📝 Code Quality

```bash
# Format code
poetry run black app tests

# Lint
poetry run ruff app tests

# Type check
poetry run mypy app

# Run all checks
poetry run black app tests && \
poetry run ruff app tests && \
poetry run mypy app
```

### 📊 Monitoring

```bash
# View application metrics
curl http://localhost:8000/metrics

# Access Grafana
open http://localhost:3001
# Login: admin/admin

# Access Prometheus
open http://localhost:9091
```

### 📋 Logs

```bash
# View application logs (Docker)
docker-compose logs -f app

# View specific service logs
docker-compose logs -f postgres
docker-compose logs -f redis

# View local logs
tail -f logs/app_$(date +%Y-%m-%d).log
tail -f logs/error_$(date +%Y-%m-%d).log
```

## API Endpoints Quick Reference

### Authentication
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/v1/auth/register` | Register new user | No |
| POST | `/api/v1/auth/login` | Login and get tokens | No |
| POST | `/api/v1/auth/refresh` | Refresh access token | No |

### Analytics Events
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/v1/events/` | Ingest single event | No |
| POST | `/api/v1/events/batch` | Ingest batch events | No |

### Dashboard
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/v1/dashboard/metrics` | Get real-time metrics | Yes |

### WebSocket
| Type | Endpoint | Description | Auth Required |
|------|----------|-------------|---------------|
| WS | `/api/v1/ws/metrics` | Real-time metrics stream | No |
| WS | `/api/v1/ws/dashboards/{id}` | Dashboard-specific stream | No |

## Environment Variables Quick Reference

### Required
```bash
SECRET_KEY=<generate-with-openssl-rand-hex-32>
DATABASE_URL=postgresql+asyncpg://user:pass@host:port/db
REDIS_URL=redis://host:port/0
```

### Optional (with defaults)
```bash
APP_ENV=development                    # development, staging, production
DEBUG=true                            # Enable debug mode
LOG_LEVEL=INFO                        # DEBUG, INFO, WARNING, ERROR
ACCESS_TOKEN_EXPIRE_MINUTES=30        # JWT expiration
REFRESH_TOKEN_EXPIRE_DAYS=7          # Refresh token expiration
```

## Database Schema Quick Reference

### Main Tables

**users**
- Primary user accounts
- RBAC roles: admin, analyst, viewer
- JWT authentication

**analytics_events**
- Raw event data
- Indexed for fast queries
- JSONB properties for flexibility

**user_sessions**
- Session tracking
- Duration calculation
- Conversion tracking

**metric_snapshots**
- Pre-aggregated metrics
- Time-bucketed data
- Fast dashboard queries

**custom_reports**
- User-defined reports
- Filter configurations
- Scheduling support

**user_insights**
- Aggregated user data
- Behavioral analytics
- Trend analysis

## Common Tasks

### Add New Event Type

1. Update `app/db/models.py`:
```python
class EventType(str, PyEnum):
    # ... existing types ...
    NEW_TYPE = "new_type"
```

2. Run migration:
```bash
alembic revision --autogenerate -m "Add new event type"
alembic upgrade head
```

### Create Custom Report

```bash
curl -X POST "http://localhost:8000/api/v1/reports/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Weekly Traffic Report",
    "report_type": "traffic",
    "metrics": ["page_views", "unique_users"],
    "time_range": {"period": "7d"},
    "filters": {"device_type": "mobile"}
  }'
```

### Export Metrics to CSV

```python
import pandas as pd
import httpx

response = httpx.get(
    "http://localhost:8000/api/v1/dashboard/metrics",
    headers={"Authorization": f"Bearer {token}"}
)
data = response.json()
df = pd.DataFrame(data['time_series_data'])
df.to_csv('metrics.csv', index=False)
```

## Troubleshooting Quick Fixes

### Port Already in Use
```bash
# Find and kill process
lsof -i :8000
kill -9 <PID>
```

### Database Connection Error
```bash
# Restart PostgreSQL
docker-compose restart postgres

# Check logs
docker-compose logs postgres
```

### Redis Connection Error
```bash
# Restart Redis
docker-compose restart redis

# Test connection
docker-compose exec redis redis-cli ping
```

### Migration Conflicts
```bash
# Reset migrations (⚠️ loses data)
alembic downgrade base
alembic upgrade head
```

### Clear Cache
```bash
# Flush all Redis keys
docker-compose exec redis redis-cli FLUSHALL
```

## Performance Tips

1. **Use batch ingestion** for multiple events
2. **Enable Redis caching** for dashboard metrics
3. **Use indexes** on frequently queried columns
4. **Monitor Prometheus** for slow queries
5. **Scale horizontally** with load balancer

## Security Checklist

- [ ] Generate secure `SECRET_KEY`
- [ ] Change default database password
- [ ] Enable HTTPS in production
- [ ] Set specific CORS origins
- [ ] Use environment variables for secrets
- [ ] Enable rate limiting (add middleware)
- [ ] Regular security updates
- [ ] Database backups configured

## Useful URLs

| Service | URL | Credentials |
|---------|-----|-------------|
| API Docs | http://localhost:8000/api/v1/docs | - |
| ReDoc | http://localhost:8000/api/v1/redoc | - |
| Health | http://localhost:8000/health | - |
| Metrics | http://localhost:8000/metrics | - |
| Grafana | http://localhost:3001 | admin/admin |
| Prometheus | http://localhost:9091 | - |
| Dashboard | templates/dashboard.html | - |

## Default Demo Credentials

| Username | Password | Role | Permissions |
|----------|----------|------|-------------|
| admin | admin123 | Admin | Full access |
| analyst | analyst123 | Analyst | Read + Analyze |
| viewer | viewer123 | Viewer | Read only |

---

**💡 Tip**: Bookmark this page for quick reference during development!

For detailed information, see:
- [README.md](README.md) - Overview
- [SETUP_GUIDE.md](SETUP_GUIDE.md) - Setup instructions
- [ARCHITECTURE.md](ARCHITECTURE.md) - System architecture
- [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) - Complete summary
