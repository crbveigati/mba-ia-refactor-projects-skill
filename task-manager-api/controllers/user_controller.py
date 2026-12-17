"""Casos de uso de usuários e autenticação."""
import logging

from flask import current_app
from sqlalchemy import func

from controllers import validators as v
from database import db
from middlewares.error_handler import AppError, NotFoundError
from models import Task, User
from models.constants import DEFAULT_ROLE, MIN_PASSWORD_LENGTH, VALID_ROLES
from utils.helpers import is_valid_email, utcnow

logger = logging.getLogger(__name__)


def get_or_404(user_id):
    user = db.session.get(User, user_id)
    if not user:
        raise NotFoundError('Usuário não encontrado')
    return user


def list_users():
    counts = dict(db.session.query(Task.user_id, func.count(Task.id)).group_by(Task.user_id).all())  # sem N+1
    result = []
    for u in User.query.all():
        data = u.to_dict()
        data['task_count'] = counts.get(u.id, 0)
        result.append(data)
    return result


def get_user(user_id):
    data = get_or_404(user_id).to_dict()
    data['tasks'] = [t.to_dict() for t in Task.query.filter_by(user_id=user_id).all()]
    return data


def create_user(data):
    data = v.require_body(data)
    name, email, password = data.get('name'), data.get('email'), data.get('password')
    role = data.get('role', DEFAULT_ROLE)
    if not name:
        raise AppError('Nome é obrigatório')
    if not email:
        raise AppError('Email é obrigatório')
    if not password:
        raise AppError('Senha é obrigatória')
    if not is_valid_email(email):
        raise AppError('Email inválido')
    if len(password) < MIN_PASSWORD_LENGTH:
        raise AppError('Senha deve ter no mínimo 4 caracteres')
    if User.query.filter_by(email=email).first():
        raise AppError('Email já cadastrado', 409)
    if role not in VALID_ROLES:
        raise AppError('Role inválido')
    user = User(name=name, email=email, role=role)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    logger.info("Usuário criado: %s - %s", user.id, user.name)
    return user.to_dict()


def update_user(user_id, data):
    user = get_or_404(user_id)
    data = v.require_body(data)
    if 'name' in data:
        if not data['name']:
            raise AppError('Nome é obrigatório')
        user.name = data['name']
    if 'email' in data:
        if not is_valid_email(data['email']):
            raise AppError('Email inválido')
        existing = User.query.filter_by(email=data['email']).first()
        if existing and existing.id != user_id:
            raise AppError('Email já cadastrado', 409)
        user.email = data['email']
    if 'password' in data:
        if not isinstance(data['password'], str) or len(data['password']) < MIN_PASSWORD_LENGTH:
            raise AppError('Senha muito curta')
        user.set_password(data['password'])
    if 'role' in data:
        if data['role'] not in VALID_ROLES:
            raise AppError('Role inválido')
        user.role = data['role']
    if 'active' in data:
        if not isinstance(data['active'], bool):
            raise AppError('Active deve ser booleano')
        user.active = data['active']
    db.session.commit()
    return user.to_dict()


def delete_user(user_id):
    user = get_or_404(user_id)
    Task.query.filter_by(user_id=user_id).delete()  # mesma transação do delete do usuário
    db.session.delete(user)
    db.session.commit()
    logger.info("Usuário deletado: %s", user_id)


def user_tasks(user_id):
    get_or_404(user_id)
    now = utcnow()
    result = []
    for t in Task.query.filter_by(user_id=user_id).all():
        result.append({
            'id': t.id,
            'title': t.title,
            'description': t.description,
            'status': t.status,
            'priority': t.priority,
            'created_at': str(t.created_at),
            'due_date': str(t.due_date) if t.due_date else None,
            'overdue': t.is_overdue(now),
        })
    return result


def login(data):
    data = v.require_body(data)
    email, password = data.get('email'), data.get('password')
    if not email or not password:
        raise AppError('Email e senha são obrigatórios')
    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        raise AppError('Credenciais inválidas', 401)
    if not user.active:
        raise AppError('Usuário inativo', 403)
    db.session.commit()  # persiste eventual migração do hash legado
    return {
        'message': 'Login realizado com sucesso',
        'user': user.to_dict(),
        'token': current_app.extensions['auth'].issue_token(user),
    }
