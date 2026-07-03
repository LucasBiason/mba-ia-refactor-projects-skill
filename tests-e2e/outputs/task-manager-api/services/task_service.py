"""Regras de negocio de Task.

Concentra validacao, persistencia e agregacoes de Task. As rotas apenas
desserializam a requisicao, chamam o servico e serializam o resultado.
"""

import logging
from datetime import datetime

from sqlalchemy import func
from sqlalchemy.orm import joinedload

from database import db
from models.category import Category
from models.task import Task
from models.user import User
from services.errors import ServiceError
from services.notification_service import NotificationService

logger = logging.getLogger(__name__)

VALID_STATUSES = ("pending", "in_progress", "done", "cancelled")


class TaskService:
    """Casos de uso relacionados a Task."""

    def __init__(self, notification_service=None):
        self.notifications = notification_service or NotificationService()

    def list_tasks(self):
        tasks = (
            Task.query.options(joinedload(Task.user), joinedload(Task.category))
            .order_by(Task.id)
            .all()
        )
        return [t.to_dict(include_overdue=True, include_relations=True) for t in tasks]

    def get_task(self, task_id):
        task = db.session.get(Task, task_id)
        if not task:
            raise ServiceError("Task não encontrada", 404)
        return task.to_dict(include_overdue=True)

    def create_task(self, data):
        if not data:
            raise ServiceError("Dados inválidos", 400)

        title = self._validate_title(data.get("title"))
        status = self._validate_status(data.get("status", "pending"))
        priority = self._validate_priority(data.get("priority", 3))
        user = self._resolve_user(data.get("user_id"))
        category = self._resolve_category(data.get("category_id"))

        task = Task()
        task.title = title
        task.description = data.get("description", "")
        task.status = status
        task.priority = priority
        task.user_id = user.id if user else None
        task.category_id = category.id if category else None
        task.due_date = self._parse_due_date(data.get("due_date"))
        task.tags = self._normalize_tags(data.get("tags"))

        try:
            db.session.add(task)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            logger.exception("Erro ao criar task: %s", e)
            raise ServiceError("Erro ao criar task", 500)

        logger.info("Task criada: %s - %s", task.id, task.title)
        if user:
            self.notifications.notify_task_assigned(user, task)
        return task.to_dict()

    def update_task(self, task_id, data):
        task = db.session.get(Task, task_id)
        if not task:
            raise ServiceError("Task não encontrada", 404)
        if not data:
            raise ServiceError("Dados inválidos", 400)

        if "title" in data:
            task.title = self._validate_title(data["title"])
        if "description" in data:
            task.description = data["description"]
        if "status" in data:
            task.status = self._validate_status(data["status"])
        if "priority" in data:
            task.priority = self._validate_priority(data["priority"])
        if "user_id" in data:
            user = self._resolve_user(data["user_id"])
            task.user_id = user.id if user else None
        if "category_id" in data:
            category = self._resolve_category(data["category_id"])
            task.category_id = category.id if category else None
        if "due_date" in data:
            task.due_date = self._parse_due_date(data["due_date"])
        if "tags" in data:
            task.tags = self._normalize_tags(data["tags"])

        task.updated_at = datetime.utcnow()

        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            logger.exception("Erro ao atualizar task %s: %s", task_id, e)
            raise ServiceError("Erro ao atualizar", 500)

        logger.info("Task atualizada: %s", task.id)
        return task.to_dict()

    def delete_task(self, task_id):
        task = db.session.get(Task, task_id)
        if not task:
            raise ServiceError("Task não encontrada", 404)
        try:
            db.session.delete(task)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            logger.exception("Erro ao deletar task %s: %s", task_id, e)
            raise ServiceError("Erro ao deletar", 500)
        logger.info("Task deletada: %s", task_id)
        return {"message": "Task deletada com sucesso"}

    def search_tasks(self, query=None, status=None, priority=None, user_id=None):
        tasks = Task.query
        if query:
            tasks = tasks.filter(
                db.or_(
                    Task.title.like(f"%{query}%"),
                    Task.description.like(f"%{query}%"),
                )
            )
        if status:
            tasks = tasks.filter(Task.status == status)
        if priority:
            tasks = tasks.filter(Task.priority == int(priority))
        if user_id:
            tasks = tasks.filter(Task.user_id == int(user_id))
        return [t.to_dict() for t in tasks.all()]

    def stats(self):
        rows = (
            db.session.query(Task.status, func.count(Task.id))
            .group_by(Task.status)
            .all()
        )
        by_status = {status: count for status, count in rows}
        total = sum(by_status.values())
        done = by_status.get("done", 0)
        return {
            "total": total,
            "pending": by_status.get("pending", 0),
            "in_progress": by_status.get("in_progress", 0),
            "done": done,
            "cancelled": by_status.get("cancelled", 0),
            "overdue": self._count_overdue(),
            "completion_rate": round((done / total) * 100, 2) if total else 0,
        }

    # -- helpers internos ---------------------------------------------------

    def _count_overdue(self):
        return Task.query.filter(
            Task.due_date.isnot(None),
            Task.due_date < datetime.utcnow(),
            Task.status.notin_(("done", "cancelled")),
        ).count()

    def _validate_title(self, title):
        if not title:
            raise ServiceError("Título é obrigatório", 400)
        if len(title) < 3:
            raise ServiceError("Título muito curto", 400)
        if len(title) > 200:
            raise ServiceError("Título muito longo", 400)
        return title

    def _validate_status(self, status):
        if status not in VALID_STATUSES:
            raise ServiceError("Status inválido", 400)
        return status

    def _validate_priority(self, priority):
        if priority < 1 or priority > 5:
            raise ServiceError("Prioridade deve ser entre 1 e 5", 400)
        return priority

    def _resolve_user(self, user_id):
        if not user_id:
            return None
        user = db.session.get(User, user_id)
        if not user:
            raise ServiceError("Usuário não encontrado", 404)
        return user

    def _resolve_category(self, category_id):
        if not category_id:
            return None
        category = db.session.get(Category, category_id)
        if not category:
            raise ServiceError("Categoria não encontrada", 404)
        return category

    def _parse_due_date(self, due_date):
        if not due_date:
            return None
        try:
            return datetime.strptime(due_date, "%Y-%m-%d")
        except (ValueError, TypeError):
            raise ServiceError("Formato de data inválido. Use YYYY-MM-DD", 400)

    def _normalize_tags(self, tags):
        if not tags:
            return None
        if isinstance(tags, list):
            return ",".join(tags)
        return tags
