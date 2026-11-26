#!/usr/bin/env bash
# Build steps run by Render on every deploy (see render.yaml and docs/deployment.md).
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate --no-input
python manage.py createcachetable
python manage.py bootstrap_admin
