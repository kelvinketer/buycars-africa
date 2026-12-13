#!/usr/bin/env bash
# Fail immediately if any command fails.
set -o errexit

# Install the dependencies declared by the project.
python -m pip install -r requirements.txt

# Run committed migrations only. Migration files must be generated and
# reviewed during development, then committed to version control.
python manage.py migrate --noinput

# Collect static assets for the production server.
python manage.py collectstatic --no-input

# Run Django's deployment checks. Resolve any reported warnings before
# treating the deployment as production-ready.
python manage.py check --deploy
