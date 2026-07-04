"""Regras de negocio de User (CRUD + autenticacao)."""

import logging
import re

from flask_jwt_extended import create_access_token
from sqlalchemy import func

from database import db
from models.task import Task
from models.user import User
from services.errors import ServiceError

logger = logging.getLogger(__name__)

EMAIL_REGEX = r"^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$"
VALID_ROLES = ("user", "admin", "manager")


class UserService:
    """Casos de uso relacionados a User."""

    def list_users(self):
        rows = (
            db.session.query(User, func.count(Task.id))
            .outerjoin(Task, Task.user_id == User.id)
            .group_by(User.id)
            .order_by(User.id)
            .all()
        )
        result = []
        for user, task_count in rows:
            data = user.to_dict()
            data["task_count"] = task_count
            result.append(data)
        return result

    def get_user(self, user_id):
        user = self._get_or_404(user_id)
        data = user.to_dict()
        tasks = Task.query.filter_by(user_id=user_id).all()
        data["tasks"] = [t.to_dict() for t in tasks]
        return data

    def get_user_tasks(self, user_id):
        self._get_or_404(user_id)
        tasks = Task.query.filter_by(user_id=user_id).all()
        return [t.to_dict(include_overdue=True) for t in tasks]

    def create_user(self, data):
        if not data:
            raise ServiceError("Dados inválidos", 400)

        name = data.get("name")
        email = data.get("email")
        password = data.get("password")
        role = data.get("role", "user")

        if not name:
            raise ServiceError("Nome é obrigatório", 400)
        if not email:
            raise ServiceError("Email é obrigatório", 400)
        if not password:
            raise ServiceError("Senha é obrigatória", 400)
        self._validate_email(email)
        self._validate_password(password)
        self._validate_role(role)
        self._ensure_email_available(email)

        user = User()
        user.name = name
        user.email = email
        user.set_password(password)
        user.role = role

        try:
            db.session.add(user)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            logger.exception("Erro ao criar usuário: %s", e)
            raise ServiceError("Erro ao criar usuário", 500)

        logger.info("Usuário criado: %s - %s", user.id, user.name)
        return user.to_dict()

    def update_user(self, user_id, data):
        user = self._get_or_404(user_id)
        if not data:
            raise ServiceError("Dados inválidos", 400)

        if "name" in data:
            user.name = data["name"]
        if "email" in data:
            self._validate_email(data["email"])
            self._ensure_email_available(data["email"], exclude_id=user_id)
            user.email = data["email"]
        if "password" in data:
            self._validate_password(data["password"])
            user.set_password(data["password"])
        if "role" in data:
            self._validate_role(data["role"])
            user.role = data["role"]
        if "active" in data:
            user.active = data["active"]

        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            logger.exception("Erro ao atualizar usuário %s: %s", user_id, e)
            raise ServiceError("Erro ao atualizar", 500)
        return user.to_dict()

    def delete_user(self, user_id):
        user = self._get_or_404(user_id)
        tasks = Task.query.filter_by(user_id=user_id).all()
        try:
            for task in tasks:
                db.session.delete(task)
            db.session.delete(user)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            logger.exception("Erro ao deletar usuário %s: %s", user_id, e)
            raise ServiceError("Erro ao deletar", 500)
        logger.info("Usuário deletado: %s", user_id)
        return {"message": "Usuário deletado com sucesso"}

    def login(self, data):
        if not data:
            raise ServiceError("Dados inválidos", 400)
        email = data.get("email")
        password = data.get("password")
        if not email or not password:
            raise ServiceError("Email e senha são obrigatórios", 400)

        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(password):
            raise ServiceError("Credenciais inválidas", 401)
        if not user.active:
            raise ServiceError("Usuário inativo", 403)

        token = create_access_token(identity=str(user.id))
        return {
            "message": "Login realizado com sucesso",
            "user": user.to_dict(),
            "access_token": token,
        }

    # -- helpers internos ---------------------------------------------------

    def _get_or_404(self, user_id):
        user = db.session.get(User, user_id)
        if not user:
            raise ServiceError("Usuário não encontrado", 404)
        return user

    def _validate_email(self, email):
        if not re.match(EMAIL_REGEX, email):
            raise ServiceError("Email inválido", 400)

    def _validate_password(self, password):
        if len(password) < 4:
            raise ServiceError("Senha deve ter no mínimo 4 caracteres", 400)

    def _validate_role(self, role):
        if role not in VALID_ROLES:
            raise ServiceError("Role inválido", 400)

    def _ensure_email_available(self, email, exclude_id=None):
        existing = User.query.filter_by(email=email).first()
        if existing and existing.id != exclude_id:
            raise ServiceError("Email já cadastrado", 409)
