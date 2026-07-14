import sys, os
sys.path.insert(0, '/home/dmoj/online-judge')

settings_path = '/home/dmoj/online-judge/dmoj/local_settings.py'
with open(settings_path) as f:
    content = f.read()

if 'CSRF_TRUSTED_ORIGINS' not in content:
    content += "\nCSRF_TRUSTED_ORIGINS = ['https://oj.dungviet224.site', 'http://oj.dungviet224.site']\n"
    with open(settings_path, 'w') as f:
        f.write(content)
    print("Added CSRF_TRUSTED_ORIGINS")
else:
    print("CSRF_TRUSTED_ORIGINS already exists")
