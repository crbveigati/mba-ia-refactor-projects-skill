"""Casos de uso de tasks: validação, persistência e montagem das respostas."""
import logging

from flask import current_app
from sqlalchemy import func
from sqlalchemy.orm import joinedload

from controllers import validators as v
from database import db
from middlewares.error_handler import AppError, NotFoundError
from models import Task
from models.constants import DEFAULT_PRIORITY, DEFAULT_STATUS
from utils.helpers import calculate_percentage, utcnow

logger = logging.getLogger(__name__)


def _get_or_404(task_id):
    task = db.session.get(Task, task_id)
    if not task:
        raise NotFoundError('Task não encontrada')
    return task


def list_tasks():
    now = utcnow()
    tasks = Task.query.options(joinedload(Task.user), joinedload(Task.category)).all()  # sem N+1
    result = []
    for t in tasks:
        data = t.to_dict()
        data['overdue'] = t.is_overdue(now)
        data['user_name'] = t.user.name if t.user else None
        data['category_name'] = t.category.name if t.category else None
        result.append(data)
    return result


def get_task(task_id):
    task = _get_or_404(task_id)
    data = task.to_dict()
    data['overdue'] = task.is_overdue()
    return data


def create_task(data):
    data = v.require_body(data)
    if not data.get('title'):
        raise AppError('Título é obrigatório')
    task = Task(
        title=v.title(data['title']),
        description=data.get('description', ''),
        status=v.status(data.get('status', DEFAULT_STATUS)),
        priority=v.priority(data.get('priority', DEFAULT_PRIORITY)),
    )
    if data.get('user_id'):
        v.existing_user(data['user_id'])
    if data.get('category_id'):
        v.existing_category(data['category_id'])
    task.user_id = data.get('user_id')
    task.category_id = data.get('category_id')
    if data.get('due_date'):
        task.due_date = v.due_date(data['due_date'], 'Formato de data inválido. Use YYYY-MM-DD')
    if data.get('tags'):
        task.tags = v.tags(data['tags'])

    db.session.add(task)
    db.session.commit()
    logger.info("Task criada: %s - %s", task.id, task.title)
    if task.user:
        current_app.extensions['notifications'].notify_task_assigned(task.user, task)
    return task.to_dict()


def update_task(task_id, data):
    task = _get_or_404(task_id)
    data = v.require_body(data)
    if 'title' in data:
        task.title = v.title(data['title'])
    if 'description' in data:
        task.description = data['description']
    if 'status' in data:
        task.status = v.status(data['status'])
    if 'priority' in data:
        task.priority = v.priority(data['priority'])
    if 'user_id' in data:
        if data['user_id']:
            v.existing_user(data['user_id'])
        task.user_id = data['user_id']
    if 'category_id' in data:
        if data['category_id']:
            v.existing_category(data['category_id'])
        task.category_id = data['category_id']
    if 'due_date' in data:
        task.due_date = v.due_date(data['due_date'], 'Formato de data inválido') if data['due_date'] else None
    if 'tags' in data:
        task.tags = v.tags(data['tags'])
    task.updated_at = utcnow()
    db.session.commit()
    logger.info("Task atualizada: %s", task.id)
    return task.to_dict()


def delete_task(task_id):
    task = _get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    logger.info("Task deletada: %s", task_id)


def search_tasks(query, status, priority, user_id):
    tasks = Task.query
    if query:
        tasks = tasks.filter(db.or_(Task.title.like(f'%{query}%'), Task.description.like(f'%{query}%')))
    if status:
        tasks = tasks.filter(Task.status == status)
    try:
        if priority:
            tasks = tasks.filter(Task.priority == int(priority))
        if user_id:
            tasks = tasks.filter(Task.user_id == int(user_id))
    except ValueError:
        raise AppError('Parâmetro de busca inválido')
    return [t.to_dict() for t in tasks.all()]


def count_by_status():
    counts = dict(db.session.query(Task.status, func.count(Task.id)).group_by(Task.status).all())
    return {s: counts.get(s, 0) for s in ('pending', 'in_progress', 'done', 'cancelled')}


def stats():
    by_status = count_by_status()
    total = Task.query.count()
    now = utcnow()
    overdue = sum(1 for t in Task.query.filter(Task.due_date.isnot(None)).all() if t.is_overdue(now))
    return {
        'total': total,
        **by_status,
        'overdue': overdue,
        'completion_rate': calculate_percentage(by_status['done'], total),
    }
