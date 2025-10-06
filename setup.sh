#!/bin/bash

# Analytics Dashboard - Quick Setup Script
# This script initializes the development environment

set -e

echo "🚀 Analytics Dashboard - Setup Script"
echo "======================================"

# Check if Poetry is installed
if ! command -v poetry &> /dev/null; then
    echo "❌ Poetry is not installed."
    echo "Install it with: curl -sSL https://install.python-poetry.org | python3 -"
    exit 1
fi

echo "✅ Poetry found"

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed."
    echo "Please install Docker Desktop: https://www.docker.com/products/docker-desktop"
    exit 1
fi

echo "✅ Docker found"

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    
    # Generate a random secret key
    SECRET_KEY=$(openssl rand -hex 32)
    
    # Update SECRET_KEY in .env (macOS compatible)
    if [[ "$OSTYPE" == "darwin"* ]]; then
        sed -i '' "s/SECRET_KEY=.*/SECRET_KEY=$SECRET_KEY/" .env
    else
        sed -i "s/SECRET_KEY=.*/SECRET_KEY=$SECRET_KEY/" .env
    fi
    
    echo "✅ .env file created with secure SECRET_KEY"
else
    echo "✅ .env file already exists"
fi

# Install Python dependencies
echo ""
echo "📦 Installing Python dependencies..."
poetry install --no-interaction

echo ""
echo "🐳 Starting Docker services (PostgreSQL, Redis)..."
docker-compose up -d postgres redis

# Wait for PostgreSQL to be ready
echo "⏳ Waiting for PostgreSQL to be ready..."
sleep 5

# Run database migrations
echo ""
echo "🗄️  Running database migrations..."
poetry run alembic upgrade head

# Seed demo data
echo ""
read -p "🌱 Do you want to seed the database with demo data? (y/N) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "📊 Seeding database with demo data..."
    poetry run python scripts/seed_data.py
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "🎉 You can now start the application:"
echo "   poetry run uvicorn app.main:app --reload"
echo ""
echo "📚 Or run all services with Docker:"
echo "   docker-compose up -d"
echo ""
echo "📖 API Documentation will be available at:"
echo "   http://localhost:8000/api/v1/docs"
echo ""
echo "Default demo users (if seeded):"
echo "   - admin/admin123 (Admin)"
echo "   - analyst/analyst123 (Analyst)"
echo "   - viewer/viewer123 (Viewer)"
