import sys, os
sys.path.insert(0, '/home/dmoj/online-judge')
os.environ['DJANGO_SETTINGS_MODULE'] = 'dmoj.settings'
import django; django.setup()
from django.contrib.auth.models import User
for u in User.objects.all():
    print(f"User: {u.username}, email: {u.email}, active: {u.is_active}, staff: {u.is_staff}, super: {u.is_superuser}")
print(f"Total: {User.objects.count()}")
