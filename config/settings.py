from pathlib import Path
import os
from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')
def flag(name, default='0'):
    return os.getenv(name, default).lower() in ('1','true','yes')
def csv(name, default=''):
    return [x.strip() for x in os.getenv(name, default).split(',') if x.strip()]
DEBUG = flag('DJANGO_DEBUG','1')
SECRET_KEY = os.getenv('DJANGO_SECRET_KEY','dev-only-change-before-production')
if not DEBUG and (SECRET_KEY == 'dev-only-change-before-production' or len(SECRET_KEY) < 40):
    raise ImproperlyConfigured('Set a strong DJANGO_SECRET_KEY in production.')
ALLOWED_HOSTS = csv('DJANGO_ALLOWED_HOSTS','localhost,127.0.0.1,[::1]')
CSRF_TRUSTED_ORIGINS = csv('DJANGO_CSRF_TRUSTED_ORIGINS')
INSTALLED_APPS = ['django.contrib.admin','django.contrib.auth','django.contrib.contenttypes','django.contrib.sessions','django.contrib.messages','django.contrib.staticfiles','django.contrib.sitemaps','website']
MIDDLEWARE = ['django.middleware.security.SecurityMiddleware','django.contrib.sessions.middleware.SessionMiddleware','django.middleware.common.CommonMiddleware','django.middleware.csrf.CsrfViewMiddleware','django.contrib.auth.middleware.AuthenticationMiddleware','django.contrib.messages.middleware.MessageMiddleware','django.middleware.clickjacking.XFrameOptionsMiddleware']
ROOT_URLCONF = 'config.urls'
TEMPLATES = [{'BACKEND':'django.template.backends.django.DjangoTemplates','DIRS':[BASE_DIR/'templates'],'APP_DIRS':True,'OPTIONS':{'context_processors':['django.template.context_processors.request','django.contrib.auth.context_processors.auth','django.contrib.messages.context_processors.messages','website.context.site_context']}}]
WSGI_APPLICATION = 'config.wsgi.application'
ASGI_APPLICATION = 'config.asgi.application'
DATABASES = {'default': {'ENGINE':'django.db.backends.sqlite3','NAME': BASE_DIR/'db.sqlite3'}}
if os.getenv('POSTGRES_DB'):
    DATABASES['default'] = {'ENGINE':'django.db.backends.postgresql','NAME':os.environ['POSTGRES_DB'],'USER':os.getenv('POSTGRES_USER',''),'PASSWORD':os.getenv('POSTGRES_PASSWORD',''),'HOST':os.getenv('POSTGRES_HOST','127.0.0.1'),'PORT':os.getenv('POSTGRES_PORT','5432'),'CONN_MAX_AGE':60}
AUTH_PASSWORD_VALIDATORS = [{'NAME':f'django.contrib.auth.password_validation.{n}'} for n in ('UserAttributeSimilarityValidator','MinimumLengthValidator','CommonPasswordValidator','NumericPasswordValidator')]
LANGUAGE_CODE='en'
TIME_ZONE='Africa/Dar_es_Salaam'
USE_I18N=True
USE_TZ=True
STATIC_URL='/static/'
STATICFILES_DIRS=[BASE_DIR/'static']
STATIC_ROOT=BASE_DIR/'staticfiles'
DEFAULT_AUTO_FIELD='django.db.models.BigAutoField'
SITE_URL=os.getenv('SITE_URL','').rstrip('/')
HOTSPOT_PORTAL_URL=os.getenv('HOTSPOT_PORTAL_URL','https://wifi.worldlinksecurity.co.tz/')
HOTSPOT_REGISTER_URL=os.getenv('HOTSPOT_REGISTER_URL') or HOTSPOT_PORTAL_URL
HOTSPOT_LOGIN_URL=os.getenv('HOTSPOT_LOGIN_URL') or HOTSPOT_PORTAL_URL
CONTACT_EMAIL=os.getenv('CONTACT_EMAIL','')
CONTACT_WHATSAPP=os.getenv('CONTACT_WHATSAPP','')
SECURE_CONTENT_TYPE_NOSNIFF=True
X_FRAME_OPTIONS='DENY'
SECURE_REFERRER_POLICY='strict-origin-when-cross-origin'
if not DEBUG:
    SESSION_COOKIE_SECURE=True
    CSRF_COOKIE_SECURE=True
    SECURE_SSL_REDIRECT=True
    SECURE_HSTS_SECONDS=3600
    if flag('DJANGO_BEHIND_HTTPS_PROXY'):
        SECURE_PROXY_SSL_HEADER=('HTTP_X_FORWARDED_PROTO','https')

# Website CMS banner uploads (not the operational hotspot database).
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# Optional inquiry email queue. No live mail is sent until explicitly configured.
INQUIRY_EMAIL_ENABLED=flag('INQUIRY_EMAIL_ENABLED')
INQUIRY_NOTIFY_EMAIL=os.getenv('INQUIRY_NOTIFY_EMAIL','')
EMAIL_BACKEND=os.getenv('EMAIL_BACKEND','django.core.mail.backends.console.EmailBackend' if DEBUG else 'django.core.mail.backends.smtp.EmailBackend')
EMAIL_HOST=os.getenv('EMAIL_HOST') or 'smtp.zoho.com'
EMAIL_PORT=int(os.getenv('EMAIL_PORT','465'))
EMAIL_HOST_USER=os.getenv('EMAIL_HOST_USER','')
EMAIL_HOST_PASSWORD=os.getenv('EMAIL_HOST_PASSWORD','')
EMAIL_USE_TLS=flag('EMAIL_USE_TLS','0')
EMAIL_USE_SSL=flag('EMAIL_USE_SSL','0' if EMAIL_USE_TLS else '1')
EMAIL_TIMEOUT=int(os.getenv('EMAIL_TIMEOUT','15'))
DEFAULT_FROM_EMAIL=os.getenv('DEFAULT_FROM_EMAIL','info@worldlinksecurity.co.tz')
if EMAIL_USE_TLS and EMAIL_USE_SSL:
    raise ImproperlyConfigured('Choose TLS or SSL for email, not both.')
if INQUIRY_EMAIL_ENABLED and not DEBUG and (EMAIL_BACKEND != 'django.core.mail.backends.smtp.EmailBackend' or not (INQUIRY_NOTIFY_EMAIL or os.getenv('WORLDLINK_INQUIRY_EMAILS')) or not EMAIL_HOST_USER or not EMAIL_HOST_PASSWORD):
    raise ImproperlyConfigured('Configure inquiry recipient and SMTP credentials before enabling email in production.')
DATA_UPLOAD_MAX_MEMORY_SIZE=2*1024*1024
FILE_UPLOAD_MAX_MEMORY_SIZE=2*1024*1024
MIDDLEWARE.append('website.metrics.MetricsMiddleware')

# Phase 13: same provider settings as WorldLink Security Systems.
WORLDLINK_PUBLIC_EMAIL=os.getenv('WORLDLINK_PUBLIC_EMAIL') or CONTACT_EMAIL or EMAIL_HOST_USER
WORLDLINK_INQUIRY_EMAILS=csv('WORLDLINK_INQUIRY_EMAILS')
WORLDLINK_ALERT_PHONES=csv('WORLDLINK_ALERT_PHONES')
WORLDLINK_SEND_CUSTOMER_SMS=flag('WORLDLINK_SEND_CUSTOMER_SMS','1')
INQUIRY_SMS_ENABLED=flag('INQUIRY_SMS_ENABLED')
NEWSLETTER_EMAIL_ENABLED=flag('NEWSLETTER_EMAIL_ENABLED')
BEEM_API_KEY=os.getenv('BEEM_API_KEY','')
BEEM_SECRET_KEY=os.getenv('BEEM_SECRET_KEY','')
BEEM_SENDER_ID=os.getenv('BEEM_SENDER_ID','WORLDLINK')
BEEM_API_URL_SEND=os.getenv('BEEM_API_URL_SEND','https://apisms.beem.africa/v1/send')
BEEM_REQUEST_TIMEOUT=max(3,min(30,int(os.getenv('BEEM_REQUEST_TIMEOUT','15'))))
WEBSITE_SMS_DAILY_LIMIT=max(0,min(10000,int(os.getenv('WEBSITE_SMS_DAILY_LIMIT','50'))))


# ==================================================
# FINAL PRODUCTION CONFIGURATION
# ==================================================

SERVER_EMAIL = os.getenv(
    'SERVER_EMAIL',
    EMAIL_HOST_USER
)

BEEM_BALANCE_URL = os.getenv(
    'BEEM_BALANCE_URL',
    'https://apisms.beem.africa/public/v1/vendors/balance'
)

BEEM_DLR_URL = os.getenv(
    'BEEM_DLR_URL',
    'https://dlrapi.beem.africa/public/v1/delivery-reports'
)

SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Lax'
CSRF_COOKIE_SAMESITE = 'Lax'

if not DEBUG:

    if not SITE_URL.startswith('https://'):
        raise ImproperlyConfigured(
            'SITE_URL must use HTTPS in production.'
        )

    if not ALLOWED_HOSTS or '*' in ALLOWED_HOSTS:
        raise ImproperlyConfigured(
            'Configure explicit production allowed hosts.'
        )

    if INQUIRY_EMAIL_ENABLED or NEWSLETTER_EMAIL_ENABLED:

        if (
            EMAIL_BACKEND !=
            'django.core.mail.backends.smtp.EmailBackend'
            or not EMAIL_HOST_USER
            or not EMAIL_HOST_PASSWORD
        ):
            raise ImproperlyConfigured(
                'Configure SMTP credentials before enabling email.'
            )

    if INQUIRY_SMS_ENABLED:

        if not BEEM_API_KEY or not BEEM_SECRET_KEY:
            raise ImproperlyConfigured(
                'Configure Beem credentials before enabling SMS.'
            )

        if not BEEM_SENDER_ID.strip():
            raise ImproperlyConfigured(
                'Configure an approved Beem sender ID.'
            )