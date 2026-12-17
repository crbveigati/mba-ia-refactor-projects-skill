"""Tratamento de erros centralizado, mantendo o formato {"erro": ...} da API."""
import logging

from flask import jsonify
from werkzeug.exceptions import HTTPException

logger = logging.getLogger(__name__)


class AppError(Exception):
    def __init__(self, mensagem, status=400, extra=None):
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.status = status
        self.extra = extra or {}


class NotFoundError(AppError):
    def __init__(self, mensagem, extra=None):
        super().__init__(mensagem, 404, extra)


def register_error_handlers(app):
    @app.errorhandler(AppError)
    def _app_error(err):
        return jsonify({"erro": err.mensagem, **err.extra}), err.status

    @app.errorhandler(HTTPException)
    def _http_error(err):
        return jsonify({"erro": err.description}), err.code

    @app.errorhandler(Exception)
    def _unexpected(err):
        logger.exception("Erro inesperado: %s", err)
        return jsonify({"erro": "Erro interno do servidor"}), 500
