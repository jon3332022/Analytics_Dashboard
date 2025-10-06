# 🚀 Analytics Dashboard - Complete Setup Guide

## Overview

This is a production-ready Analytics Dashboard built with enterprise-grade architecture:

- **Clean Architecture** with Domain-Driven Design
- **FastAPI** for high-performance async API
- **PostgreSQL** for robust data storage
- **Redis** for caching and real-time pub/sub
- **WebSockets** for real-time updates
- **JWT Authentication** with RBAC
- **Prometheus + Grafana** for monitoring

## Quick Start (5 minutes)

### Option 1: Docker (Recommended)

```bash
# 1. Create environment file
cp .env.example .env

# 2. Generate a secure secret key and update .env
openssl rand -hex 32
# Copy output and set as SECRET_KEY in .env

# 3. Start all services
docker-compose up -d

# 4. Check if services are running
docker-compose ps

# 5. Seed demo data (optional)
docker-compose exec app python scripts/seed_data.py

# 6. Access the application
# API: http://localhost:8000/api/v1/docs
# Dashboard: http://localhost:8000/ (open templates/dashboard.html in browser)
# Grafana: http://localhost:3001 (admin/admin)
```

### Option 2: Local Development

```bash
# 1. Run the setup script
chmod +x setup.sh
./setup.sh

# 2. Start the application
poetry run uvicorn app.main:app --reload

# Or use the simplified command
poetry run python -m app.main
```

## 📋 Pre-flight Checklist

Before starting, ensure you have:

- [ ] Docker Desktop installed and running
- [ ] Python 3.11+ installed
- [ ] Poetry installed (`curl -sSL https://install.python-poetry.org | python3 -`)
- [ ] At least 2GB free disk space
- [ ] Ports 8000, 5432, 6379, 9090, 9091, 3001 available

## 🎯 First Steps After Setup

### 1. Test the Health Endpoint

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2025-10-06T...",
  "database": "connected",
  "redis": "healthy"
}
```

### 2. Login with Demo Credentials

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=admin123"
```

Save the `access_token` from the response.

### 3. Fetch Dashboard Metrics

```bash
curl -X GET "http://localhost:8000/api/v1/dashboard/metrics" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 4. Ingest Sample Event

```bash
curl -X POST "http://localhost:8000/api/v1/events/" \
  -H "Content-Type: application/json" \
  -d '{
    "event_type": "page_view",
    "session_id": "test-session-001",
    "user_id": "user-123",
    "page_url": "/dashboard",
    "device_type": "desktop",
    "browser": "Chrome",
    "os": "macOS"
  }'
```

## 📊 Exploring the Dashboard

### Interactive API Documentation

Visit http://localhost:8000/api/v1/docs

Features:
- Try out all endpoints interactively
- View request/response schemas
- Test authentication flow
- See real-time examples

### WebSocket Real-time Updates

Open the HTML dashboard:
```bash
open templates/dashboard.html
```

Or create a WebSocket connection:
```javascript
const ws = new WebSocket('ws://localhost:8000/api/v1/ws/metrics');
ws.onmessage = (event) => console.log(JSON.parse(event.data));
```

### Prometheus Metrics

Visit http://localhost:8000/metrics to see:
- HTTP request metrics
- Database connection pool stats
- Custom business metrics
- Response time histograms

### Grafana Dashboards

1. Open http://localhost:3001
2. Login with `admin/admin`
3. Add Prometheus datasource (already configured in docker-compose)
4. Import pre-built dashboards

## 🛠️ Development Workflow

### Running Database Migrations

```bash
# Create a new migration
alembic revision --autogenerate -m "Add new table"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

### Running Tests

```bash
# All tests
poetry run pytest

# With coverage
poetry run pytest --cov=app --cov-report=html

# Specific test file
poetry run pytest tests/test_auth.py -v

# Watch mode (install pytest-watch)
poetry run ptw
```

### Code Quality Checks

```bash
# Format code
poetry run black app tests

# Lint
poetry run ruff app tests

# Type checking
poetry run mypy app

# All checks
poetry run black app tests && poetry run ruff app tests && poetry run mypy app
```

### Viewing Logs

```bash
# Docker logs
docker-compose logs -f app

# Local logs
tail -f logs/app_*.log
tail -f logs/error_*.log
```

## 🔐 Security Considerations

### Production Deployment

Before deploying to production:

1. **Change all default passwords**
   - Database credentials
   - Redis password
   - Grafana admin password

2. **Generate strong SECRET_KEY**
   ```bash
   openssl rand -hex 32
   ```

3. **Update CORS settings**
   - Set specific allowed origins
   - Remove wildcard (*) values

4. **Enable HTTPS**
   - Use reverse proxy (nginx, Traefik)
   - Configure SSL certificates

5. **Set secure environment variables**
   - Never commit .env to git
   - Use secrets management (AWS Secrets Manager, Vault)

6. **Database security**
   - Enable SSL connections
   - Restrict network access
   - Regular backups

## 🐛 Troubleshooting

### Port Already in Use

```bash
# Find process using port 8000
lsof -i :8000

# Kill the process
kill -9 <PID>
```

### Database Connection Issues

```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# View PostgreSQL logs
docker-compose logs postgres

# Restart PostgreSQL
docker-compose restart postgres
```

### Redis Connection Issues

```bash
# Test Redis connection
docker-compose exec redis redis-cli ping
# Should return: PONG

# View Redis logs
docker-compose logs redis
```

### Poetry Lock Issues

```bash
# Remove lock file and reinstall
rm poetry.lock
poetry install
```

### Docker Build Issues

```bash
# Clean rebuild
docker-compose down -v
docker-compose build --no-cache
docker-compose up -d
```

## 📚 Additional Resources

### API Endpoints Summary

- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login and get tokens
- `POST /api/v1/auth/refresh` - Refresh access token
- `POST /api/v1/events/` - Ingest single event
- `POST /api/v1/events/batch` - Ingest batch events
- `GET /api/v1/dashboard/metrics` - Get dashboard metrics
- `WS /api/v1/ws/metrics` - Real-time metrics stream

### Environment Variables Reference

See `.env.example` for all available configuration options.

Key variables:
- `DATABASE_URL` - PostgreSQL connection string
- `REDIS_URL` - Redis connection string
- `SECRET_KEY` - JWT signing key (REQUIRED)
- `APP_ENV` - Environment (development/production)
- `LOG_LEVEL` - Logging verbosity

### Database Schema

Main tables:
- `users` - User accounts with RBAC
- `analytics_events` - Raw event data
- `user_sessions` - Session tracking
- `metric_snapshots` - Pre-aggregated metrics
- `custom_reports` - Report configurations
- `user_insights` - Aggregated user analytics

## 🎓 Learning More

### Architecture Deep Dive

The project follows Clean Architecture:

1. **Domain Layer** (`app/domain/`)
   - Business entities
   - Repository interfaces
   - Core business logic

2. **Infrastructure Layer** (`app/infrastructure/`)
   - Repository implementations
   - External services (Redis, WebSocket)
   - Database adapters

3. **Application Layer** (`app/services/`)
   - Use cases
   - Application services
   - Business workflows

4. **API Layer** (`app/api/`)
   - HTTP routes
   - Request/response handling
   - Dependency injection

### Testing Strategy

- **Unit Tests**: Test individual components
- **Integration Tests**: Test API endpoints
- **Fixture-based**: Reusable test data
- **Coverage Target**: 80%+

### Performance Optimization

1. **Database**
   - Indexes on frequently queried columns
   - Connection pooling
   - Query optimization

2. **Caching**
   - Redis for frequently accessed data
   - Cache invalidation strategies
   - TTL configuration

3. **Async Operations**
   - Non-blocking I/O with FastAPI
   - Async database queries
   - Background task processing

## 🚀 Next Steps

1. Explore the API documentation
2. Review the code structure
3. Run the test suite
4. Create your first custom report
5. Set up monitoring dashboards
6. Deploy to staging environment

## 💡 Tips

- Use the interactive API docs for testing
- Check logs for debugging
- Monitor Prometheus metrics
- Set up alerts in Grafana
- Regular database backups
- Keep dependencies updated

---

**Need Help?** Check the main README.md or open an issue on GitHub.
