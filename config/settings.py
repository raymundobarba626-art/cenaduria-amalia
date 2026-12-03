import os
from pathlib import Path


# ==========================================
# DIRECTORIO PRINCIPAL
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent


# ==========================================
# VARIABLES DE ENTORNO
# ==========================================

archivo_env = BASE_DIR / ".env"

if archivo_env.exists():

    for linea in archivo_env.read_text(
        encoding="utf-8"
    ).splitlines():

        if (
            linea.strip()
            and not linea.strip().startswith("#")
            and "=" in linea
        ):

            clave, valor = linea.split("=", 1)

            os.environ.setdefault(
                clave.strip(),
                valor.strip()
            )


# ==========================================
# RENDER Y CLOUDINARY
# ==========================================

EN_RENDER = os.environ.get("RENDER") == "true"

RENDER_HOSTNAME = os.environ.get(
    "RENDER_EXTERNAL_HOSTNAME"
)

CLOUDINARY_URL = os.environ.get(
    "CLOUDINARY_URL"
)


# ==========================================
# SEGURIDAD
# ==========================================

SECRET_KEY = os.environ.get("SECRET_KEY")

if not SECRET_KEY:

    raise ValueError(
        "No se encontró la variable SECRET_KEY."
    )


DEBUG = not EN_RENDER


ALLOWED_HOSTS = [

    "127.0.0.1",

    "localhost",

]


if RENDER_HOSTNAME:

    ALLOWED_HOSTS.append(RENDER_HOSTNAME)


CSRF_TRUSTED_ORIGINS = []


if RENDER_HOSTNAME:

    CSRF_TRUSTED_ORIGINS.append(
        f"https://{RENDER_HOSTNAME}"
    )


if EN_RENDER:

    SECURE_PROXY_SSL_HEADER = (
        "HTTP_X_FORWARDED_PROTO",
        "https"
    )

    SECURE_SSL_REDIRECT = True

    SESSION_COOKIE_SECURE = True

    CSRF_COOKIE_SECURE = True

    SECURE_CONTENT_TYPE_NOSNIFF = True


# ==========================================
# APLICACIONES INSTALADAS
# ==========================================

INSTALLED_APPS = [

    "django.contrib.admin",

    "django.contrib.auth",

    "django.contrib.contenttypes",

    "django.contrib.sessions",

    "django.contrib.messages",

    "django.contrib.staticfiles",

    "restaurante",

]


# Cloudinary se agrega después de staticfiles
# para conservar el collectstatic de Django.

if CLOUDINARY_URL:

    INSTALLED_APPS += [

        "cloudinary",

        "cloudinary_storage",

    ]


# ==========================================
# MIDDLEWARE
# ==========================================

MIDDLEWARE = [

    "django.middleware.security.SecurityMiddleware",

    "django.contrib.sessions.middleware.SessionMiddleware",

    "django.middleware.common.CommonMiddleware",

    "django.middleware.csrf.CsrfViewMiddleware",

    "django.contrib.auth.middleware.AuthenticationMiddleware",

    "django.contrib.messages.middleware.MessageMiddleware",

    "django.middleware.clickjacking.XFrameOptionsMiddleware",

]


if EN_RENDER:

    MIDDLEWARE.insert(

        1,

        "whitenoise.middleware.WhiteNoiseMiddleware"

    )


# ==========================================
# CONFIGURACIÓN DE RUTAS
# ==========================================

ROOT_URLCONF = "config.urls"


# ==========================================
# PLANTILLAS HTML
# ==========================================

TEMPLATES = [

    {

        "BACKEND":
            "django.template.backends.django.DjangoTemplates",

        "DIRS": [

            BASE_DIR / "restaurante" / "templates",

        ],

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


# ==========================================
# SERVIDORES DJANGO
# ==========================================

WSGI_APPLICATION = "config.wsgi.application"

ASGI_APPLICATION = "config.asgi.application"


# ==========================================
# BASE DE DATOS SQLITE
# ==========================================

DATABASES = {

    "default": {

        "ENGINE": "django.db.backends.sqlite3",

        "NAME": BASE_DIR / "db.sqlite3",

        "OPTIONS": {

            "timeout": 20,

        },

    }

}


# ==========================================
# VALIDACIÓN DE CONTRASEÑAS
# ==========================================

AUTH_PASSWORD_VALIDATORS = [

    {

        "NAME":
            "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",

    },

    {

        "NAME":
            "django.contrib.auth.password_validation.MinimumLengthValidator",

    },

    {

        "NAME":
            "django.contrib.auth.password_validation.CommonPasswordValidator",

    },

    {

        "NAME":
            "django.contrib.auth.password_validation.NumericPasswordValidator",

    },

]


# ==========================================
# IDIOMA Y ZONA HORARIA
# ==========================================

LANGUAGE_CODE = "es-mx"

TIME_ZONE = "America/Mexico_City"

USE_I18N = True

USE_TZ = True


# ==========================================
# ARCHIVOS ESTÁTICOS
# ==========================================

STATIC_URL = "/static/"

STATIC_ROOT = BASE_DIR / "staticfiles"

STATICFILES_DIRS = [

    BASE_DIR / "static",

]

STATICFILES_FINDERS = [

    "django.contrib.staticfiles.finders.FileSystemFinder",

    "django.contrib.staticfiles.finders.AppDirectoriesFinder",

]


# ==========================================
# ARCHIVOS MULTIMEDIA
# ==========================================

MEDIA_URL = "/media/"

MEDIA_ROOT = BASE_DIR / "media"


# ==========================================
# ALMACENAMIENTO DE ARCHIVOS
# ==========================================

STORAGES = {

    "default": {

        "BACKEND":
            "django.core.files.storage.FileSystemStorage",

    },

    "staticfiles": {

        "BACKEND":
            "django.contrib.staticfiles.storage.StaticFilesStorage",

    },

}


# ==========================================
# WHITENOISE EN RENDER
# ==========================================

if EN_RENDER:

    STORAGES["staticfiles"] = {

        "BACKEND":
            "whitenoise.storage.CompressedStaticFilesStorage",

    }


# ==========================================
# CLOUDINARY
# ==========================================

if CLOUDINARY_URL:

    import cloudinary

    cloudinary.config(
        secure=True
    )

    CLOUDINARY_STORAGE = {

        "PREFIX": "cenaduria_amalia/",

        "SECURE": True,

    }

    STORAGES["default"] = {

        "BACKEND":
            "cloudinary_storage.storage.MediaCloudinaryStorage",

    }


# ==========================================
# CONFIGURACIÓN DE AUTENTICACIÓN
# ==========================================

LOGIN_URL = "login"

LOGIN_REDIRECT_URL = "inicio"

LOGOUT_REDIRECT_URL = "inicio"


# ==========================================
# CORREO ELECTRÓNICO
# ==========================================

MAILERS = {

    "default": {

        "BACKEND":
            "django.core.mail.backends.console.EmailBackend",

    },

}


# ==========================================
# CLAVES PRIMARIAS
# ==========================================

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
