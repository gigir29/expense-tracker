#!/bin/bash
set -e

echo "🚀 Starting Expense Tracker Backend..."

# Wait for PostgreSQL to be ready
echo "⏳ Waiting for PostgreSQL to be ready..."
while ! python -c "
import psycopg2
import os
import sys
try:
    conn = psycopg2.connect(
        host=os.getenv('DB_HOST', 'db'),
        port=int(os.getenv('DB_PORT', '5432')),
        user=os.getenv('DB_USER', 'postgres'),
        password=os.getenv('DB_PASSWORD', 'postgres'),
        dbname=os.getenv('DB_NAME', 'expense_tracker'),
        connect_timeout=3
    )
    conn.close()
    print('✅ PostgreSQL is ready!')
except Exception as e:
    print(f'⏳ PostgreSQL not ready yet: {e}', file=sys.stderr)
    sys.exit(1)
" 2>/dev/null; do
    echo "PostgreSQL is unavailable - sleeping"
    sleep 1
done

echo "✅ PostgreSQL is ready!"

# Run database migrations
echo "🔄 Running database migrations..."
alembic upgrade head

if [ $? -eq 0 ]; then
    echo "✅ Migrations completed successfully!"
else
    echo "❌ Migration failed!"
    exit 1
fi

# Initialize default data if needed (optional)
# python -c "from app.db.init_db import init_db; init_db()"

echo "✅ Backend initialization complete!"
echo "🌐 Starting server..."

# Execute the main command
exec "$@"

