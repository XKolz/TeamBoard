#!/bin/sh
set -e

python manage.py makemigrations accounts workspaces
python manage.py migrate

exec "$@"
