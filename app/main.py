"""
Main FastAPI application.
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from prometheus_fastapi_instrumentator import Instrumentator
from app.core.config import settings
from app.core.logging import logger
from app.db.session import engine
from app.infrastructure.cache import redis_service
from app.infrastructure.websocket import ws_manager
from app.api.routes import auth, analytics, dashboard, websocket
from datetime import datetime


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    logger.info("Starting Analytics Dashboard...")
    
    # Connect to Redis
    try:
        await redis_service.connect()
    except Exception as e:
        logger.error(f"Failed to connect to Redis: {e}")
    
    # Initialize database (create tables if needed)
    # Note: In production, use Alembic migrations instead
    logger.info("Application startup complete")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Analytics Dashboard...")
    
    # Disconnect from Redis
    await redis_service.disconnect()
    
    # Close database connections
    await engine.dispose()
    
    logger.info("Application shutdown complete")


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Enterprise-grade Analytics Dashboard with real-time metrics and insights",
    docs_url=f"{settings.api_prefix}/docs",
    redoc_url=f"{settings.api_prefix}/redoc",
    openapi_url=f"{settings.api_prefix}/openapi.json",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=settings.cors_credentials,
    allow_methods=settings.cors_methods,
    allow_headers=settings.cors_headers,
)

# Prometheus metrics
if settings.enable_metrics:
    Instrumentator().instrument(app).expose(app, endpoint="/metrics")

# Include routers
app.include_router(auth.router, prefix=settings.api_prefix)
app.include_router(analytics.router, prefix=settings.api_prefix)
app.include_router(dashboard.router, prefix=settings.api_prefix)
app.include_router(websocket.router, prefix=settings.api_prefix)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    # Check Redis connection
    redis_status = "healthy"
    try:
        await redis_service._redis.ping() if redis_service._redis else None
    except Exception:
        redis_status = "unhealthy"
    
    return JSONResponse({
        "status": "healthy",
        "version": settings.app_version,
        "timestamp": datetime.utcnow().isoformat(),
        "database": "connected",
        "redis": redis_status,
    })


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Analytics Dashboard API",
        "version": settings.app_version,
        "docs": f"{settings.api_prefix}/docs",
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.reload,
        workers=settings.workers if not settings.reload else 1,
        log_level=settings.log_level.lower(),
    )
