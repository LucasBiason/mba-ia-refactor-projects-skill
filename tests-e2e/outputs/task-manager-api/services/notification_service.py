"""Servico de notificacoes por e-mail.

As credenciais SMTP vem da config da aplicacao (variaveis de ambiente),
nunca hardcoded. Com `SMTP_ENABLED=false` (default) o envio e apenas
registrado em log — util para dev/CI sem servidor SMTP.
"""

import logging
import smtplib
from datetime import datetime

from flask import current_app

logger = logging.getLogger(__name__)


class NotificationService:
    """Envia e-mails de notificacao e mantem historico em memoria."""

    def __init__(self):
        self.notifications = []

    def _smtp_config(self):
        cfg = current_app.config
        return {
            "host": cfg.get("SMTP_HOST"),
            "port": cfg.get("SMTP_PORT"),
            "user": cfg.get("SMTP_USER"),
            "password": cfg.get("SMTP_PASSWORD"),
            "enabled": cfg.get("SMTP_ENABLED", False),
        }

    def send_email(self, to, subject, body):
        cfg = self._smtp_config()
        if not cfg["enabled"]:
            logger.info("SMTP desabilitado; e-mail para %s ignorado", to)
            return False
        try:
            server = smtplib.SMTP(cfg["host"], cfg["port"])
            server.starttls()
            if cfg["user"]:
                server.login(cfg["user"], cfg["password"])
            message = f"Subject: {subject}\n\n{body}"
            server.sendmail(cfg["user"], to, message)
            server.quit()
            logger.info("Email enviado para %s", to)
            return True
        except Exception as e:
            logger.exception("Erro ao enviar email para %s: %s", to, e)
            return False

    def notify_task_assigned(self, user, task):
        subject = f"Nova task atribuída: {task.title}"
        body = (
            f"Olá {user.name},\n\n"
            f"A task '{task.title}' foi atribuída a você.\n\n"
            f"Prioridade: {task.priority}\nStatus: {task.status}"
        )
        self.send_email(user.email, subject, body)
        self.notifications.append(
            {
                "type": "task_assigned",
                "user_id": user.id,
                "task_id": task.id,
                "timestamp": datetime.utcnow(),
            }
        )

    def notify_task_overdue(self, user, task):
        subject = f"Task atrasada: {task.title}"
        body = (
            f"Olá {user.name},\n\n"
            f"A task '{task.title}' está atrasada!\n\n"
            f"Data limite: {task.due_date}"
        )
        self.send_email(user.email, subject, body)

    def get_notifications(self, user_id):
        return [n for n in self.notifications if n["user_id"] == user_id]
