# OJ Deployment Guide (VNOI-Admin fork)

This document records fixes and configurations applied to deploy
VNOI-Admin/OnlineJudge on Ubuntu with working C, C++03, Python3, Java
grading and real-time submission updates.

---

## 1. Language Keys Must Match Judge Executors

The database \Language\ table keys are case-sensitive and must match
the executor keys returned by the judge daemon.

**Check actual executor keys from judge:**
\\\ash
sudo -u dmoj /home/dmoj/judge-venv/bin/python -c "from dmoj import judgeenv; j=judgeenv.Env(['--usage']); executors=j.get_executors(); print(list(executors.keys()))"
\\\

**Fix (migrate or rename in DB):**
\\\python
lang = Language.objects.get(key='c')
lang.key = 'C'
lang.save()
# Same for: cpp->CPP03, python->PY3, cpp20->CPP20
\\\

The bridge's \judge_handler.py\ now handles case-insensitive matching:
\\\python
executor_keys = {k.lower(): k for k in self.executors.keys()}
matched_languages = [lang for lang in langs if lang.key.lower() in executor_keys]
\\\

---

## 2. Problem allowed_languages vs LanguageLimit

\LanguageLimit\ only sets per-problem limits. The problem-level
\llowed_languages\ M2M must also be set separately:

\\\python
p = Problem.objects.get(code='hello')
p.allowed_languages.set(Language.objects.all())
\\\

Both are required for the judge to accept submissions.

---

## 3. Event Daemon Setup

### Architecture
- \websocket/daemon.js\ - Node.js WebSocket relay
  - Port 9995: HTTP long-poll (for browsers w/o WebSocket)
  - Port 9996: WebSocket receiver (browser connects via nginx)
  - Port 9997: WebSocket sender (Django/bridge posts events here)

### Config (\websocket/config.js\)
\\\javascript
export default {
  get_host: '127.0.0.1',
  get_port: 9996,
  post_host: '127.0.0.1',
  post_port: 9997,
  http_host: '127.0.0.1',
  http_port: 9995,
  max_queue: 50,
  max_filter: 5,
  max_body_size: 200,
  long_poll_timeout: 60000,
};
\\\

### \local_settings.py\
\\\python
EVENT_DAEMON_USE = True
EVENT_DAEMON_POST = 'ws://localhost:9997/'
EVENT_DAEMON_GET = 'ws://localhost:9996/'
EVENT_DAEMON_KEY = None  # Daemon doesn't use auth by default
EVENT_DAEMON_GET_SSL = 'wss://oj.yourdomain.com/channels/'
EVENT_DAEMON_POLL_SSL = 'https://oj.yourdomain.com/channels/'
\\\

### Nginx (WebSocket proxy)
\\\
ginx
location /channels/ {
    proxy_pass http://127.0.0.1:9996;
    proxy_http_version 1.1;
    proxy_set_header Upgrade \;
    proxy_set_header Connection "upgrade";
    proxy_set_header Host \System.Management.Automation.Internal.Host.InternalHost;
    proxy_read_timeout 86400;
}
\\\

### Supervisor (\/etc/supervisor/conf.d/dmoj-websocket.conf\)
\\\ini
[program:dmoj-websocket]
command=/usr/bin/node /home/dmoj/online-judge/websocket/daemon.js
directory=/home/dmoj/online-judge/websocket
user=dmoj
autostart=true
autorestart=true
stderr_logfile=/home/dmoj/log/websocket.err.log
stdout_logfile=/home/dmoj/log/websocket.out.log
\\\

---

## 4. Template Context

\judge/template_context.py\ must include \EVENT_DAEMON_USE\:

\\\python
def comet_location(request):
    ...
    return {
        'EVENT_DAEMON_LOCATION': websocket,
        'EVENT_DAEMON_POLL_LOCATION': poll,
        'EVENT_LAST_MSG': event.last(),
        'EVENT_DAEMON_USE': settings.EVENT_DAEMON_USE,
    }
\\\

\	emplates/base.html\ creates the \WSEventDispatcher\ based on
\EVENT_DAEMON_USE\ (not \EVENT_LAST_MSG\ which is 0 when no events
have been posted yet).

---

## 5. Critical Bug: Daemon Catch-Up Uses \>=\ Not \>\

In \websocket/daemon.js\, the \messagesCatchUp\ function:

\\\javascript
// BEFORE (bug): browser misses grading-end when last_msg == event.id
if (message.id > client.lastMessage) { ... }

// AFTER (fix): browser receives event even when last_msg equals event id
if (message.id >= client.lastMessage) { ... }
\\\

**When this bug triggers:**
1. Judge finishes between DB query and \event.last()\ in context processor
2. \submission.is_graded\ is still False (cached) → JS event listener included
3. \EVENT_LAST_MSG\ >= grading-end event id → browser connects with \last_msg == event_id\
4. Catch-up: \event_id > event_id\ = **false** → event skipped!
5. Page stuck on "In progress..." forever → user must reload

Note: the HTTP long-poll still uses \>\ (correct, prevents duplicates
in polling).

---

## 6. Registration Auto-Activation & Auto-Login

\judge/views/register.py\:
- Override \RegistrationView.get_success_url\ to redirect to user page
- Override \RegistrationView.create_profile\ to auto-activate
- Set \REGISTRATION_AUTO_LOGIN = True\ in settings
- Set \ACCOUNT_ACTIVATION_DAYS = 7\ (still needed by registration backend)

---

## 7. ASGI Application

\dmoj/asgi.py\ uses plain \get_asgi_application()\ (not channels):

\\\python
import os
from django.core.asgi import get_asgi_application
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dmoj.settings')
application = get_asgi_application()
\\\

---

## 8. Bytecode Cache Invalidation

When editing Python files under \judge/\, Python's bytecode cache
(\__pycache__/\) may keep stale versions. Always clear and restart:

\\\ash
sudo rm -f judge/__pycache__/event_poster_ws.cpython-312.pyc
sudo supervisorctl restart dmoj-bridge
\\\

---

## 9. Service Summary

| Service | Command | Port |
|---------|---------|------|
| Gunicorn (ASGI) | uvicorn dmoj.asgi:application | 8000 |
| Daphne (ASGI alt) | daphne dmoj.asgi:application | 8081 |
| Bridge | python dmoj_bridge_async.py | 24300 |
| Judge | dmoj ... | 24301 |
| Celery | celery -A dmoj_celery worker | - |
| WebSocket daemon | node daemon.js | 9995/9996/9997 |
| MySQL | mariadb | 3306 |
| Redis | redis-server | 6379 |
| Nginx | nginx | 443/80 |