# Scriptul care porneste taskurile, rulat separat, in alta consola (Curs 9, slide 11)
import schedule
import time
import django
import os
import sys
from tenis_masa import tasks
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'proiect_tenis.settings')
django.setup()

def run_scheduler():
    schedule.every(2).seconds.do(tasks.task1)
    while True:
        schedule.run_pending()
        time.sleep(1)

if __name__ == "__main__":
    try:
        run_scheduler()
    except KeyboardInterrupt:
        print("Scheduler oprit manual.")
        sys.exit()
