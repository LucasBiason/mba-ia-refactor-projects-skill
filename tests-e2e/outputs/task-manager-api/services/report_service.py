"""Regras de negocio dos relatorios (agregacoes de Task/User)."""

from datetime import datetime, timedelta

from sqlalchemy import case, func

from database import db
from models.task import Task
from models.user import User
from services.errors import ServiceError


def _overdue_filter():
    """Criterios de task atrasada (data limite no passado e nao finalizada)."""
    return (
        Task.due_date.isnot(None),
        Task.due_date < datetime.utcnow(),
        Task.status.notin_(("done", "cancelled")),
    )


class ReportService:
    """Casos de uso de relatorios agregados."""

    def summary(self):
        total_tasks = db.session.query(func.count(Task.id)).scalar()
        total_users = db.session.query(func.count(User.id)).scalar()
        total_categories = self._count_categories()

        by_status = self._count_grouped(Task.status)
        by_priority = self._count_grouped(Task.priority)

        overdue_list = self._overdue_list()
        seven_days_ago = datetime.utcnow() - timedelta(days=7)

        recent_tasks = Task.query.filter(Task.created_at >= seven_days_ago).count()
        recent_done = Task.query.filter(
            Task.status == "done", Task.updated_at >= seven_days_ago
        ).count()

        return {
            "generated_at": str(datetime.utcnow()),
            "overview": {
                "total_tasks": total_tasks,
                "total_users": total_users,
                "total_categories": total_categories,
            },
            "tasks_by_status": {
                "pending": by_status.get("pending", 0),
                "in_progress": by_status.get("in_progress", 0),
                "done": by_status.get("done", 0),
                "cancelled": by_status.get("cancelled", 0),
            },
            "tasks_by_priority": {
                "critical": by_priority.get(1, 0),
                "high": by_priority.get(2, 0),
                "medium": by_priority.get(3, 0),
                "low": by_priority.get(4, 0),
                "minimal": by_priority.get(5, 0),
            },
            "overdue": {
                "count": len(overdue_list),
                "tasks": overdue_list,
            },
            "recent_activity": {
                "tasks_created_last_7_days": recent_tasks,
                "tasks_completed_last_7_days": recent_done,
            },
            "user_productivity": self._user_productivity(),
        }

    def user_report(self, user_id):
        user = db.session.get(User, user_id)
        if not user:
            raise ServiceError("Usuário não encontrado", 404)

        by_status = dict(
            db.session.query(Task.status, func.count(Task.id))
            .filter(Task.user_id == user_id)
            .group_by(Task.status)
            .all()
        )
        total = sum(by_status.values())
        done = by_status.get("done", 0)

        high_priority = Task.query.filter(
            Task.user_id == user_id, Task.priority <= 2
        ).count()
        overdue = Task.query.filter(Task.user_id == user_id, *_overdue_filter()).count()

        return {
            "user": {
                "id": user.id,
                "name": user.name,
                "email": user.email,
            },
            "statistics": {
                "total_tasks": total,
                "done": done,
                "pending": by_status.get("pending", 0),
                "in_progress": by_status.get("in_progress", 0),
                "cancelled": by_status.get("cancelled", 0),
                "overdue": overdue,
                "high_priority": high_priority,
                "completion_rate": round((done / total) * 100, 2) if total else 0,
            },
        }

    # -- helpers internos ---------------------------------------------------

    def _count_categories(self):
        from models.category import Category

        return db.session.query(func.count(Category.id)).scalar()

    def _count_grouped(self, column):
        rows = db.session.query(column, func.count(Task.id)).group_by(column).all()
        return {key: count for key, count in rows}

    def _overdue_list(self):
        now = datetime.utcnow()
        tasks = Task.query.filter(*_overdue_filter()).all()
        return [
            {
                "id": t.id,
                "title": t.title,
                "due_date": str(t.due_date),
                "days_overdue": (now - t.due_date).days,
            }
            for t in tasks
        ]

    def _user_productivity(self):
        rows = (
            db.session.query(
                User.id,
                User.name,
                func.count(Task.id),
                func.sum(case((Task.status == "done", 1), else_=0)),
            )
            .outerjoin(Task, Task.user_id == User.id)
            .group_by(User.id, User.name)
            .order_by(User.id)
            .all()
        )
        stats = []
        for user_id, user_name, total, completed in rows:
            total = total or 0
            completed = completed or 0
            stats.append(
                {
                    "user_id": user_id,
                    "user_name": user_name,
                    "total_tasks": total,
                    "completed_tasks": completed,
                    "completion_rate": round((completed / total) * 100, 2)
                    if total
                    else 0,
                }
            )
        return stats
