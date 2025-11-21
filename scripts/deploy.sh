#!/bin/bash

echo "🐳 Starting Backend with Docker..."

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ .env file not found. Creating from example..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your actual tokens before running again!"
    exit 1
fi

# Build and start services
echo "🚀 Building and starting Docker containers..."
docker-compose up -d --build

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 10

# Run database migrations for main database
echo "🗃️ Running database migrations..."
docker-compose exec app alembic revision --autogenerate -m "initial"
docker-compose exec app alembic upgrade head

# Seed main database
echo "🌱 Seeding main database..."
docker-compose exec app python -m scripts.seed

echo "✅ All services are running!"
echo ""
echo "🌐 API Docs: http://localhost:8000/docs"
echo "🛠️  Database Admin: http://localhost:8080"
echo "🧪 Run tests: ./run_tests.sh"
echo ""
echo "📊 View logs: docker-compose logs -f"
echo "🛑 Stop services: docker-compose down"