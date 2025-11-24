#!/bin/bash
# Run tests for Mini CRM Backend

set -e

echo "🧪 Running Mini CRM Backend Tests..."
echo ""

# Check if containers are running
if ! docker-compose ps | grep -q "Up"; then
    echo "⚠️  Containers are not running. Starting..."
    docker-compose up -d
    sleep 5
fi

# Run tests
echo "📊 Running all tests..."
docker-compose exec app python -m pytest tests/ -v --cov=src --cov-report=term-missing

echo ""
echo "✅ Tests completed!"

