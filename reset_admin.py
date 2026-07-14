import django, os, sys
sys.path.insert(0, '/home/dmoj/online-judge')
os.environ['DJANGO_SETTINGS_MODULE'] = 'dmoj.settings'
django.setup()
from django.contrib.auth.models import User
from django.contrib.auth import authenticate

User.objects.all().delete()
print("Deleted all users")

u = User.objects.create_superuser("admin", "admin@oj.dungviet224.site", "admin123")
print("Created:", u.username, "password ok:", u.check_password("admin123"))

auth_user = authenticate(username="admin", password="admin123")
print("Auth:", auth_user)
