import os

from dotenv import load_dotenv

load_dotenv()


def _env_bool(name, default):
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in {'1', 'true', 'yes', 'on'}


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', '')
    SITE_URL = os.environ.get('SITE_URL', 'http://127.0.0.1:5000').rstrip('/')
    DATABASE = os.environ.get('DATABASE', '')

    SMTP_HOST = os.environ.get('SMTP_HOST', '')
    SMTP_PORT = int(os.environ.get('SMTP_PORT', '587'))
    SMTP_USERNAME = os.environ.get('SMTP_USERNAME', '')
    SMTP_PASSWORD = os.environ.get('SMTP_PASSWORD', '')
    SMTP_USE_TLS = _env_bool('SMTP_USE_TLS', True)
    SMTP_USE_SSL = _env_bool('SMTP_USE_SSL', False)
    SMTP_TIMEOUT = int(os.environ.get('SMTP_TIMEOUT', '10'))
    LEAD_EMAIL_FROM = os.environ.get('LEAD_EMAIL_FROM', 'no-reply@example.com')
    LEAD_EMAIL_TO = os.environ.get('LEAD_EMAIL_TO', '')

    MAX_CONTENT_LENGTH = 16 * 1024
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    SEND_FILE_MAX_AGE_DEFAULT = 86400
