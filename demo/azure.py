"""Azure deployment settings.

Use with: DJANGO_SETTINGS_MODULE=demo.azure
Required environment variables are documented in .env.example.
"""
import os
from django.core.exceptions import ImproperlyConfigured
from .settings import *  # noqa: F403

DEBUG = False
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY")
if not SECRET_KEY:
    raise ImproperlyConfigured("DJANGO_SECRET_KEY must be set for Azure deployment.")

ALLOWED_HOSTS = [
    host.strip()
    for host in os.getenv("DJANGO_ALLOWED_HOSTS", "").split(",")
    if host.strip()
]
if not ALLOWED_HOSTS:
    raise ImproperlyConfigured("Set DJANGO_ALLOWED_HOSTS for Azure deployment.")

required_db_settings = ["APP_DB_NAME", "POSTGRES_ADMIN_USER", "POSTGRES_ADMIN_PASSWORD", "POSTGRES_HOST", "POSTGRES_SERVER_NAME"]
missing_db_settings = [name for name in required_db_settings if not os.getenv(name)]
if missing_db_settings:
    raise ImproperlyConfigured("Missing PostgreSQL settings: " + ", ".join(missing_db_settings))

INSTALLED_APPS = [*INSTALLED_APPS, "storages"]  # noqa: F405
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ["APP_DB_NAME"],
        "USER": f"{os.environ['POSTGRES_ADMIN_USER']}@{os.environ['POSTGRES_SERVER_NAME']}",
        "PASSWORD": os.environ["POSTGRES_ADMIN_PASSWORD"],
        "HOST": os.environ["POSTGRES_HOST"],
        "PORT": os.getenv("POSTGRES_PORT", "5432"),
        "OPTIONS": {"sslmode": "require"},
    }
}

storage_required = ["AZ_STORAGE_ACCOUNT_NAME", "AZ_STORAGE_CONTAINER", "AZ_STORAGE_KEY"]
missing_storage = [name for name in storage_required if not os.getenv(name)]
if missing_storage:
    raise ImproperlyConfigured("Missing Azure storage settings: " + ", ".join(missing_storage))

azure_storage_options = {
    "account_name": os.environ["AZ_STORAGE_ACCOUNT_NAME"],
    "azure_container": os.environ["AZ_STORAGE_CONTAINER"],
    "account_key": os.environ["AZ_STORAGE_KEY"],
}
STORAGES = {
    "default": {
        "BACKEND": "storages.backends.azure_storage.AzureStorage",
        "OPTIONS": azure_storage_options,
    },
    "staticfiles": {
        "BACKEND": "storages.backends.azure_storage.AzureStorage",
        "OPTIONS": azure_storage_options,
    },
}
