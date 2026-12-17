"""Helpers puros, sem regra de domínio."""
import re
from datetime import datetime, timezone

EMAIL_PATTERN = re.compile(r'^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$')


def utcnow():
    """Substitui datetime.utcnow() (deprecated no Python 3.12+), mantendo datetime naive em UTC."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def is_valid_email(email):
    return isinstance(email, str) and bool(EMAIL_PATTERN.match(email))


def calculate_percentage(part, total):
    return round((part / total) * 100, 2) if total > 0 else 0


def parse_date(value, fmt):
    try:
        return datetime.strptime(value, fmt)
    except (TypeError, ValueError):
        return None
