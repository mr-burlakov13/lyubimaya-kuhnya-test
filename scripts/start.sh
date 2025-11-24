#!/bin/bash
# Start the CRM application

set -e

echo "🚀 Starting Mini CRM Backend..."

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from .env.example..."
    cp .env.example .env
    echo "✓ Created .env file. Please update it with your settings."
fi

# Start Docker containers
echo "📦 Starting Docker containers..."
docker-compose up -d

# Wait for database to be ready
echo "⏳ Waiting for database to be ready..."
sleep 5

# Check health
echo "🏥 Checking health..."
curl -s http://localhost:8000/health | python3 -m json.tool

echo ""
echo "✅ Application is running!"
echo ""
echo "📚 Available endpoints:"
echo "  - API:     http://localhost:8000"
echo "  - Swagger: http://localhost:8000/api/docs"
echo "  - ReDoc:   http://localhost:8000/api/redoc"
echo "  - Health:  http://localhost:8000/health"
echo ""
echo "To view logs: docker-compose logs -f"
echo "To stop:      docker-compose down"

