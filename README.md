# Analytics Dashboard

<div align="center">

**Production-ready multi-cloud infrastructure with AWS and GCP using Terraform and Kubernetes**

![Multi-Cloud](https://img.shields.io/badge/Multi--Cloud-AWS%20%2B%20GCP-blue)
![Terraform](https://img.shields.io/badge/IaC-Terraform-623CE4)
![Kubernetes](https://img.shields.io/badge/Platform-Kubernetes-326CE5)
![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green.svg)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue.svg)
![Redis](https://img.shields.io/badge/Redis-7-red.svg)

</div>

Enterprise-grade data visualization platform with real-time metrics, custom reports, and user behavioral insights.

## 🌟 Features

- **📊 Real-time Dashboard**: Live metrics with WebSocket updates
- **📈 Custom Reports**: Filterable reports by time range, user segments, and event types
- **👤 User Insights**: Aggregated behavioral data with trend analysis
- **🔄 Real-time Streaming**: Auto-refreshing data via WebSocket channels
- **🔐 RBAC**: Role-based access control (admin, analyst, viewer)
- **💾 Data Ingestion**: High-performance event ingestion API
- **📊 Prometheus Metrics**: Built-in monitoring and metrics export
- **🔒 JWT Authentication**: Secure authentication with refresh tokens
- **🐳 Docker Ready**: Full containerized setup with docker-compose

## 🏗️ Architecture

This project follows **Clean Architecture** principles with Domain-Driven Design (DDD):

```
app/
├── core/           # Configuration, logging, settings
├── domain/         # Business entities and repository interfaces
├── infrastructure/ # Repository implementations, cache, WebSocket
├── services/       # Application services and use cases
├── api/           # FastAPI routers and endpoints
├── db/            # Database models and session management
└── schemas/       # Pydantic models for validation
```

### Tech Stack

- **Backend**: Python 3.11+, FastAPI
- **Database**: PostgreSQL 16 with SQLAlchemy 2.x
- **Cache/Queue**: Redis 7
- **Migrations**: Alembic
- **Real-time**: WebSockets
- **Monitoring**: Prometheus + Grafana
- **Testing**: pytest, httpx
- **Code Quality**: Black, Ruff, MyPy

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Docker & Docker Compose
- Poetry (Python package manager)

### 1. Clone and Setup

```bash
# Clone the repository
cd Analytic_Dashboard

# Copy environment file
cp .env.example .env

# Edit .env and set your SECRET_KEY
# Generate a secure key with: openssl rand -hex 32
```

### 2. Run with Docker (Recommended)

```bash
# Start all services (PostgreSQL, Redis, App, Prometheus, Grafana)
docker-compose up -d

# Check logs
docker-compose logs -f app

# The API will be available at http://localhost:8000
# API docs: http://localhost:8000/api/v1/docs
# Grafana: http://localhost:3001 (admin/admin)
# Prometheus: http://localhost:9091
```

### 3. Run Locally (Development)

```bash
# Install dependencies
poetry install

# Activate virtual environment
poetry shell

# Start PostgreSQL and Redis
docker-compose up -d postgres redis

# Run database migrations
alembic upgrade head

# Seed demo data (optional)
python scripts/seed_data.py

# Start the application
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 📚 API Documentation

Once running, visit:
- **Interactive API Docs**: http://localhost:8000/api/v1/docs
- **ReDoc**: http://localhost:8000/api/v1/redoc
- **OpenAPI JSON**: http://localhost:8000/api/v1/openapi.json

## 🔐 Authentication

### Default Demo Users

After seeding the database:

| Username | Password    | Role    |
|----------|-------------|---------|
| admin    | admin123    | Admin   |
| analyst  | analyst123  | Analyst |
| viewer   | viewer123   | Viewer  |

### Example Login Flow

```bash
# 1. Login
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=admin123"

# Response:
# {
#   "access_token": "eyJ0eXAi...",
#   "refresh_token": "eyJ0eXAi...",
#   "token_type": "bearer"
# }

# 2. Use token for authenticated requests
curl -X GET "http://localhost:8000/api/v1/dashboard/metrics" \
  -H "Authorization: Bearer <access_token>"
```

## 📊 Usage Examples

### Ingest Analytics Event

```bash
curl -X POST "http://localhost:8000/api/v1/events/" \
  -H "Content-Type: application/json" \
  -d '{
    "event_type": "page_view",
    "session_id": "sess-123",
    "user_id": "user-456",
    "page_url": "/products",
    "device_type": "desktop",
    "browser": "Chrome",
    "event_properties": {
      "campaign": "summer_sale"
    }
  }'
```

### Batch Event Ingestion

```bash
curl -X POST "http://localhost:8000/api/v1/events/batch" \
  -H "Content-Type: application/json" \
  -d '{
    "events": [
      {
        "event_type": "page_view",
        "session_id": "sess-123",
        "page_url": "/home"
      },
      {
        "event_type": "click",
        "session_id": "sess-123",
        "page_url": "/home",
        "event_properties": {"button": "cta"}
      }
    ]
  }'
```

### Get Real-time Dashboard Metrics

```bash
curl -X GET "http://localhost:8000/api/v1/dashboard/metrics" \
  -H "Authorization: Bearer <token>"
```

### WebSocket Connection (Real-time Updates)

```javascript
// JavaScript example
const ws = new WebSocket('ws://localhost:8000/api/v1/ws/metrics');

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Real-time update:', data);
};

ws.send(JSON.stringify({ type: 'ping' }));
```

## 🧪 Testing

```bash
# Run all tests
poetry run pytest

# Run with coverage
poetry run pytest --cov=app --cov-report=html

# Run specific test file
poetry run pytest tests/test_auth.py -v

# View coverage report
open htmlcov/index.html
```

## 🗄️ Database Migrations

```bash
# Create a new migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1

# Check current version
alembic current
```

## 🔧 Configuration

Key environment variables (see `.env.example`):

```bash
# Application
APP_NAME=Analytics Dashboard
APP_ENV=development  # development, staging, production
DEBUG=true

# Database
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/analytics_db

# Redis
REDIS_URL=redis://localhost:6379/0

# Security
SECRET_KEY=your-secret-key-here
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Metrics
ENABLE_METRICS=true
```

## 📊 Monitoring

### Prometheus Metrics

Available at `http://localhost:8000/metrics`:

- HTTP request duration
- Request count by endpoint
- Active requests
- Response status codes
- Application-specific business metrics

### Grafana Dashboards

Access Grafana at `http://localhost:3001`:

1. Login with `admin/admin`
2. Pre-configured datasource for Prometheus
3. Import dashboards from `monitoring/grafana/dashboards/`

## 🏗️ Project Structure

```
Analytic_Dashboard/
├── app/
│   ├── core/              # Configuration and logging
│   ├── domain/            # Business logic and entities
│   ├── infrastructure/    # External services (DB, cache, WS)
│   ├── services/          # Application services
│   ├── api/              # FastAPI routes and dependencies
│   ├── db/               # Database models and migrations
│   ├── schemas/          # Pydantic schemas
│   └── main.py           # Application entry point
├── alembic/              # Database migrations
├── tests/                # Test suite
├── scripts/              # Utility scripts
├── monitoring/           # Prometheus & Grafana config
├── logs/                 # Application logs
├── docker-compose.yml    # Docker services
├── Dockerfile            # Application container
├── pyproject.toml        # Poetry dependencies
└── README.md
```

## 🎯 Roadmap

### Completed ✅
- [x] Core API with FastAPI
- [x] PostgreSQL with SQLAlchemy 2.x
- [x] Redis caching and pub/sub
- [x] JWT authentication with RBAC
- [x] Real-time WebSocket updates
- [x] Prometheus metrics export
- [x] Docker containerization
- [x] Unit and integration tests
- [x] CI/CD pipeline (GitHub Actions)
- [x] Rate limiting middleware
- [x] Security best practices documentation

### In Progress 🚧
- [ ] Multi-cloud deployment (AWS + GCP)
  - [ ] Terraform infrastructure as code
  - [ ] Kubernetes manifests
  - [ ] Cloud-native services integration
- [ ] Frontend dashboard with React + Chart.js
- [ ] Advanced analytics algorithms
- [ ] Complete repository implementations

### Planned 📋
- [ ] Email reporting system
- [ ] GraphQL API layer
- [ ] Multi-tenancy support
- [ ] Machine learning predictions
- [ ] Data export pipelines

## 📝 License

This project is proprietary software created by Jonathan Reyes.

**Repository**: [https://github.com/jon3332022/Analytics_Dashboard](https://github.com/jon3332022/Analytics_Dashboard)

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📧 Support

For questions or issues:
- **Email**: esferasmxn@gmail.com
- **GitHub**: [https://github.com/jon3332022/Analytics_Dashboard](https://github.com/jon3332022/Analytics_Dashboard)

---

**Built with ❤️ using FastAPI, PostgreSQL, and Redis**
