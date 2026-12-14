
from pathlib import Path
from decouple import config
import os
import dj_database_url

# ========================================================
# PATH CONFIGURATION
# ========================================================

BASE_DIR = Path(__file__).resolve().parent.parent


# ========================================================
# SECURITY AND ENVIRONMENT CONFIGURATION
# ========================================================

SECRET_KEY = config('SECRET_KEY')
DEBUG = config('DEBUG', default=False, cast=bool)

ALLOWED_HOSTS = [
    host.strip()
    for host in config(
        'ALLOWED_HOSTS',
        default='localhost,127.0.0.1,buycars-africa.onrender.com',
    ).split(',')
    if host.strip()
]

CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in config(
        'CSRF_TRUSTED_ORIGINS',
        default='https://buycars-africa.onrender.com',
    ).split(',')
    if origin.strip()
]

# Render HTTPS proxy configuration
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

SECURE_SSL_REDIRECT = config(
    'SECURE_SSL_REDIRECT',
    default=not DEBUG,
    cast=bool
)

SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG

SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = 'same-origin'
X_FRAME_OPTIONS = 'DENY'

SECURE_HSTS_SECONDS = config(
    'SECURE_HSTS_SECONDS',
    default=0,
    cast=int
)

SECURE_HSTS_INCLUDE_SUBDOMAINS = config(
    'SECURE_HSTS_INCLUDE_SUBDOMAINS',
    default=False,
    cast=bool
)

SECURE_HSTS_PRELOAD = False


# ========================================================
# APPLICATION DEFINITION
# ========================================================

INSTALLED_APPS = [
    # Cloudinary
    'cloudinary_storage',
    'cloudinary',

    # Django core
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Django utilities
    'django.contrib.humanize',
    'django.contrib.sites',
    'django.contrib.sitemaps',

    # Third-party applications
    'rest_framework',
    'crispy_forms',
    'crispy_bootstrap5',

    # Local applications
    'users.apps.UsersConfig',
    'cars.apps.CarsConfig',
    'saas.apps.SaasConfig',
    'payments',
    'wallet',
]


# ========================================================
# MIDDLEWARE
# ========================================================

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]


# ========================================================
# URL AND TEMPLATE CONFIGURATION
# ========================================================

ROOT_URLCONF = 'buycars_project.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',

                # Custom context processors
                'cars.context_processors.unread_messages_count',
            ],
        },
    },
]

WSGI_APPLICATION = 'buycars_project.wsgi.application'


# ========================================================
# DATABASE CONFIGURATION
# ========================================================

DATABASES = {
    'default': dj_database_url.config(
        default=config(
            'DATABASE_URL',
            default='sqlite:///' + str(BASE_DIR / 'db.sqlite3')
        ),
        conn_max_age=600
    )
}


# ========================================================
# PASSWORD VALIDATION
# ========================================================

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME':
        'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME':
        'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME':
        'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME':
        'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# ========================================================
# INTERNATIONALIZATION
# ========================================================

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Africa/Nairobi'

USE_I18N = True
USE_TZ = True


# ========================================================
# STATIC FILES CONFIGURATION
# ========================================================

STATIC_URL = '/static/'

STATIC_ROOT = BASE_DIR / 'staticfiles'

STATICFILES_DIRS = [
    BASE_DIR / 'static',
]


# ========================================================
# MEDIA FILES CONFIGURATION
# ========================================================

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'


# ========================================================
# CLOUDINARY CONFIGURATION
# ========================================================

CLOUDINARY_STORAGE = {
    'CLOUD_NAME': config('CLOUDINARY_CLOUD_NAME', default=''),
    'API_KEY': config('CLOUDINARY_API_KEY', default=''),
    'API_SECRET': config('CLOUDINARY_API_SECRET', default=''),
}


# ========================================================
# STORAGE CONFIGURATION
# ========================================================

if DEBUG:

    # Local development storage
    STORAGES = {
        "default": {
            "BACKEND": "django.core.files.storage.FileSystemStorage",
        },
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
        },
    }

    STATICFILES_STORAGE = (
        "django.contrib.staticfiles.storage.StaticFilesStorage"
    )

else:

    # Production storage:
    # Uploaded media -> Cloudinary
    # Static assets -> WhiteNoise

    STORAGES = {
        "default": {
            "BACKEND": "cloudinary_storage.storage.MediaCloudinaryStorage",
        },
        "staticfiles": {
            "BACKEND": "whitenoise.storage.CompressedStaticFilesStorage",
        },
    }

    # Legacy compatibility for django-cloudinary-storage
    STATICFILES_STORAGE = (
        "whitenoise.storage.CompressedStaticFilesStorage"
    )


# ========================================================
# AUTHENTICATION CONFIGURATION
# ========================================================

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

AUTH_USER_MODEL = 'users.User'

LOGIN_REDIRECT_URL = 'dealer_dashboard'
LOGOUT_REDIRECT_URL = 'home'
LOGIN_URL = 'login'


# ========================================================
# EMAIL CONFIGURATION
# ========================================================

EMAIL_BACKEND = (
    'django.core.mail.backends.console.EmailBackend'
)

DEFAULT_FROM_EMAIL = 'BuyCars Africa <noreply@buycars.africa>'

SERVER_EMAIL = 'admin@buycars.africa'


# ========================================================
# M-PESA DARAJA API CONFIGURATION
# ========================================================

MPESA_ENVIRONMENT = config(
    'MPESA_ENVIRONMENT',
    default='sandbox'
)

MPESA_CONSUMER_KEY = config(
    'MPESA_CONSUMER_KEY',
    default='YOUR_SANDBOX_KEY'
)

MPESA_CONSUMER_SECRET = config(
    'MPESA_CONSUMER_SECRET',
    default='YOUR_SANDBOX_SECRET'
)

MPESA_SHORTCODE = config(
    'MPESA_SHORTCODE',
    default='174379'
)

MPESA_TILL_NUMBER = config(
    'MPESA_TILL_NUMBER',
    default='174379'
)

MPESA_PASSKEY = config(
    'MPESA_PASSKEY',
    default='bfb279f9aa9bdbcf158e97dd71a467cd2e0c893059b10f78e6b72ada1ed2c919'
)

MPESA_TRANSACTION_TYPE = config(
    'MPESA_TRANSACTION_TYPE',
    default='CustomerPayBillOnline'
)

if MPESA_ENVIRONMENT == 'production':

    MPESA_ACCESS_TOKEN_URL = (
        'https://api.safaricom.co.ke/oauth/v1/generate'
        '?grant_type=client_credentials'
    )

    MPESA_EXPRESS_URL = (
        'https://api.safaricom.co.ke/mpesa/stkpush/v1/processrequest'
    )

else:

    MPESA_ACCESS_TOKEN_URL = (
        'https://sandbox.safaricom.co.ke/oauth/v1/generate'
        '?grant_type=client_credentials'
    )

    MPESA_EXPRESS_URL = (
        'https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest'
    )

MPESA_CALLBACK_URL = config(
    'MPESA_CALLBACK_URL',
    default='https://buycars-africa.onrender.com/payments/callback/'
)


# ========================================================
# AFRICA'S TALKING SMS CONFIGURATION
# ========================================================

AFRICASTALKING_USERNAME = config(
    'AFRICASTALKING_USERNAME',
    default='sandbox'
)

AFRICASTALKING_API_KEY = config(
    'AFRICASTALKING_API_KEY',
    default=''
)


# ========================================================
# CRISPY FORMS CONFIGURATION
# ========================================================

CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"

CRISPY_TEMPLATE_PACK = "bootstrap5"


# ========================================================
# SEO AND DJANGO SITES CONFIGURATION
# ========================================================

SITE_ID = 1
