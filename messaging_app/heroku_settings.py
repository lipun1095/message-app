"""
Heroku-specific settings for production deployment.
"""
import os
import dj_database_url
from .settings import *

# Security settings for production
DEBUG = os.getenv('DEBUG', 'False') == 'True'

# Allow all hosts in production (restrict to your domain in real production)
ALLOWED_HOSTS = ['*']

# Database configuration for Heroku PostgreSQL
if 'DATABASE_URL' in os.environ:
    DATABASES = {
        'default': dj_database_url.parse(os.environ['DATABASE_URL'])
    }

# Redis configuration for Heroku Redis
if 'REDIS_URL' in os.environ:
    CHANNEL_LAYERS = {
        'default': {
            'BACKEND': 'channels_redis.core.RedisChannelLayer',
            'CONFIG': {
                'hosts': [os.environ['REDIS_URL']],
            },
        },
    }

# CORS settings for production
CORS_ALLOWED_ORIGINS = [
    "https://your-frontend-domain.herokuapp.com",
    "http://localhost:3000",  # For local development
]

# Security settings
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'

# Static files configuration for production
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
STATIC_URL = '/static/'

# Media files configuration for production
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')
MEDIA_URL = '/media/'

# Email configuration (optional)
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# Logging configuration for production
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'INFO',
    },
}
