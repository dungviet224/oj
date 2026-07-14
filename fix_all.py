import sys, os
sys.path.insert(0, '/home/dmoj/online-judge')
os.environ['DJANGO_SETTINGS_MODULE'] = 'dmoj.settings'
import django; django.setup()
from django.contrib.auth.models import User

User.objects.filter(username='dungviet224').delete()
for u in User.objects.all():
    print(f"User: {u.username}, active: {u.is_active}")
