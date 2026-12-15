#!/bin/sh

# Make migrations and migrate the database.
echo "Making migrations and migrating the database. "
python manage.py makemigrations --noinput
python manage.py migrate --noinput

# The admin user. The defaults (admin / admin) are for a local demo only: set DJANGO_SUPERUSER_PASSWORD elsewhere.
DJANGO_SUPERUSER_USERNAME="${DJANGO_SUPERUSER_USERNAME:-admin}" \
DJANGO_SUPERUSER_PASSWORD="${DJANGO_SUPERUSER_PASSWORD:-admin}" \
DJANGO_SUPERUSER_EMAIL="${DJANGO_SUPERUSER_EMAIL:-admin@example.com}" \
python manage.py createsuperuser --noinput || echo "The admin user already exists."

# LOAD_SAMPLE_CONCERTS=1 adds three sample concerts (concert/fixtures/sample_concerts.json).
if [ "$LOAD_SAMPLE_CONCERTS" = "1" ]; then
    python manage.py loaddata sample_concerts
fi

exec "$@"
