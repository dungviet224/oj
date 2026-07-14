import sys, os
sys.path.insert(0, '/home/dmoj/online-judge')
os.environ['DJANGO_SETTINGS_MODULE'] = 'dmoj.settings'
import django; django.setup()
from django.contrib.auth.models import User

for u in User.objects.all():
    if not u.is_active:
        u.is_active = True
        u.set_password('dungviet224')
        u.save()
        print(f"Activated: {u.username}")

from django.contrib.auth import authenticate
auth = authenticate(username='dungviet224', password='dungviet224')
print(f"Auth test dungviet224: {auth}")
auth2 = authenticate(username='admin', password='admin123')
print(f"Auth test admin: {auth2}")
