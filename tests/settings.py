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
_database_name = os.environ.get('DJANGO_TEST_DB_NAME', 'formatted_autofield')
_database_user = os.environ.get('DJANGO_TEST_DB_USER')
_database_password = os.environ.get('DJANGO_TEST_DB_PASSWORD')
_database_host = os.environ.get('DJANGO_TEST_DB_HOST')
_database_port = os.environ.get('DJANGO_TEST_DB_PORT')
_database_routed_name = os.environ.get('DJANGO_TEST_ROUTED_DB_NAME')

if _database_engine == 'django.db.backends.postgresql':
    _routed_db_name = _database_routed_name or f"{_database_name}_routed"
    DATABASES = {
        'default': {
            'ENGINE': _database_engine,
            'NAME': _database_name,
            'USER': _database_user,
            'PASSWORD': _database_password,
            'HOST': _database_host,
            'PORT': _database_port,
        },
        'routed': {
            'ENGINE': _database_engine,
            'NAME': _routed_db_name,
            'USER': _database_user,
            'PASSWORD': _database_password,
            'HOST': _database_host,
            'PORT': _database_port,
        },
    }
else:
    sqlite_name = os.path.join(BASE_DIR, 'db.sqlite3')
    sqlite_routed_name = _database_routed_name or os.path.join(BASE_DIR, 'db_routed.sqlite3')
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': sqlite_name,
        },
        'routed': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': sqlite_routed_name,
        },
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
