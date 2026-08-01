import os

# Build paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = 'django-insecure-test-key-for-testing-only'

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = []

# Application definition
INSTALLED_APPS = [
    'django.contrib.contenttypes',
    'django.contrib.auth',
    'formatted_autofield',
    'tests',  # For test models
]

MIDDLEWARE = []

ROOT_URLCONF = ''

TEMPLATES = []

# Database
_database_engine = os.environ.get('DJANGO_TEST_DB_ENGINE')
if _database_engine == 'django.db.backends.postgresql':
    DATABASES = {
        'default': {
            'ENGINE': _database_engine,
            'NAME': os.environ.get('DJANGO_TEST_DB_NAME'),
            'USER': os.environ.get('DJANGO_TEST_DB_USER'),
            'PASSWORD': os.environ.get('DJANGO_TEST_DB_PASSWORD'),
            'HOST': os.environ.get('DJANGO_TEST_DB_HOST'),
            'PORT': os.environ.get('DJANGO_TEST_DB_PORT'),
        }
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': os.path.join(BASE_DIR, 'db.sqlite3'),
        }
    }

# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# For pytest-django
USE_TZ = True
