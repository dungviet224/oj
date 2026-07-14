import sys, os
sys.path.insert(0, '/home/dmoj/online-judge')
os.environ['DJANGO_SETTINGS_MODULE'] = 'dmoj.settings'

settings_path = '/home/dmoj/online-judge/dmoj/local_settings.py'
with open(settings_path) as f:
    content = f.read()

# Remove problematic lines and add correct ones
import re
content = re.sub(r'CSRF_COOKIE_SECURE\s*=\s*True', '', content)
content = re.sub(r'SESSION_COOKIE_SECURE\s*=\s*True', '', content)

if 'SECURE_PROXY_SSL_HEADER' not in content:
    content += "\n# HTTPS\nSECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')\n"

with open(settings_path, 'w') as f:
    f.write(content)

print("Fixed CSRF settings")
