
import django
import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'proiect_tenis.settings')
django.setup()

from django.utils import timezone

def task1():
    print(f"Task executat la {timezone.now()}")
