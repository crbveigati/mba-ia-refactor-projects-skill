"""Proteção dos endpoints administrativos por token vindo do ambiente."""
import hmac
from functools import wraps

from flask import current_app, request

from middlewares.error_handler import AppError


def require_admin(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        esperado = current_app.config.get("ADMIN_TOKEN") or ""
        recebido = request.headers.get("X-Admin-Token", "")
        if not esperado or not hmac.compare_digest(recebido, esperado):
            raise AppError("Acesso negado", 403)
        return view(*args, **kwargs)

    return wrapper
