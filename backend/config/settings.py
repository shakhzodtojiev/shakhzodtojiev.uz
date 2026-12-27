"""Settings come from .env, see .env.example for a sample."""

import os
from datetime import timedelta
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def env_list(name, default=""):
    return [item.strip() for item in os.environ.get(name, default).split(",") if item.strip()]


# The admin panel address. On the server it is a name that can't be guessed, created by ops/server.sh.
ADMIN_PATH = os.environ.get("ADMIN_PATH") or "admin"

# For links from the admin panel to the site. Left empty on the server, where both share one address.
SITE_URL = os.environ.get("SITE_URL", "")

DEBUG = os.environ.get("DJANGO_DEBUG", "0") == "1"
SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]

# "django" is the name inside compose, the site calls the API by it.
ALLOWED_HOSTS = ["django", "localhost", "127.0.0.1", *env_list("DJANGO_ALLOWED_HOSTS")]
CSRF_TRUSTED_ORIGINS = env_list("DJANGO_CSRF_TRUSTED_ORIGINS")

INSTALLED_APPS = [
    "accounts",  # overrides admin templates, so it comes before "admin"
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.postgres",
    "rest_framework",
    "portfolio",
    "comments",
    "quizzes",
    "courses",
    "opensource",
    "contribute",
    "labs",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "HOST": os.environ.get("POSTGRES_HOST", "db"),
        "PORT": os.environ.get("POSTGRES_PORT", "5432"),
        "NAME": os.environ.get("POSTGRES_DB", "shakhzodtojiev"),
        "USER": os.environ.get("POSTGRES_USER", "shakhzodtojiev"),
        "PASSWORD": os.environ.get("POSTGRES_PASSWORD", ""),
        "CONN_MAX_AGE": 60,
    }
}

# Rate limits are counted in this cache. A file cache is shared by all gunicorn workers.
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.filebased.FileBasedCache",
        "LOCATION": "/tmp/django-cache",
        # So that requests from many addresses don't push older counters out.
        "OPTIONS": {"MAX_ENTRIES": 20000},
    }
}

AUTHENTICATION_BACKENDS = ["accounts.backends.LoginOrEmailBackend"]

# A device not seen on the site for this long has to sign in again.
SITE_SESSION_AGE = timedelta(days=60)
# A password reset link works for one hour.
PASSWORD_RESET_TIMEOUT = 3600

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": f"django.contrib.auth.password_validation.{name}"}
    for name in (
        "UserAttributeSimilarityValidator",
        "MinimumLengthValidator",
        "CommonPasswordValidator",
        "NumericPasswordValidator",
    )
]

LANGUAGE_CODE = "uz"
TIME_ZONE = "Asia/Tashkent"
USE_I18N = True
# Django's own Uzbek translation is incomplete, the rest is in this folder.
LOCALE_PATHS = [BASE_DIR / "locale"]
USE_TZ = True

STATIC_URL = "/django-static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_ROOT = BASE_DIR / "media"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"
        if DEBUG
        else "whitenoise.storage.CompressedManifestStaticFilesStorage"
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

REST_FRAMEWORK = {
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_PARSER_CLASSES": ["rest_framework.parsers.JSONParser"],
    "DEFAULT_AUTHENTICATION_CLASSES": [],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.AllowAny"],
    "DEFAULT_THROTTLE_RATES": {
        "messages": "5/hour",
        "signup": "20/hour",
        "login": "20/min",
        "login_name": "15/hour",
        "login_everywhere": "200/hour",
        "forgot": "10/hour",
        "forgot_name": "5/hour",
        "code": "20/hour",
        "confirm": "30/hour",
        "mail_address": "5/hour",
        "mail_daily": "40/day",
        "mail_all": "400/day",
        "provider": "60/hour",
        "reset": "20/hour",
        "guarded": "20/hour",
        "avatar": "30/hour",
        "comments": "30/hour",
        "quiz": "120/hour",
    },
    # Requests come only from the Next.js server, which passes the sender's address as a single value.
    "NUM_PROXIES": 1,
}

# Sign-in providers: (client id, client secret). An empty one isn't shown on the site.
LOGIN_PROVIDERS = {
    name: (os.environ.get(f"{name.upper()}_CLIENT_ID", ""), os.environ.get(f"{name.upper()}_CLIENT_SECRET", ""))
    for name in ("google", "telegram", "github")
}

# Sign-in code and password reset letters. With an empty EMAIL_HOST none are sent, and the site says so.
EMAIL_HOST = os.environ.get("EMAIL_HOST", "")
EMAIL_PORT = int(os.environ.get("EMAIL_PORT") or 587)
EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_SSL = EMAIL_PORT == 465
EMAIL_USE_TLS = EMAIL_PORT == 587
EMAIL_TIMEOUT = 15
DEFAULT_FROM_EMAIL = os.environ.get("EMAIL_FROM") or EMAIL_HOST_USER or "sayt@localhost"

# The full address used for links in letters.
PUBLIC_URL = SITE_URL or "https://shakhzodtojiev.uz"

# HTTPS ends at nginx on the server, which reports it in X-Forwarded-Proto.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = os.environ.get("DJANGO_SECURE_COOKIES", "1") == "1"
