"""Tratamento de erro centralizado: mapeia exceções de domínio para respostas HTTP."""

import logging

from flask import jsonify

from errors import DomainError

log = logging.getLogger("loja")


def register_error_handlers(app):
    @app.errorhandler(DomainError)
    def _handle_domain(exc):
        return jsonify({"erro": exc.message, "sucesso": False}), exc.status_code

    @app.errorhandler(404)
    def _handle_404(_exc):
        return jsonify({"erro": "Recurso não encontrado", "sucesso": False}), 404

    @app.errorhandler(Exception)
    def _handle_generic(exc):
        log.exception("Erro não tratado: %s", exc)
        return jsonify({"erro": "Erro interno", "sucesso": False}), 500
