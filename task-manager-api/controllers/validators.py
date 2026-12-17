"""Validações compartilhadas pelos controllers."""
from database import db
from middlewares.error_handler import AppError, NotFoundError
from models import Category, User
from models.constants import (
    DATE_FORMAT, MAX_PRIORITY, MAX_TITLE_LENGTH, MIN_PRIORITY, MIN_TITLE_LENGTH, VALID_STATUSES,
)
from utils.helpers import parse_date


def require_body(data):
    if not data or not isinstance(data, dict):
        raise AppError('Dados inválidos')
    return data


def title(value):
    if not isinstance(value, str):
        raise AppError('Título é obrigatório')
    if len(value) < MIN_TITLE_LENGTH:
        raise AppError('Título muito curto')
    if len(value) > MAX_TITLE_LENGTH:
        raise AppError('Título muito longo')
    return value


def status(value):
    if value not in VALID_STATUSES:
        raise AppError('Status inválido')
    return value


def priority(value):
    if isinstance(value, bool) or not isinstance(value, int) or not MIN_PRIORITY <= value <= MAX_PRIORITY:
        raise AppError('Prioridade deve ser entre 1 e 5')
    return value


def due_date(value, message):
    parsed = parse_date(value, DATE_FORMAT)
    if parsed is None:
        raise AppError(message)
    return parsed


def tags(value):
    return ','.join(value) if isinstance(value, list) else value


def existing_user(user_id):
    if not db.session.get(User, user_id):
        raise NotFoundError('Usuário não encontrado')
    return user_id


def existing_category(category_id):
    if not db.session.get(Category, category_id):
        raise NotFoundError('Categoria não encontrada')
    return category_id
