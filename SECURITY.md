# 🔐 Security Best Practices

## Implemented Security Measures

### 1. Authentication & Authorization
- ✅ JWT tokens with expiration
- ✅ Password hashing with bcrypt
- ✅ Role-Based Access Control (RBAC)
- ✅ Refresh token rotation
- ✅ OAuth2 password bearer flow

### 2. Input Validation
- ✅ Pydantic schema validation
- ✅ SQL injection prevention (SQLAlchemy ORM)
- ✅ Type checking with MyPy
- ✅ Request body size limits

### 3. Rate Limiting
- ✅ Sliding window algorithm
- ✅ Per-IP and per-user limits
- ✅ Redis-backed counters
- ✅ Configurable thresholds

### 4. Data Protection
- ✅ Environment-based secrets
- ✅ No hardcoded credentials
- ✅ Secure session management
- ✅ Async password hashing

### 5. API Security
- ✅ CORS configuration
- ✅ HTTPS ready (TLS/SSL)
- ✅ Security headers
- ✅ API versioning

## 🚨 Production Checklist

### Before Deploying:

#### 1. Environment Variables
```bash
# Generate strong SECRET_KEY
openssl rand -hex 32

# Set production environment
APP_ENV=production
DEBUG=false
```

#### 2. Database Security
```bash
# Use strong passwords
DATABASE_URL=postgresql+asyncpg://user:STRONG_PASSWORD@host:5432/db

# Enable SSL connection
DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/db?ssl=require
```

#### 3. Redis Security
```bash
# Add password to Redis
REDIS_URL=redis://:PASSWORD@host:6379/0

# Enable TLS
REDIS_URL=rediss://:PASSWORD@host:6379/0
```

#### 4. Rate Limiting
```python
# Adjust based on your needs
RATE_LIMIT_CALLS=100
RATE_LIMIT_PERIOD=60
```

#### 5. CORS Origins
```bash
# Restrict to your domains only
CORS_ORIGINS=["https://yourdomain.com", "https://app.yourdomain.com"]
```

#### 6. Token Expiration
```bash
# Shorter for production
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=7
```

## 🛡️ Additional Security Recommendations

### 1. Add Security Headers
```python
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.middleware.httpsredirect import HTTPSRedirectMiddleware

# Force HTTPS in production
if settings.is_production:
    app.add_middleware(HTTPSRedirectMiddleware)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["yourdomain.com"])
```

### 2. Implement API Key Authentication (Optional)
For service-to-service communication:
```python
async def verify_api_key(api_key: str = Header(...)):
    if api_key != settings.api_key:
        raise HTTPException(status_code=403, detail="Invalid API key")
    return api_key
```

### 3. Add Request ID Tracking
```python
import uuid
from starlette.middleware.base import BaseHTTPMiddleware

class RequestIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response
```

### 4. Implement Audit Logging
Log all sensitive operations:
```python
async def audit_log(user_id: int, action: str, resource: str, details: dict):
    await db.execute(
        insert(AuditLog).values(
            user_id=user_id,
            action=action,
            resource=resource,
            details=details,
            timestamp=datetime.utcnow(),
            ip_address=request.client.host
        )
    )
```

### 5. Add CAPTCHA for Registration (Optional)
```python
from fastapi import Form
import httpx

async def verify_recaptcha(captcha_response: str):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://www.google.com/recaptcha/api/siteverify",
            data={
                "secret": settings.recaptcha_secret,
                "response": captcha_response
            }
        )
        return response.json()["success"]
```

### 6. Database Security
```sql
-- Use read-only user for analytics queries
CREATE USER analytics_readonly WITH PASSWORD 'strong_password';
GRANT SELECT ON ALL TABLES IN SCHEMA public TO analytics_readonly;

-- Use separate user for migrations
CREATE USER analytics_migrations WITH PASSWORD 'strong_password';
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO analytics_migrations;
```

### 7. Secrets Management
Consider using:
- AWS Secrets Manager
- HashiCorp Vault
- Google Secret Manager
- Azure Key Vault

Example with AWS Secrets Manager:
```python
import boto3
from botocore.exceptions import ClientError

def get_secret(secret_name: str) -> dict:
    client = boto3.client('secretsmanager', region_name='us-east-1')
    try:
        response = client.get_secret_value(SecretId=secret_name)
        return json.loads(response['SecretString'])
    except ClientError as e:
        raise e
```

### 8. Container Security
```dockerfile
# Use specific version tags
FROM python:3.11.7-slim

# Run as non-root
USER appuser

# Scan for vulnerabilities
RUN apt-get update && apt-get upgrade -y

# Remove unnecessary packages
RUN apt-get autoremove -y && apt-get clean
```

### 9. Network Security
```yaml
# docker-compose.yml
services:
  app:
    networks:
      - internal
      - external
  
  postgres:
    networks:
      - internal  # Not exposed externally

networks:
  internal:
    driver: bridge
  external:
    driver: bridge
```

### 10. Monitoring & Alerts
```python
# Alert on suspicious activity
if failed_login_attempts > 5:
    logger.warning(f"Multiple failed login attempts from {ip_address}")
    await send_alert("security@company.com", "Suspicious activity detected")
```

## 📊 Security Testing

### 1. Run Security Scans
```bash
# Scan dependencies
poetry run pip-audit

# Scan Docker images
docker scan analytics_app:latest

# Run Bandit security linter
poetry run bandit -r app/
```

### 2. Penetration Testing
- Use OWASP ZAP
- Run SQLMap tests
- Test authentication bypass
- Check for XSS vulnerabilities

### 3. Load Testing with Security
```bash
# Test rate limiting
locust -f tests/load/test_rate_limit.py

# Test DDoS protection
ab -n 10000 -c 100 http://localhost:8000/api/v1/events/
```

## 🔍 Security Monitoring

### Metrics to Track:
- Failed authentication attempts
- Rate limit violations
- Unusual API usage patterns
- Database query anomalies
- Elevated privilege usage

### Set up alerts for:
- Multiple failed logins from same IP
- Access to sensitive endpoints
- Unusual data export volumes
- Configuration changes
- New user registrations

---

## 📞 Security Incident Response

1. **Detect**: Monitor logs and metrics
2. **Respond**: Isolate affected systems
3. **Recover**: Restore from backups
4. **Learn**: Document and improve

**Emergency Contact**: esferasmxn@gmail.com
