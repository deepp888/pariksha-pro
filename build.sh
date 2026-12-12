#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate

python -c "
import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()
from apps.mocktests.models import MockTest
if MockTest.objects.count() == 0:
    print('Loading initial_data.json into Neon PostgreSQL...')
    from django.core.management import call_command
    call_command('flush', '--no-input')
    call_command('loaddata', 'initial_data.json')
    print('Data loaded successfully!')
else:
    print('Database already has data, skipping loaddata.')
"
