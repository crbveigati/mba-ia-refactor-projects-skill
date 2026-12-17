"""Tratamento de erros centralizado, mantendo o formato {"error": ...} da API."""
import logging

from flask import jsonify
from werkzeug.exceptions import HTTPException

from database import db

logger = logging.getLogger(__name__)


class AppError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.message = message
        self.status = status


class NotFoundError(AppError):
    def __init__(self, message):
        super().__init__(message, 404)


def register_error_handlers(app):
    @app.errorhandler(AppError)
    def _app_error(err):
        db.session.rollback()
        return jsonify({'error': err.message}), err.status

    @app.errorhandler(HTTPException)
    def _http_error(err):
        return jsonify({'error': err.description}), err.code

    @app.errorhandler(Exception)
    def _unexpected(err):
        db.session.rollback()
        logger.exception("Erro inesperado: %s", err)
        return jsonify({'error': 'Erro interno'}), 500
