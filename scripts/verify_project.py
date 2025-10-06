#!/usr/bin/env python3
"""
Project verification script - checks if all components are properly set up.
"""
import os
import sys
from pathlib import Path
from typing import List, Tuple


def check_file_exists(filepath: str, description: str) -> Tuple[bool, str]:
    """Check if a file exists."""
    if Path(filepath).exists():
        return True, f"✅ {description}: {filepath}"
    return False, f"❌ {description}: {filepath} (NOT FOUND)"


def check_directory_exists(dirpath: str, description: str) -> Tuple[bool, str]:
    """Check if a directory exists."""
    if Path(dirpath).is_dir():
        return True, f"✅ {description}: {dirpath}"
    return False, f"❌ {description}: {dirpath} (NOT FOUND)"


def verify_project_structure():
    """Verify the complete project structure."""
    print("🔍 Analytics Dashboard - Project Verification")
    print("=" * 60)
    
    checks: List[Tuple[bool, str]] = []
    
    # Configuration Files
    print("\n📋 Configuration Files:")
    checks.append(check_file_exists("pyproject.toml", "Poetry config"))
    checks.append(check_file_exists(".env.example", "Env template"))
    checks.append(check_file_exists("alembic.ini", "Alembic config"))
    checks.append(check_file_exists("docker-compose.yml", "Docker Compose"))
    checks.append(check_file_exists("Dockerfile", "Dockerfile"))
    
    for passed, msg in checks[-5:]:
        print(f"  {msg}")
    
    # Core Application
    print("\n🐍 Core Application:")
    checks.append(check_file_exists("app/main.py", "Main application"))
    checks.append(check_file_exists("app/core/config.py", "Configuration"))
    checks.append(check_file_exists("app/core/logging.py", "Logging setup"))
    
    for passed, msg in checks[-3:]:
        print(f"  {msg}")
    
    # Database Layer
    print("\n🗄️  Database Layer:")
    checks.append(check_file_exists("app/db/models.py", "Database models"))
    checks.append(check_file_exists("app/db/session.py", "DB session"))
    checks.append(check_directory_exists("alembic/versions", "Migrations dir"))
    
    for passed, msg in checks[-3:]:
        print(f"  {msg}")
    
    # Domain Layer
    print("\n🏢 Domain Layer:")
    checks.append(check_file_exists("app/domain/entities.py", "Domain entities"))
    checks.append(check_file_exists("app/domain/repositories.py", "Repository interfaces"))
    
    for passed, msg in checks[-2:]:
        print(f"  {msg}")
    
    # Infrastructure Layer
    print("\n🔧 Infrastructure Layer:")
    checks.append(check_file_exists("app/infrastructure/cache/redis_service.py", "Redis service"))
    checks.append(check_file_exists("app/infrastructure/websocket/manager.py", "WebSocket manager"))
    checks.append(check_file_exists("app/infrastructure/repositories/user_repository.py", "User repository"))
    checks.append(check_file_exists("app/infrastructure/repositories/analytics_repository.py", "Analytics repository"))
    
    for passed, msg in checks[-4:]:
        print(f"  {msg}")
    
    # Services Layer
    print("\n⚙️  Services Layer:")
    checks.append(check_file_exists("app/services/auth_service.py", "Auth service"))
    checks.append(check_file_exists("app/services/analytics_service.py", "Analytics service"))
    
    for passed, msg in checks[-2:]:
        print(f"  {msg}")
    
    # API Layer
    print("\n🌐 API Layer:")
    checks.append(check_file_exists("app/api/dependencies.py", "API dependencies"))
    checks.append(check_file_exists("app/api/routes/auth.py", "Auth router"))
    checks.append(check_file_exists("app/api/routes/analytics.py", "Analytics router"))
    checks.append(check_file_exists("app/api/routes/dashboard.py", "Dashboard router"))
    checks.append(check_file_exists("app/api/routes/websocket.py", "WebSocket router"))
    checks.append(check_file_exists("app/schemas/__init__.py", "Pydantic schemas"))
    
    for passed, msg in checks[-6:]:
        print(f"  {msg}")
    
    # Tests
    print("\n🧪 Tests:")
    checks.append(check_file_exists("tests/conftest.py", "Test config"))
    checks.append(check_file_exists("tests/test_auth.py", "Auth tests"))
    checks.append(check_file_exists("tests/test_analytics.py", "Analytics tests"))
    
    for passed, msg in checks[-3:]:
        print(f"  {msg}")
    
    # Scripts
    print("\n📜 Scripts:")
    checks.append(check_file_exists("scripts/seed_data.py", "Seed data script"))
    checks.append(check_file_exists("scripts/init_env.py", "Init env script"))
    checks.append(check_file_exists("setup.sh", "Setup script"))
    
    for passed, msg in checks[-3:]:
        print(f"  {msg}")
    
    # Documentation
    print("\n📚 Documentation:")
    checks.append(check_file_exists("README.md", "Main README"))
    checks.append(check_file_exists("SETUP_GUIDE.md", "Setup guide"))
    checks.append(check_file_exists("PROJECT_SUMMARY.md", "Project summary"))
    checks.append(check_file_exists("ARCHITECTURE.md", "Architecture docs"))
    
    for passed, msg in checks[-4:]:
        print(f"  {msg}")
    
    # Monitoring
    print("\n📊 Monitoring:")
    checks.append(check_file_exists("monitoring/prometheus.yml", "Prometheus config"))
    checks.append(check_file_exists("templates/dashboard.html", "Dashboard template"))
    
    for passed, msg in checks[-2:]:
        print(f"  {msg}")
    
    # CI/CD
    print("\n🚀 CI/CD:")
    checks.append(check_file_exists(".github/workflows/ci.yml", "GitHub Actions"))
    
    for passed, msg in checks[-1:]:
        print(f"  {msg}")
    
    # Summary
    print("\n" + "=" * 60)
    total = len(checks)
    passed = sum(1 for check, _ in checks if check)
    failed = total - passed
    
    print(f"\n📊 Verification Summary:")
    print(f"  Total checks: {total}")
    print(f"  ✅ Passed: {passed}")
    print(f"  ❌ Failed: {failed}")
    
    if failed == 0:
        print("\n🎉 All checks passed! Project structure is complete.")
        print("\n📝 Next steps:")
        print("  1. Run: python scripts/init_env.py")
        print("  2. Run: ./setup.sh")
        print("  3. Start: docker-compose up -d")
        print("  4. Visit: http://localhost:8000/api/v1/docs")
        return 0
    else:
        print("\n⚠️  Some files are missing. Please review the failed checks above.")
        return 1


if __name__ == "__main__":
    sys.exit(verify_project_structure())
