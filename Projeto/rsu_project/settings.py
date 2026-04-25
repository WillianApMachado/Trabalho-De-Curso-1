from pathlib import Path
import os
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / '.env')

# ─────────────────────────────────────────
#  SEGURANÇA
# ─────────────────────────────────────────
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "django-insecure-fallback-only-for-dev")

# Em produção: DEBUG=False no .env
DEBUG = os.environ.get("DEBUG", "True") == "True"

# Em produção: ALLOWED_HOSTS=seudominio.com no .env
ALLOWED_HOSTS = os.environ.get("ALLOWED_HOSTS", "127.0.0.1,localhost").split(",")

# ─────────────────────────────────────────
#  APPS
# ─────────────────────────────────────────
INSTALLED_APPS = [
    'core',
    'corsheaders',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'rsu_project.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'rsu_project.wsgi.application'

# ─────────────────────────────────────────
#  BANCO DE DADOS (PostgreSQL)
# ─────────────────────────────────────────
DATABASES = {
    'default': {
        'ENGINE':   'django.db.backends.postgresql',
        'NAME':     os.environ.get("PG_NAME", "fiscalizacao_rsu"),
        'USER':     os.environ.get("PG_USER", "postgres"),
        'PASSWORD': os.environ.get("PG_PASSWORD", ""),
        'HOST':     os.environ.get("PG_HOST", "localhost"),
        'PORT':     os.environ.get("PG_PORT", "5432"),
    }
}

# ─────────────────────────────────────────
#  AUTENTICAÇÃO
# ─────────────────────────────────────────
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# ─────────────────────────────────────────
#  INTERNACIONALIZAÇÃO
# ─────────────────────────────────────────
LANGUAGE_CODE = 'pt-br'
TIME_ZONE     = 'America/Sao_Paulo'
USE_I18N      = True
USE_TZ        = True

# ─────────────────────────────────────────
#  ARQUIVOS ESTÁTICOS
# ─────────────────────────────────────────
STATIC_URL = 'static/'
STATICFILES_DIRS = [
    os.path.join(BASE_DIR, 'core/static'),
]

# ─────────────────────────────────────────
#  CORS E CSRF
# ─────────────────────────────────────────
# Em produção: trocar por domínios específicos
CORS_ALLOW_ALL_ORIGINS   = DEBUG  # True apenas em desenvolvimento
CORS_ALLOWED_ORIGINS     = os.environ.get("CORS_ORIGINS", "http://localhost:8000,http://127.0.0.1:8000").split(",")
CSRF_TRUSTED_ORIGINS     = os.environ.get("CSRF_ORIGINS", "http://localhost:8000,http://127.0.0.1:8000").split(",")

# ─────────────────────────────────────────
#  INFLUXDB
# ─────────────────────────────────────────
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


ORS_KEY = os.getenv('ORS_KEY')


INFLUX_TOKEN  = os.getenv('INFLUX_TOKEN')
INFLUX_URL    = os.getenv('INFLUX_URL', 'https://us-east-1-1.aws.cloud2.influxdata.com')
INFLUX_ORG    = os.getenv('INFLUX_ORG', 'Projeto TCC')
INFLUX_BUCKET = os.getenv('INFLUX_BUCKET', 'rsu_telemetry')