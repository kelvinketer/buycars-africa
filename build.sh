#!/usr/bin/env bash
# Fail immediately if any command fails.
set -o errexit

# Install the dependencies declared by the project.
python -m pip install -r requirements.txt

# Collect static assets into STATIC_ROOT for WhiteNoise to serve at runtime.
python manage.py collectstatic --no-input

# Validate the Django configuration during the build.
python manage.py check --deploy
