"""
사주·타로·심리상담 사이트 설정.

내 컴퓨터에서는 아무 설정 없이 SQLite로 실행된다.
운영 서버(Render)에서는 환경변수로 값을 넣는다. 자세한 내용은 DEPLOY.md 참고.

  DJANGO_SECRET_KEY        긴 임의 문자열 (Render가 자동 생성)
  DJANGO_DEBUG=0           운영 모드
  DATABASE_URL             Neon PostgreSQL 연결 주소
  DJANGO_ALLOWED_HOSTS     추가 도메인 (쉼표로 구분, 예: bichwiyeon.kr,www.bichwiyeon.kr)
  R2_*                     사진 저장용 Cloudflare R2 (선택)
"""

import os
from pathlib import Path

import dj_database_url

BASE_DIR = Path(__file__).resolve().parent.parent


def env_list(name: str, default: str = "") -> list[str]:
    return [x.strip() for x in os.environ.get(name, default).split(",") if x.strip()]


SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY",
    "dev-only-insecure-key-change-me-in-production",
)
DEBUG = os.environ.get("DJANGO_DEBUG", "1") == "1"

if not DEBUG and SECRET_KEY.startswith("dev-only"):
    raise RuntimeError("운영 모드에서는 DJANGO_SECRET_KEY 환경변수를 꼭 설정해야 합니다.")

ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1")
# Render가 자동으로 넣어 주는 기본 주소 (예: bichwiyeon.onrender.com)
RENDER_HOST = os.environ.get("RENDER_EXTERNAL_HOSTNAME")
if RENDER_HOST:
    ALLOWED_HOSTS.append(RENDER_HOST)

# ".example.com"처럼 점으로 시작하는 호스트는 하위 도메인 전체를 뜻하므로 "https://*.example.com"으로 바꾼다.
CSRF_TRUSTED_ORIGINS = [
    f"https://*{h}" if h.startswith(".") else f"https://{h}"
    for h in ALLOWED_HOSTS
    if h not in ("localhost", "127.0.0.1")
]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "whitenoise.runserver_nostatic",
    "django.contrib.staticfiles",
    "django.contrib.humanize",
    "django.contrib.sitemaps",
    "core",
    "consulting",
    "academy",
    "contact",
    "manse",
    "fortune",
    "content",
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

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "core.context_processors.site",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# DATABASE_URL이 있으면 PostgreSQL(Neon), 없으면 내 컴퓨터의 SQLite
DATABASES = {
    "default": dj_database_url.config(
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
        conn_max_age=60,
        conn_health_checks=True,
    )
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "ko-kr"
TIME_ZONE = "Asia/Seoul"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

# ---------------------------------------------------------------- 파일 저장소
# 정적 파일(CSS·JS)은 WhiteNoise가 서버에서 바로 내보낸다.
# 업로드 사진은 R2 설정이 있으면 Cloudflare R2에, 없으면 서버 디스크(media/)에 저장한다.
# Render 무료 서버의 디스크는 재시작하면 지워지므로, 운영에서 사진을 올리려면 R2가 필요하다.
R2_ACCOUNT_ID = os.environ.get("R2_ACCOUNT_ID")
R2_BUCKET = os.environ.get("R2_BUCKET")
R2_PUBLIC_DOMAIN = os.environ.get("R2_PUBLIC_DOMAIN")  # 예: pub-xxxx.r2.dev 또는 img.bichwiyeon.kr
USE_R2 = bool(R2_ACCOUNT_ID and R2_BUCKET and os.environ.get("R2_ACCESS_KEY_ID"))

STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"
        if DEBUG
        else "whitenoise.storage.CompressedManifestStaticFilesStorage"
    },
}
if USE_R2:
    STORAGES["default"] = {
        "BACKEND": "storages.backends.s3.S3Storage",
        "OPTIONS": {
            "bucket_name": R2_BUCKET,
            "endpoint_url": f"https://{R2_ACCOUNT_ID}.r2.cloudflarestorage.com",
            "access_key": os.environ["R2_ACCESS_KEY_ID"],
            "secret_key": os.environ.get("R2_SECRET_ACCESS_KEY", ""),
            "region_name": "auto",
            "signature_version": "s3v4",
            "custom_domain": R2_PUBLIC_DOMAIN,
            "querystring_auth": not R2_PUBLIC_DOMAIN,
            "file_overwrite": False,
            "object_parameters": {"CacheControl": "public, max-age=2592000"},
        },
    }

# ---------------------------------------------------------------- 운영 보안
if not DEBUG:
    # Render와 Cloudflare가 HTTPS를 처리하고 X-Forwarded-Proto로 알려 준다.
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = True
    SECURE_REDIRECT_EXEMPT = [r"^healthz$"]
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 60 * 60 * 24 * 30
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": "WARNING"},
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# 문의 내용 보관 기간(일). 개인정보처리방침 페이지에 표시된다.
INQUIRY_RETENTION_DAYS = 365

# 새 문의 이메일 알림 (contact/notify.py 참고). 메일 주소는 공개 저장소에 두지 않고 환경변수로 넣는다.
RESEND_API_KEY = os.environ.get("RESEND_API_KEY", "")
RESEND_FROM = os.environ.get("RESEND_FROM", "비취연 알림 <onboarding@resend.dev>")
INQUIRY_NOTIFY_EMAILS = env_list("INQUIRY_NOTIFY_EMAIL")
INQUIRY_NOTIFY_ASYNC = True
