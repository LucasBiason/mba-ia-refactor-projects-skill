"""Regras de negócio de usuário: hash de senha e autenticação (nunca compara senha em texto)."""

from werkzeug.security import check_password_hash, generate_password_hash

from errors import NotFoundError, UnauthorizedError, ValidationError
from models import usuario_repository as repo


def listar():
    return repo.listar()


def obter(usuario_id):
    usuario = repo.buscar_por_id(usuario_id)
    if not usuario:
        raise NotFoundError("Usuário não encontrado")
    return usuario


def criar(dados):
    if not dados:
        raise ValidationError("Dados inválidos")
    nome = dados.get("nome", "")
    email = dados.get("email", "")
    senha = dados.get("senha", "")
    if not nome or not email or not senha:
        raise ValidationError("Nome, email e senha são obrigatórios")
    return repo.criar(nome, email, generate_password_hash(senha))


def autenticar(dados):
    dados = dados or {}
    email = dados.get("email", "")
    senha = dados.get("senha", "")
    if not email or not senha:
        raise ValidationError("Email e senha são obrigatórios")
    row = repo.buscar_por_email(email)
    if not row or not check_password_hash(row["senha"], senha):
        raise UnauthorizedError("Email ou senha inválidos")
    return {
        "id": row["id"],
        "nome": row["nome"],
        "email": row["email"],
        "tipo": row["tipo"],
    }
