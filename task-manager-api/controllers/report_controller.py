"""Relatórios agregados (consultas com GROUP BY em vez de N+1)."""
from datetime import timedelta

from sqlalchemy import func

from controllers.task_controller import count_by_status
from controllers.user_controller import get_or_404
from database import db
from models import Category, Task, User
from models.constants import HIGH_PRIORITY_MAX
from utils.helpers import calculate_percentage, utcnow

PRIORITY_LABELS = {1: 'critical', 2: 'high', 3: 'medium', 4: 'low', 5: 'minimal'}


def summary():
    now = utcnow()
    by_priority = dict(db.session.query(Task.priority, func.count(Task.id)).group_by(Task.priority).all())
    overdue = [t for t in Task.query.filter(Task.due_date.isnot(None)).all() if t.is_overdue(now)]
    seven_days_ago = now - timedelta(days=7)

    per_user = {}
    for user_id, status, total in (
        db.session.query(Task.user_id, Task.status, func.count(Task.id)).group_by(Task.user_id, Task.status).all()
    ):
        bucket = per_user.setdefault(user_id, {'total': 0, 'done': 0})
        bucket['total'] += total
        if status == 'done':
            bucket['done'] += total
    user_stats = []
    for u in User.query.all():
        s = per_user.get(u.id, {'total': 0, 'done': 0})
        user_stats.append({
            'user_id': u.id,
            'user_name': u.name,
            'total_tasks': s['total'],
            'completed_tasks': s['done'],
            'completion_rate': calculate_percentage(s['done'], s['total']),
        })

    return {
        'generated_at': str(now),
        'overview': {
            'total_tasks': Task.query.count(),
            'total_users': User.query.count(),
            'total_categories': Category.query.count(),
        },
        'tasks_by_status': count_by_status(),
        'tasks_by_priority': {label: by_priority.get(p, 0) for p, label in PRIORITY_LABELS.items()},
        'overdue': {
            'count': len(overdue),
            'tasks': [
                {'id': t.id, 'title': t.title, 'due_date': str(t.due_date), 'days_overdue': t.days_overdue(now)}
                for t in overdue
            ],
        },
        'recent_activity': {
            'tasks_created_last_7_days': Task.query.filter(Task.created_at >= seven_days_ago).count(),
            'tasks_completed_last_7_days': Task.query.filter(
                Task.status == 'done', Task.updated_at >= seven_days_ago
            ).count(),
        },
        'user_productivity': user_stats,
    }


def user_report(user_id):
    user = get_or_404(user_id)
    tasks = Task.query.filter_by(user_id=user_id).all()
    now = utcnow()
    counts = {s: sum(1 for t in tasks if t.status == s) for s in ('done', 'pending', 'in_progress', 'cancelled')}
    total = len(tasks)
    return {
        'user': {'id': user.id, 'name': user.name, 'email': user.email},
        'statistics': {
            'total_tasks': total,
            **counts,
            'overdue': sum(1 for t in tasks if t.is_overdue(now)),
            'high_priority': sum(1 for t in tasks if t.priority <= HIGH_PRIORITY_MAX),
            'completion_rate': calculate_percentage(counts['done'], total),
        },
    }
