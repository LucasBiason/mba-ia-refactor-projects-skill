"""Funcoes utilitarias genericas e constantes de validacao."""

import logging
import re
from datetime import datetime

logger = logging.getLogger(__name__)

VALID_STATUSES = ["pending", "in_progress", "done", "cancelled"]
VALID_ROLES = ["user", "admin", "manager"]
MAX_TITLE_LENGTH = 200
MIN_TITLE_LENGTH = 3
MIN_PASSWORD_LENGTH = 4
DEFAULT_PRIORITY = 3
DEFAULT_COLOR = "#000000"

EMAIL_REGEX = r"^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$"


def format_date(date_obj):
    if date_obj:
        return str(date_obj)
    return None


def calculate_percentage(part, total):
    if total == 0:
        return 0
    return round((part / total) * 100, 2)


def validate_email(email):
    return bool(re.match(EMAIL_REGEX, email))


def sanitize_string(s):
    if s:
        return s.strip()
    return s


def log_action(action, details=None):
    logger.info("ACTION: %s", action)
    if details:
        logger.info("  DETAILS: %s", details)


def parse_date(date_string):
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(date_string, fmt)
        except (ValueError, TypeError):
            continue
    return None


def is_valid_color(color):
    return bool(color) and len(color) == 7 and color[0] == "#"


def process_task_data(data, existing_task=None):
    result = {}

    if "title" in data:
        title = data["title"]
        if not title:
            return None, "Título não pode ser vazio"
        title = title.strip()
        if len(title) < MIN_TITLE_LENGTH or len(title) > MAX_TITLE_LENGTH:
            return None, "Título deve ter entre 3 e 200 caracteres"
        result["title"] = title

    if "description" in data:
        result["description"] = data["description"]

    if "status" in data:
        if data["status"] in VALID_STATUSES:
            result["status"] = data["status"]
        else:
            return None, "Status inválido"

    if "priority" in data:
        try:
            p = int(data["priority"])
        except (ValueError, TypeError):
            return None, "Prioridade inválida"
        if 1 <= p <= 5:
            result["priority"] = p
        else:
            return None, "Prioridade deve ser entre 1 e 5"

    if "due_date" in data:
        if data["due_date"]:
            parsed = parse_date(data["due_date"])
            if parsed:
                result["due_date"] = parsed
            else:
                return None, "Data inválida"
        else:
            result["due_date"] = None

    if "tags" in data:
        tags = data["tags"]
        if isinstance(tags, list):
            result["tags"] = ",".join(tags)
        else:
            result["tags"] = tags

    return result, None
