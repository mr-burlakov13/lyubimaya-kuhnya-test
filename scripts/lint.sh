#!/bin/bash
# Run code quality checks

set -e

echo "🔍 Running code quality checks..."
echo ""

# Check if containers are running
if ! docker-compose ps | grep -q "Up"; then
    echo "⚠️  Containers are not running. Starting..."
    docker-compose up -d
    sleep 5
fi

echo "1️⃣ Running Ruff..."
docker-compose exec app python -m ruff check src/ || true

echo ""
echo "2️⃣ Running Mypy..."
docker-compose exec app python -m mypy src/ --ignore-missing-imports || true

echo ""
echo "✅ Code quality checks completed!"

