"""Casos de uso de categorias."""
from sqlalchemy import func

from controllers import validators as v
from database import db
from middlewares.error_handler import AppError, NotFoundError
from models import Category, Task
from models.constants import DEFAULT_COLOR


def _get_or_404(cat_id):
    cat = db.session.get(Category, cat_id)
    if not cat:
        raise NotFoundError('Categoria não encontrada')
    return cat


def list_categories():
    counts = dict(db.session.query(Task.category_id, func.count(Task.id)).group_by(Task.category_id).all())
    result = []
    for c in Category.query.all():
        data = c.to_dict()
        data['task_count'] = counts.get(c.id, 0)
        result.append(data)
    return result


def create_category(data):
    data = v.require_body(data)
    if not data.get('name'):
        raise AppError('Nome é obrigatório')
    cat = Category(name=data['name'], description=data.get('description', ''), color=data.get('color', DEFAULT_COLOR))
    db.session.add(cat)
    db.session.commit()
    return cat.to_dict()


def update_category(cat_id, data):
    cat = _get_or_404(cat_id)
    data = v.require_body(data)
    for field in ('name', 'description', 'color'):
        if field in data:
            setattr(cat, field, data[field])
    db.session.commit()
    return cat.to_dict()


def delete_category(cat_id):
    cat = _get_or_404(cat_id)
    # Desassocia as tasks na mesma transação (antes ficavam com category_id órfão).
    Task.query.filter_by(category_id=cat_id).update({Task.category_id: None})
    db.session.delete(cat)
    db.session.commit()
