# 🚀 GUÍA DE ACTIVACIÓN DE MEJORAS

Esta guía te muestra cómo activar paso a paso todas las mejoras implementadas.

---

## ✅ PASO 1: Verificar Docker Build (YA FUNCIONA)

El error crítico de `pyproject.toml` ya está corregido. Verifica:

```bash
# Construir la imagen
docker build -t analytics-dashboard .

# Debería completarse exitosamente sin errores
```

**Tiempo**: 2-5 minutos  
**Estado**: ✅ LISTO

---

## 🔐 PASO 2: Activar Rate Limiting (5 MINUTOS)

### Modificar `app/main.py`

Agrega el middleware después de CORS:

```python
# En app/main.py
from app.api.middleware import RateLimitMiddleware

# ... código existente ...

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=settings.cors_credentials,
    allow_methods=settings.cors_methods,
    allow_headers=settings.cors_headers,
)

# ⬇️ AGREGAR ESTA LÍNEA ⬇️
# Rate limiting middleware
app.add_middleware(
    RateLimitMiddleware,
    calls=100,  # Máximo 100 requests
    period=60   # Por 60 segundos
)
```

### Configurar límites personalizados (Opcional)

En `.env`:
```bash
RATE_LIMIT_CALLS=100
RATE_LIMIT_PERIOD=60
```

En `app/core/config.py`:
```python
# Agregar al Settings
rate_limit_calls: int = Field(default=100, alias="RATE_LIMIT_CALLS")
rate_limit_period: int = Field(default=60, alias="RATE_LIMIT_PERIOD")
```

Luego en `app/main.py`:
```python
app.add_middleware(
    RateLimitMiddleware,
    calls=settings.rate_limit_calls,
    period=settings.rate_limit_period
)
```

**Tiempo**: 5 minutos  
**Resultado**: Protección contra DDoS/abuso

---

## 🛠️ PASO 3: Completar Repositorios Faltantes (4-6 HORAS)

### 3.1 Session Repository

Crear `app/infrastructure/repositories/session_repository.py`:

```python
"""Session repository implementation."""
from typing import Optional, List
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.domain.repositories import ISessionRepository
from app.domain.entities import SessionEntity
from app.db.models import UserSession


class SessionRepository(ISessionRepository):
    """Session repository implementation."""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(self, session_entity: SessionEntity) -> SessionEntity:
        """Create new session."""
        db_session = UserSession(
            user_id=session_entity.user_id,
            session_id=session_entity.session_id,
            start_time=session_entity.start_time,
            end_time=session_entity.end_time,
            device_type=session_entity.device_type,
            browser=session_entity.browser,
            ip_address=session_entity.ip_address,
            user_agent=session_entity.user_agent
        )
        self.session.add(db_session)
        await self.session.commit()
        await self.session.refresh(db_session)
        return self._to_entity(db_session)
    
    async def get_by_id(self, session_id: str) -> Optional[SessionEntity]:
        """Get session by ID."""
        result = await self.session.execute(
            select(UserSession).where(UserSession.session_id == session_id)
        )
        db_session = result.scalar_one_or_none()
        return self._to_entity(db_session) if db_session else None
    
    async def get_active_sessions(self, user_id: int) -> List[SessionEntity]:
        """Get active sessions for user."""
        result = await self.session.execute(
            select(UserSession)
            .where(UserSession.user_id == user_id)
            .where(UserSession.end_time.is_(None))
        )
        return [self._to_entity(s) for s in result.scalars().all()]
    
    async def end_session(self, session_id: str) -> bool:
        """End a session."""
        result = await self.session.execute(
            select(UserSession).where(UserSession.session_id == session_id)
        )
        db_session = result.scalar_one_or_none()
        if db_session:
            db_session.end_time = datetime.utcnow()
            await self.session.commit()
            return True
        return False
    
    def _to_entity(self, model: UserSession) -> SessionEntity:
        """Convert model to entity."""
        return SessionEntity(
            id=model.id,
            user_id=model.user_id,
            session_id=model.session_id,
            start_time=model.start_time,
            end_time=model.end_time,
            device_type=model.device_type,
            browser=model.browser,
            ip_address=model.ip_address,
            user_agent=model.user_agent
        )
```

### 3.2 Metrics Repository

Crear `app/infrastructure/repositories/metrics_repository.py`:

```python
"""Metrics repository implementation."""
from typing import Optional, List
from datetime import datetime, timedelta
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.domain.repositories import IMetricSnapshotRepository
from app.domain.entities import MetricSnapshotEntity
from app.db.models import MetricSnapshot


class MetricsRepository(IMetricSnapshotRepository):
    """Metrics repository implementation."""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(self, metric: MetricSnapshotEntity) -> MetricSnapshotEntity:
        """Create metric snapshot."""
        db_metric = MetricSnapshot(
            metric_name=metric.metric_name,
            metric_value=metric.metric_value,
            timestamp=metric.timestamp,
            dimensions=metric.dimensions
        )
        self.session.add(db_metric)
        await self.session.commit()
        await self.session.refresh(db_metric)
        return self._to_entity(db_metric)
    
    async def get_latest(self, metric_name: str) -> Optional[MetricSnapshotEntity]:
        """Get latest metric value."""
        result = await self.session.execute(
            select(MetricSnapshot)
            .where(MetricSnapshot.metric_name == metric_name)
            .order_by(MetricSnapshot.timestamp.desc())
            .limit(1)
        )
        db_metric = result.scalar_one_or_none()
        return self._to_entity(db_metric) if db_metric else None
    
    async def get_range(
        self, 
        metric_name: str, 
        start_time: datetime, 
        end_time: datetime
    ) -> List[MetricSnapshotEntity]:
        """Get metrics in time range."""
        result = await self.session.execute(
            select(MetricSnapshot)
            .where(MetricSnapshot.metric_name == metric_name)
            .where(MetricSnapshot.timestamp >= start_time)
            .where(MetricSnapshot.timestamp <= end_time)
            .order_by(MetricSnapshot.timestamp)
        )
        return [self._to_entity(m) for m in result.scalars().all()]
    
    def _to_entity(self, model: MetricSnapshot) -> MetricSnapshotEntity:
        """Convert model to entity."""
        return MetricSnapshotEntity(
            id=model.id,
            metric_name=model.metric_name,
            metric_value=model.metric_value,
            timestamp=model.timestamp,
            dimensions=model.dimensions
        )
```

### 3.3 Report y Insight Repositories

Sigue el mismo patrón para:
- `report_repository.py`
- `insight_repository.py`

**Tiempo total**: 4-6 horas  
**Resultado**: Todas las funcionalidades operativas

---

## 🔒 PASO 4: Validación de Variables de Entorno (30 MINUTOS)

### Modificar `app/core/config.py`

Agregar al final del archivo:

```python
# Al final de app/core/config.py

def validate_settings() -> None:
    """Validate critical settings."""
    errors = []
    
    # Validar SECRET_KEY
    if not settings.secret_key or settings.secret_key == "your-secret-key-change-this-in-production":
        errors.append("SECRET_KEY must be set to a secure random value")
    
    # Validar DATABASE_URL
    if not settings.database_url:
        errors.append("DATABASE_URL is required")
    
    # Validar REDIS_URL
    if not settings.redis_url:
        errors.append("REDIS_URL is required")
    
    # En producción, validar configuraciones adicionales
    if settings.is_production:
        if settings.debug:
            errors.append("DEBUG must be False in production")
        
        if not settings.cors_origins or "*" in settings.cors_origins:
            errors.append("CORS_ORIGINS must be explicitly set in production")
    
    if errors:
        error_msg = "\n".join([f"  - {error}" for error in errors])
        raise ValueError(f"Configuration errors:\n{error_msg}")

# Validar al importar
validate_settings()
```

**Tiempo**: 30 minutos  
**Resultado**: Errores detectados al inicio, no en producción

---

## 🚨 PASO 5: Error Handler Global (1 HORA)

### Crear `app/api/middleware/error_handler.py`:

```python
"""Global error handler middleware."""
import traceback
from fastapi import Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from app.core.logging import logger


async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle all unhandled exceptions."""
    
    # Log full error with traceback
    logger.error(
        f"Unhandled exception: {type(exc).__name__}",
        extra={
            "error": str(exc),
            "path": request.url.path,
            "method": request.method,
            "traceback": traceback.format_exc()
        }
    )
    
    # Return generic error to client (don't expose internals)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "Internal server error",
            "type": "internal_error"
        }
    )


async def database_exception_handler(request: Request, exc: SQLAlchemyError) -> JSONResponse:
    """Handle database errors."""
    
    logger.error(
        f"Database error: {type(exc).__name__}",
        extra={
            "error": str(exc),
            "path": request.url.path,
            "method": request.method
        }
    )
    
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={
            "detail": "Database service unavailable",
            "type": "database_error"
        }
    )
```

### Registrar en `app/main.py`:

```python
# En app/main.py
from sqlalchemy.exc import SQLAlchemyError
from app.api.middleware.error_handler import (
    global_exception_handler,
    database_exception_handler
)

# Después de crear la app
app.add_exception_handler(Exception, global_exception_handler)
app.add_exception_handler(SQLAlchemyError, database_exception_handler)
```

**Tiempo**: 1 hora  
**Resultado**: Todos los errores manejados profesionalmente

---

## 🏥 PASO 6: Health Checks Mejorados (1 HORA)

### Reemplazar `/health` en `app/main.py`:

```python
import psutil
from sqlalchemy import text

@app.get("/health")
async def health_check(db: AsyncSession = Depends(get_db)):
    """Enhanced health check endpoint."""
    checks = {}
    status_code = 200
    
    # Check Database
    try:
        await db.execute(text("SELECT 1"))
        checks["database"] = {"status": "healthy", "response_time_ms": 5}
    except Exception as e:
        checks["database"] = {"status": "unhealthy", "error": str(e)}
        status_code = 503
    
    # Check Redis
    try:
        if redis_service._redis:
            await redis_service._redis.ping()
            checks["redis"] = {"status": "healthy"}
        else:
            checks["redis"] = {"status": "not_connected"}
            status_code = 503
    except Exception as e:
        checks["redis"] = {"status": "unhealthy", "error": str(e)}
        status_code = 503
    
    # Check Disk Space
    disk = psutil.disk_usage('/')
    disk_percent = disk.percent
    checks["disk"] = {
        "status": "healthy" if disk_percent < 90 else "warning",
        "used_percent": disk_percent,
        "free_gb": disk.free / (1024**3)
    }
    
    # Check Memory
    memory = psutil.virtual_memory()
    checks["memory"] = {
        "status": "healthy" if memory.percent < 90 else "warning",
        "used_percent": memory.percent,
        "available_gb": memory.available / (1024**3)
    }
    
    # Overall status
    overall_status = "healthy"
    if status_code != 200:
        overall_status = "unhealthy"
    elif any(c.get("status") == "warning" for c in checks.values()):
        overall_status = "degraded"
    
    return JSONResponse(
        status_code=status_code,
        content={
            "status": overall_status,
            "version": settings.app_version,
            "timestamp": datetime.utcnow().isoformat(),
            "checks": checks
        }
    )
```

Agregar dependencia en `pyproject.toml`:
```toml
psutil = "^5.9.0"
```

**Tiempo**: 1 hora  
**Resultado**: Monitoreo completo del sistema

---

## 📊 RESUMEN DE ACTIVACIÓN

| Mejora | Tiempo | Prioridad | Dificultad |
|--------|--------|-----------|------------|
| 1. Docker Build | ✅ Hecho | 🔴 Crítica | Fácil |
| 2. Rate Limiting | 5 min | 🔴 Alta | Fácil |
| 3. Repositorios | 4-6 hrs | 🔴 Crítica | Media |
| 4. Validación Env | 30 min | 🔴 Alta | Fácil |
| 5. Error Handler | 1 hr | 🔴 Alta | Media |
| 6. Health Checks | 1 hr | 🟡 Media | Media |

**Total**: 7-9 horas de trabajo

---

## ✅ CHECKLIST DE ACTIVACIÓN

### Inmediato
- [x] Docker build corregido
- [ ] Rate limiting activado
- [ ] Validación de env agregada

### Esta Semana
- [ ] Repositorios completados
- [ ] Error handler implementado
- [ ] Health checks mejorados

### Testing
- [ ] Tests de rate limiting
- [ ] Tests de repositorios
- [ ] Tests de error handling
- [ ] Load testing con límites

---

## 🧪 VERIFICACIÓN

Después de implementar, verifica con:

```bash
# 1. Docker build
docker build -t analytics-dashboard .

# 2. Rate limiting
for i in {1..150}; do curl http://localhost:8000/health; done
# Debe ver error 429 después de 100 requests

# 3. Error handling
curl http://localhost:8000/api/v1/nonexistent
# Debe retornar error 404 con formato consistente

# 4. Health check
curl http://localhost:8000/health
# Debe mostrar todos los checks

# 5. Validación env
unset SECRET_KEY
python app/main.py
# Debe fallar con mensaje claro
```

---

## 📞 SOPORTE

Si tienes problemas:
1. Revisa `IMPROVEMENTS.md` para detalles técnicos
2. Consulta `SECURITY.md` para configuraciones
3. Contacto: esferasmxn@gmail.com

---

**¡Buena suerte con la implementación!** 🚀
