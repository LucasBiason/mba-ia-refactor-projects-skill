"""Repositório de usuários — queries parametrizadas. Nunca expõe a senha em listagens."""

from db import get_db

_PUBLIC = ["id", "nome", "email", "tipo", "criado_em"]


def _public(row):
    return {c: row[c] for c in _PUBLIC}


def listar():
    cur = get_db().execute("SELECT * FROM usuarios")
    return [_public(r) for r in cur.fetchall()]


def buscar_por_id(usuario_id):
    cur = get_db().execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,))
    row = cur.fetchone()
    return _public(row) if row else None


def buscar_por_email(email):
    """Retorna a linha completa (inclui hash de senha) — uso interno de autenticação."""
    cur = get_db().execute("SELECT * FROM usuarios WHERE email = ?", (email,))
    return cur.fetchone()


def criar(nome, email, senha_hash, tipo="cliente"):
    db = get_db()
    cur = db.execute(
        "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
        (nome, email, senha_hash, tipo),
    )
    db.commit()
    return cur.lastrowid
