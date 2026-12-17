"""Configuração da aplicação lida do ambiente (nenhum segredo versionado)."""
import logging
import os
import secrets

logger = logging.getLogger(__name__)


def _bool(name, default="0"):
    return os.environ.get(name, default).strip().lower() in ("1", "true", "yes", "on")


class Settings:
    APP_VERSION = "1.0.0"
    APP_ENV = os.environ.get("APP_ENV", "development")
    DATABASE_PATH = os.environ.get("DATABASE_PATH", "loja.db")
    HOST = os.environ.get("HOST", "127.0.0.1")
    PORT = int(os.environ.get("PORT", "5000"))
    DEBUG = _bool("FLASK_DEBUG")
    CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "*")
    # Sem ADMIN_TOKEN definido os endpoints /admin/* ficam bloqueados (403).
    ADMIN_TOKEN = os.environ.get("ADMIN_TOKEN", "")
    SECRET_KEY = os.environ.get("SECRET_KEY", "")

    @classmethod
    def as_dict(cls):
        cfg = {k: getattr(cls, k) for k in dir(cls) if k.isupper()}
        if not cfg["SECRET_KEY"]:
            logger.warning("SECRET_KEY não definida; usando chave aleatória só para esta execução")
            cfg["SECRET_KEY"] = secrets.token_hex(32)
        return cfg
