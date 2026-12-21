import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DEBUG = os.environ.get('PARACOFFEE_DEBUG', '1') == '1'
SECRET_KEY = 'local-development-only-paracoffee' if DEBUG else os.environ['PARACOFFEE_SECRET_KEY']
ALLOWED_HOSTS = os.environ.get('PARACOFFEE_ALLOWED_HOSTS', '127.0.0.1,localhost,[::1]').split(',')
CSRF_TRUSTED_ORIGINS = [origin for origin in os.environ.get('PARACOFFEE_CSRF_ORIGINS', '').split(',') if origin]
ART_DIR = BASE_DIR / 'lab/static/lab/art'
SHOW_CHARACTER_ART = (os.environ.get('PARACOFFEE_CHARACTER_ART', '1' if DEBUG else '0') == '1'
                      and all((ART_DIR / f'{name}.webp').is_file() for name in ('rick', 'morty')))
INSTALLED_APPS = ['django.contrib.sessions', 'django.contrib.staticfiles', 'lab']
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]
ROOT_URLCONF = 'paracoffee.urls'
WSGI_APPLICATION = 'paracoffee.wsgi.application'
TEMPLATES = [{'BACKEND': 'django.template.backends.django.DjangoTemplates', 'APP_DIRS': True}]
DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3',
                         'NAME': os.environ.get('PARACOFFEE_DB', BASE_DIR / 'db.sqlite3'),
                         'OPTIONS': {'timeout': 10}}}
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_TZ = True
STATIC_URL = 'assets/'
STATIC_ROOT = BASE_DIR / 'collected-assets'
SESSION_COOKIE_AGE = 60 * 60 * 24 * 90
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
SECURE_SSL_REDIRECT = not DEBUG
SECURE_HSTS_SECONDS = 86400 if not DEBUG else 0
# Enable this only when the trusted reverse proxy strips and rewrites this header.
if os.environ.get('PARACOFFEE_TRUST_PROXY') == '1':
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
