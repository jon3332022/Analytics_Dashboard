#!/usr/bin/env python3
"""
Initialize .env file with secure random SECRET_KEY
"""
import secrets
import os
from pathlib import Path


def generate_secret_key() -> str:
    """Generate a secure random secret key."""
    return secrets.token_hex(32)


def create_env_file():
    """Create .env file from .env.example with generated SECRET_KEY."""
    project_root = Path(__file__).parent.parent
    env_example = project_root / ".env.example"
    env_file = project_root / ".env"
    
    if env_file.exists():
        response = input(f"{env_file} already exists. Overwrite? (y/N): ")
        if response.lower() != 'y':
            print("Aborted.")
            return
    
    if not env_example.exists():
        print(f"Error: {env_example} not found!")
        return
    
    # Read template
    with open(env_example, 'r') as f:
        content = f.read()
    
    # Generate and replace SECRET_KEY
    secret_key = generate_secret_key()
    content = content.replace(
        'SECRET_KEY=your-secret-key-change-this-in-production',
        f'SECRET_KEY={secret_key}'
    )
    
    # Write .env file
    with open(env_file, 'w') as f:
        f.write(content)
    
    print(f"✅ Created {env_file}")
    print(f"🔑 Generated SECRET_KEY: {secret_key[:20]}...")
    print("\n📝 Review and update other settings in .env as needed:")
    print("   - DATABASE_URL")
    print("   - REDIS_URL")
    print("   - CORS_ORIGINS")
    print("   - APP_ENV (development/production)")


if __name__ == "__main__":
    create_env_file()
