#!/bin/bash
# Database migration script

set -e

echo "🗄️  Database Migration Helper"
echo ""

ACTION=${1:-"upgrade"}

case $ACTION in
    "upgrade")
        echo "⬆️  Upgrading database to latest version..."
        docker-compose exec app alembic upgrade head
        echo "✅ Database upgraded!"
        ;;
    "downgrade")
        echo "⬇️  Downgrading database by 1 version..."
        docker-compose exec app alembic downgrade -1
        echo "✅ Database downgraded!"
        ;;
    "create")
        if [ -z "$2" ]; then
            echo "❌ Error: Please provide migration message"
            echo "Usage: ./scripts/migrate.sh create 'migration message'"
            exit 1
        fi
        echo "📝 Creating new migration: $2"
        docker-compose exec app alembic revision --autogenerate -m "$2"
        echo "✅ Migration created!"
        ;;
    "history")
        echo "📜 Migration history:"
        docker-compose exec app alembic history
        ;;
    "current")
        echo "📍 Current database version:"
        docker-compose exec app alembic current
        ;;
    *)
        echo "Usage: ./scripts/migrate.sh [upgrade|downgrade|create|history|current]"
        exit 1
        ;;
esac

