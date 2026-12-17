"""Constantes de domínio (antes literais repetidos nas rotas)."""
VALID_STATUSES = ("pending", "in_progress", "done", "cancelled")
CLOSED_STATUSES = ("done", "cancelled")
VALID_ROLES = ("user", "admin", "manager")
DEFAULT_STATUS = "pending"
DEFAULT_ROLE = "user"
DEFAULT_PRIORITY = 3
MIN_PRIORITY, MAX_PRIORITY = 1, 5
HIGH_PRIORITY_MAX = 2
MIN_TITLE_LENGTH, MAX_TITLE_LENGTH = 3, 200
MIN_PASSWORD_LENGTH = 4
DEFAULT_COLOR = "#000000"
DATE_FORMAT = "%Y-%m-%d"
