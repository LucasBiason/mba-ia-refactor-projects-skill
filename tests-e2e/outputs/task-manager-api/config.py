"""Configuracao da aplicacao carregada de variaveis de ambiente.

Nenhum segredo fica hardcoded: `python-dotenv` carrega o `.env` (git-ignored)
e os valores sao lidos de `os.environ`, com defaults seguros apenas para
desenvolvimento local.
"""

import os

from dotenv import load_dotenv

load_dotenv()


def _get_bool(name, default=False):
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in ("1", "true", "yes", "on")


class Config:
    """Configuracao base da aplicacao Flask."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me")

    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///tasks.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", SECRET_KEY)

    SMTP_HOST = os.environ.get("SMTP_HOST", "smtp.gmail.com")
    SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
    SMTP_USER = os.environ.get("SMTP_USER", "")
    SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD", "")
    SMTP_ENABLED = _get_bool("SMTP_ENABLED", default=False)

    DEBUG = _get_bool("FLASK_DEBUG", default=True)
