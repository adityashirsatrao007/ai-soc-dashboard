#!/bin/bash
set -e

echo "=== AI SOC Dashboard - Development Setup ==="

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "Docker is not running. Please start Docker Desktop."
    exit 1
fi

# Start PostgreSQL and Redis
echo "Starting database services..."
docker compose up -d postgres redis

# Wait for PostgreSQL
echo "Waiting for PostgreSQL..."
sleep 5
until docker compose exec postgres pg_isready -U postgres; do
    sleep 1
done

# Setup Python backend
echo "Setting up Python backend..."
cd backend
python -m venv venv 2>/dev/null || true
source venv/bin/activate 2>/dev/null || source venv/Scripts/activate 2>/dev/null || true
pip install -e ".[dev]" 2>/dev/null || pip install fastapi uvicorn sqlalchemy asyncpg psycopg2-binary pydantic pydantic-settings python-jose passlib python-multipart httpx websockets structlog redis numpy scikit-learn

# Run database migrations
echo "Initializing database..."
python -c "
import asyncio
from app.core.database import init_db
asyncio.run(init_db())
print('Database tables created!')
"

cd ..

# Setup frontend
echo "Setting up frontend..."
cd frontend
npm install
cd ..

echo ""
echo "=== Setup Complete ==="
echo ""
echo "To start the application:"
echo "  Terminal 1 (Backend):  cd backend && source venv/bin/activate && uvicorn app.main:app --reload --port 8000"
echo "  Terminal 2 (Frontend): cd frontend && npm run dev"
echo "  Terminal 3 (Seed):     python scripts/seed_data.py"
echo ""
echo "Or with Docker:"
echo "  docker compose up --build"
echo ""
echo "Default login: analyst / password123"
echo "Dashboard URL: http://localhost:5173"
