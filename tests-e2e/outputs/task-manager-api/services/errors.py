"""Excecao de dominio compartilhada pela camada de servico.

Os servicos levantam `ServiceError(mensagem, status)` e as rotas traduzem
para uma resposta HTTP via error handler central, mantendo as rotas finas.
"""


class ServiceError(Exception):
    """Erro de regra de negocio com codigo HTTP associado."""

    def __init__(self, message, status_code=400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code

    def to_response(self):
        return {"error": self.message}, self.status_code
