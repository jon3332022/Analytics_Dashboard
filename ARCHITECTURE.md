# 🏗️ Architecture Documentation

## System Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT LAYER                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │   Web UI     │  │  Mobile App  │  │  External Services   │  │
│  │ (Dashboard)  │  │              │  │  (3rd Party APIs)    │  │
│  └──────────────┘  └──────────────┘  └──────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                         API LAYER                                │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │                   FastAPI Application                      │  │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  │  │
│  │  │   Auth   │  │Analytics │  │Dashboard │  │WebSocket │  │  │
│  │  │  Router  │  │  Router  │  │  Router  │  │  Router  │  │  │
│  │  └──────────┘  └──────────┘  └──────────┘  └──────────┘  │  │
│  │                                                             │  │
│  │  ┌─────────────────────────────────────────────────────┐  │  │
│  │  │           Middleware & Dependencies                  │  │  │
│  │  │  • CORS  • JWT Auth  • Rate Limiting  • Logging    │  │  │
│  │  └─────────────────────────────────────────────────────┘  │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      APPLICATION LAYER                           │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │                    Services / Use Cases                    │  │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐ │  │
│  │  │    Auth      │  │  Analytics   │  │   Report         │ │  │
│  │  │   Service    │  │   Service    │  │  Generator       │ │  │
│  │  └──────────────┘  └──────────────┘  └──────────────────┘ │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                        DOMAIN LAYER                              │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │                   Business Entities                        │  │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  │  │
│  │  │   User   │  │  Event   │  │ Session  │  │ Metrics  │  │  │
│  │  │  Entity  │  │  Entity  │  │  Entity  │  │  Entity  │  │  │
│  │  └──────────┘  └──────────┘  └──────────┘  └──────────┘  │  │
│  └───────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │              Repository Interfaces (Ports)                 │  │
│  │  • IUserRepository  • IAnalyticsRepository                │  │
│  │  • ISessionRepository  • IMetricsRepository               │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    INFRASTRUCTURE LAYER                          │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │              Repository Implementations                    │  │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐ │  │
│  │  │     User     │  │  Analytics   │  │    Session       │ │  │
│  │  │  Repository  │  │  Repository  │  │   Repository     │ │  │
│  │  └──────────────┘  └──────────────┘  └──────────────────┘ │  │
│  └───────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │                External Services                           │  │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐ │  │
│  │  │    Redis     │  │  WebSocket   │  │   Prometheus     │ │  │
│  │  │   Service    │  │   Manager    │  │    Exporter      │ │  │
│  │  └──────────────┘  └──────────────┘  └──────────────────┘ │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                     PERSISTENCE LAYER                            │
│  ┌─────────────────────┐         ┌─────────────────────────┐    │
│  │    PostgreSQL       │         │        Redis            │    │
│  │  ┌──────────────┐   │         │  ┌──────────────────┐   │    │
│  │  │   Analytics  │   │         │  │  Cache / PubSub  │   │    │
│  │  │     Data     │   │         │  └──────────────────┘   │    │
│  │  └──────────────┘   │         └─────────────────────────┘    │
│  │  ┌──────────────┐   │                                         │
│  │  │    Users     │   │         ┌─────────────────────────┐    │
│  │  └──────────────┘   │         │      Prometheus         │    │
│  │  ┌──────────────┐   │         │  ┌──────────────────┐   │    │
│  │  │   Metrics    │   │         │  │  Time Series DB  │   │    │
│  │  └──────────────┘   │         │  └──────────────────┘   │    │
│  └─────────────────────┘         └─────────────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
```

## Data Flow Diagram

### Event Ingestion Flow

```
┌────────┐
│ Client │
└────┬───┘
     │ POST /api/v1/events/
     ▼
┌─────────────────┐
│  API Router     │
│  (FastAPI)      │
└────┬────────────┘
     │ Validate (Pydantic)
     ▼
┌─────────────────┐
│ Analytics       │
│ Service         │
└────┬────────────┘
     │
     ├──────────────────┐
     │                  │
     ▼                  ▼
┌─────────────┐    ┌──────────────┐
│ PostgreSQL  │    │   Redis      │
│  (Store)    │    │ (Invalidate) │
└─────────────┘    └──────────────┘
     │                  │
     │                  ▼
     │            ┌──────────────┐
     │            │  WebSocket   │
     │            │   Broadcast  │
     │            └──────┬───────┘
     │                   │
     │                   ▼
     │            ┌──────────────┐
     │            │  Connected   │
     │            │   Clients    │
     └────────────┴──────────────┘
```

### Authentication Flow

```
┌────────┐
│ Client │
└────┬───┘
     │ POST /auth/login
     │ (username, password)
     ▼
┌─────────────────┐
│  Auth Router    │
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│  Auth Service   │
│  • Verify Pass  │
│  • Create JWT   │
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│  Return Tokens  │
│  • Access Token │
│  • Refresh Token│
└────┬────────────┘
     │
     ▼
┌────────────────────────┐
│ Subsequent Requests    │
│ Header:                │
│ Authorization: Bearer  │
│ <access_token>         │
└────────────────────────┘
```

### Real-time Dashboard Updates

```
┌────────────┐
│  Browser   │
└──┬─────────┘
   │ 1. HTTP GET /dashboard/metrics
   ▼
┌──────────────┐
│ API Response │  ← Check Redis Cache
└──┬───────────┘
   │ 2. Open WebSocket ws://...
   ▼
┌──────────────────┐
│ WebSocket Manager│
└──┬───────────────┘
   │ 3. Listen for events
   │
   │ ┌─────────────────┐
   └─┤ Event Ingestion │
     └────┬────────────┘
          │ 4. Publish to Redis
          ▼
     ┌─────────────┐
     │ Redis PubSub│
     └────┬────────┘
          │ 5. Broadcast
          ▼
     ┌──────────────────┐
     │ WebSocket Manager│
     └────┬─────────────┘
          │ 6. Send to clients
          ▼
     ┌──────────────┐
     │   Browser    │
     │  (Updates UI)│
     └──────────────┘
```

## Component Interaction

### Clean Architecture Layers

```
┌───────────────────────────────────────────────────────┐
│  Dependency Rule: Inner layers don't know outer layers │
└───────────────────────────────────────────────────────┘

    ┌─────────────────────────────────────────┐
    │         External Interfaces             │  ← API Layer
    │  (FastAPI Routes, WebSocket, CLI)       │
    └────────────────┬────────────────────────┘
                     │
    ┌────────────────▼────────────────────────┐
    │       Application Services              │  ← Use Cases
    │  (Analytics, Auth, Reports)             │
    └────────────────┬────────────────────────┘
                     │
    ┌────────────────▼────────────────────────┐
    │          Domain Layer                   │  ← Core Business
    │  (Entities, Value Objects, Interfaces)  │
    └────────────────┬────────────────────────┘
                     │
    ┌────────────────▼────────────────────────┐
    │       Infrastructure Layer              │  ← Implementations
    │  (Repositories, Redis, DB, WebSocket)   │
    └─────────────────────────────────────────┘
```

## Technology Stack Details

### Backend Stack

```
Python 3.11+
├── FastAPI (Web Framework)
│   ├── Pydantic (Validation)
│   ├── Starlette (ASGI)
│   └── Uvicorn (Server)
├── SQLAlchemy 2.x (ORM)
│   ├── Alembic (Migrations)
│   └── AsyncPG (Async Driver)
├── Redis
│   ├── Caching
│   └── Pub/Sub
└── Security
    ├── python-jose (JWT)
    ├── passlib (Password Hash)
    └── bcrypt (Algorithm)
```

### Infrastructure Stack

```
Docker Ecosystem
├── PostgreSQL 16
├── Redis 7
├── Prometheus
├── Grafana
└── App Container
    └── Multi-stage Build
```

### Development Stack

```
Code Quality
├── Black (Formatter)
├── Ruff (Linter)
├── MyPy (Type Checker)
└── Pre-commit (Hooks)

Testing
├── pytest (Framework)
├── pytest-asyncio (Async Tests)
├── httpx (HTTP Client)
└── Faker (Test Data)
```

## Scalability Considerations

### Horizontal Scaling

```
┌─────────────┐
│ Load Balancer│
│   (nginx)    │
└──────┬───────┘
       │
   ┌───┴────┬───────────┬──────────┐
   │        │           │          │
   ▼        ▼           ▼          ▼
┌──────┐ ┌──────┐   ┌──────┐   ┌──────┐
│ App1 │ │ App2 │   │ App3 │   │ AppN │
└───┬──┘ └───┬──┘   └───┬──┘   └───┬──┘
    │        │           │          │
    └────────┴───────────┴──────────┘
                   │
        ┌──────────┴──────────┐
        │                     │
        ▼                     ▼
    ┌─────────┐          ┌────────┐
    │PostgreSQL│         │ Redis  │
    │(Primary) │         │Cluster │
    └────┬─────┘         └────────┘
         │
    ┌────┴─────┐
    │          │
    ▼          ▼
┌─────────┐ ┌─────────┐
│Replica1 │ │Replica2 │
└─────────┘ └─────────┘
```

### Caching Strategy

```
Request Flow with Caching:

Client Request
     │
     ▼
┌──────────────┐
│ Check Redis  │ ← L1 Cache (60s TTL)
└──────┬───────┘
       │
    ┌──▼──┐
    │Hit? │
    └──┬──┘
   Yes │ No
       │  │
       │  ▼
       │ ┌──────────────┐
       │ │Query Database│
       │ └──────┬───────┘
       │        │
       │        ▼
       │ ┌──────────────┐
       │ │ Store in     │
       │ │ Redis Cache  │
       │ └──────┬───────┘
       │        │
       └────────┘
            │
            ▼
      Return Response
```

## Security Architecture

### Authentication & Authorization Flow

```
┌─────────────────────────────────────────────┐
│              Security Layers                 │
├─────────────────────────────────────────────┤
│  1. HTTPS/TLS Encryption                    │
├─────────────────────────────────────────────┤
│  2. JWT Token Validation                    │
│     • Signature Verification                │
│     • Expiration Check                      │
│     • Token Type Validation                 │
├─────────────────────────────────────────────┤
│  3. Role-Based Access Control (RBAC)        │
│     • Admin (Full Access)                   │
│     • Analyst (Read + Analyze)              │
│     • Viewer (Read Only)                    │
├─────────────────────────────────────────────┤
│  4. Input Validation                        │
│     • Pydantic Schema Validation            │
│     • SQL Injection Prevention (ORM)        │
│     • XSS Protection                        │
├─────────────────────────────────────────────┤
│  5. Rate Limiting (Future)                  │
├─────────────────────────────────────────────┤
│  6. Audit Logging                           │
└─────────────────────────────────────────────┘
```

## Monitoring & Observability

### Metrics Collection

```
Application Metrics
        │
        ▼
┌───────────────┐
│  Prometheus   │
│  Instrumentor │
└───────┬───────┘
        │
        ▼
┌───────────────┐
│  Prometheus   │
│   Server      │
└───────┬───────┘
        │
        ▼
┌───────────────┐
│   Grafana     │
│  Dashboards   │
└───────────────┘

Logs
 │
 ▼
┌────────────┐
│   Loguru   │
│   Logger   │
└─────┬──────┘
      │
      ├──► JSON Format
      ├──► File Rotation
      └──► Error Tracking
```

## Performance Optimizations

1. **Database Indexes**
   - Composite indexes on frequently queried columns
   - Partial indexes for specific conditions
   - GIN indexes for JSONB columns

2. **Connection Pooling**
   - SQLAlchemy: 20 pool size, 40 max overflow
   - Redis: 50 max connections

3. **Async Everything**
   - Async database queries
   - Async Redis operations
   - Non-blocking I/O

4. **Query Optimization**
   - Batch operations for bulk inserts
   - Aggregated metrics for dashboard
   - Pre-computed snapshots

5. **Caching Strategy**
   - Redis for frequently accessed data
   - Smart cache invalidation
   - TTL-based expiration

---

This architecture provides a solid foundation for an enterprise-grade analytics platform that is scalable, maintainable, and performant.
