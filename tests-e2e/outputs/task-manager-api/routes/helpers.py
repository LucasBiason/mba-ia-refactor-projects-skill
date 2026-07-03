"""Utilitarios compartilhados pelas rotas (blueprints).

`handle_service_errors` traduz `ServiceError` levantado pela camada de
servico em resposta HTTP, mantendo as rotas finas e sem try/except.
"""

from functools import wraps

from flask import jsonify

from services.errors import ServiceError


def handle_service_errors(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ServiceError as exc:
            body, status = exc.to_response()
            return jsonify(body), status

    return wrapper
