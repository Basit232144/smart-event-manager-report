from pathlib import Path
import os

# ----------------------
# BASE DIRECTORY
# ----------------------
BASE_DIR = Path(__file__).resolve().parent.parent

# ----------------------
# SECURITY
# ----------------------
SECRET_KEY = 'django-insecure-a0*@hfa&#p)(a)uq+u(ns8dk$!^ko+iaggjx_b!l^@%n!@ubno'
DEBUG = True
ALLOWED_HOSTS = []

# ----------------------
# INSTALLED APPS
# ----------------------
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Custom Apps
    'myapp',           # Custom User app
    'events',          # Event management app
]

# ----------------------
# CUSTOM USER MODEL
# ----------------------
AUTH_USER_MODEL = 'myapp.User'

# Auth Redirects
LOGIN_URL = '/login/'
LOGIN_REDIRECT_URL = '/dashboard/'
LOGOUT_REDIRECT_URL = '/login/'

# ----------------------
# MIDDLEWARE
# ----------------------
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# ----------------------
# ROOT URL CONFIG
# ----------------------
ROOT_URLCONF = 'myproject.urls'

# ----------------------
# TEMPLATES
# ----------------------
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        # Yahan humne dono raste de diye hain: Main templates aur App templates
        'DIRS': [
            BASE_DIR / 'templates',
            BASE_DIR / 'events' / 'templates', 
        ], 
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# ----------------------
# WSGI & DATABASE
# ----------------------
WSGI_APPLICATION = 'myproject.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# ----------------------
# EMAIL CONFIGURATION (For Rescheduling Notifications)
# ----------------------
# Note: Gmail use karne ke liye 'App Password' lazmi generate karein
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your-email@gmail.com'  # <-- Apna Gmail yahan likhein
EMAIL_HOST_PASSWORD = 'your-app-password' # <-- Gmail ka App Password yahan likhein
DEFAULT_FROM_EMAIL = 'Smart Event Manager <your-email@gmail.com>'

# ----------------------
# PASSWORD VALIDATION
# ----------------------
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# ----------------------
# INTERNATIONALIZATION
# ----------------------
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Asia/Karachi' # Pakistan time set kar diya hai
USE_I18N = True
USE_TZ = True

# ----------------------
# STATIC & MEDIA FILES
# ----------------------
STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / "static"] # Agar root mein static folder hai

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# ----------------------
# DEFAULT AUTO FIELD
# ----------------------
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ----------------------
# PASSWORD RESET CONFIG
# ----------------------
# Password reset link kitni dair tak valid rahega (259200 seconds = 3 days)
PASSWORD_RESET_TIMEOUT = 259200 

# TESTING NOTE: 
# Agar aap Gmail ka 'App Password' set nahi karna chahte aur sirf testing ke liye 
# terminal mein link dekhna chahte hain, toh upar wala SMTP block comment kar dein 
# aur niche wala uncomment kar dein:
# EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'