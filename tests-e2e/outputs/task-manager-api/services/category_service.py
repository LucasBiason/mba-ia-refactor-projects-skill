"""Regras de negocio de Category (CRUD)."""

import logging

from sqlalchemy import func

from database import db
from models.category import Category
from models.task import Task
from services.errors import ServiceError

logger = logging.getLogger(__name__)


class CategoryService:
    """Casos de uso relacionados a Category."""

    def list_categories(self):
        rows = (
            db.session.query(Category, func.count(Task.id))
            .outerjoin(Task, Task.category_id == Category.id)
            .group_by(Category.id)
            .order_by(Category.id)
            .all()
        )
        result = []
        for category, task_count in rows:
            data = category.to_dict()
            data["task_count"] = task_count
            result.append(data)
        return result

    def create_category(self, data):
        if not data:
            raise ServiceError("Dados inválidos", 400)
        name = data.get("name")
        if not name:
            raise ServiceError("Nome é obrigatório", 400)

        category = Category()
        category.name = name
        category.description = data.get("description", "")
        category.color = data.get("color", "#000000")

        try:
            db.session.add(category)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            logger.exception("Erro ao criar categoria: %s", e)
            raise ServiceError("Erro ao criar categoria", 500)
        return category.to_dict()

    def update_category(self, category_id, data):
        category = self._get_or_404(category_id)
        if not data:
            raise ServiceError("Dados inválidos", 400)
        if "name" in data:
            category.name = data["name"]
        if "description" in data:
            category.description = data["description"]
        if "color" in data:
            category.color = data["color"]

        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            logger.exception("Erro ao atualizar categoria %s: %s", category_id, e)
            raise ServiceError("Erro ao atualizar", 500)
        return category.to_dict()

    def delete_category(self, category_id):
        category = self._get_or_404(category_id)
        try:
            db.session.delete(category)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            logger.exception("Erro ao deletar categoria %s: %s", category_id, e)
            raise ServiceError("Erro ao deletar", 500)
        return {"message": "Categoria deletada"}

    def _get_or_404(self, category_id):
        category = db.session.get(Category, category_id)
        if not category:
            raise ServiceError("Categoria não encontrada", 404)
        return category
