import sys, os
sys.path.insert(0, '/home/dmoj/online-judge')
os.environ['DJANGO_SETTINGS_MODULE'] = 'dmoj.settings'
import django; django.setup()
from django.contrib.auth import authenticate
from django.contrib.auth.models import User

# Check all users
for u in User.objects.all():
    print(f"User: {u.username}, active: {u.is_active}, backend: {u.backend if hasattr(u, 'backend') else 'N/A'}")

# Test auth
a = authenticate(username='admin', password='admin123')
print(f"admin auth: {a}")
