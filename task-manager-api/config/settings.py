"""Configuração via ambiente (.env opcional, carregado com python-dotenv)."""
import logging
import os
import secrets

from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)


def _bool(name, default="0"):
    return os.environ.get(name, default).strip().lower() in ("1", "true", "yes", "on")


class Settings:
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///tasks.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = os.environ.get("SECRET_KEY", "")
    TOKEN_MAX_AGE_SECONDS = int(os.environ.get("TOKEN_MAX_AGE_SECONDS", "86400"))
    HOST = os.environ.get("HOST", "127.0.0.1")
    PORT = int(os.environ.get("PORT", "5000"))
    DEBUG = _bool("FLASK_DEBUG")
    CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "*")
    # SMTP opcional: sem SMTP_HOST as notificações só vão para o log.
    SMTP_HOST = os.environ.get("SMTP_HOST", "")
    SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
    SMTP_USER = os.environ.get("SMTP_USER", "")
    SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD", "")

    @classmethod
    def as_dict(cls):
        cfg = {k: getattr(cls, k) for k in dir(cls) if k.isupper()}
        if not cfg["SECRET_KEY"]:
            logger.warning("SECRET_KEY não definida; usando chave aleatória só para esta execução")
            cfg["SECRET_KEY"] = secrets.token_hex(32)
        return cfg
