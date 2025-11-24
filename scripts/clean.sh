#!/bin/bash
# Clean up project files

set -e

echo "🧹 Cleaning up project..."

# Stop containers
echo "🛑 Stopping Docker containers..."
docker-compose down

# Remove Python cache
echo "🗑️  Removing Python cache files..."
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
find . -type f -name "*.pyc" -delete 2>/dev/null || true
find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true

# Remove coverage files
echo "📊 Removing coverage files..."
rm -f .coverage 2>/dev/null || true
rm -rf htmlcov/ 2>/dev/null || true

echo ""
echo "✅ Cleanup completed!"
echo ""
echo "To remove Docker volumes (⚠️  will delete database):"
echo "  docker-compose down -v"

