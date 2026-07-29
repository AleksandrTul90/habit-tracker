#!/bin/sh
set -e

echo "Waiting for database..."
python << 'PY'
import os
import sys
import time

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.db import connection
from django.db.utils import OperationalError

for attempt in range(30):
    try:
        connection.ensure_connection()
        print("Database is ready.")
        sys.exit(0)
    except OperationalError:
        print(f"Database unavailable, retry {attempt + 1}/30...")
        time.sleep(2)

print("Could not connect to database.")
sys.exit(1)
PY

if [ "${RUN_MIGRATE:-false}" = "true" ]; then
    echo "Applying migrations..."
    python manage.py migrate --noinput
    echo "Collecting static files..."
    python manage.py collectstatic --noinput
fi

exec "$@"
