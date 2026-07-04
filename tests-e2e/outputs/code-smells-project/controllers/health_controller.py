"""Controller de health e index. Não expõe segredos (o /health antigo devolvia a SECRET_KEY)."""

from flask import jsonify

from db import get_db


def index():
    return jsonify(
        {
            "mensagem": "Bem-vindo à API da Loja",
            "versao": "1.0.0",
            "endpoints": {
                "produtos": "/produtos",
                "usuarios": "/usuarios",
                "pedidos": "/pedidos",
                "login": "/login",
                "relatorios": "/relatorios/vendas",
                "health": "/health",
            },
        }
    ), 200


def health():
    db = get_db()
    counts = {
        "produtos": db.execute("SELECT COUNT(*) FROM produtos").fetchone()[0],
        "usuarios": db.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0],
        "pedidos": db.execute("SELECT COUNT(*) FROM pedidos").fetchone()[0],
    }
    return jsonify(
        {"status": "ok", "database": "connected", "counts": counts, "versao": "1.0.0"}
    ), 200
