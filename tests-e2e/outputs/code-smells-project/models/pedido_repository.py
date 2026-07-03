"""Repositório de pedidos — queries parametrizadas e listagem sem N+1 (JOIN único)."""

from db import get_db

_LISTAGEM = """
    SELECT p.id, p.usuario_id, p.status, p.total, p.criado_em,
           ip.produto_id, ip.quantidade, ip.preco_unitario, pr.nome AS produto_nome
    FROM pedidos p
    LEFT JOIN itens_pedido ip ON ip.pedido_id = p.id
    LEFT JOIN produtos pr ON pr.id = ip.produto_id
    {where}
    ORDER BY p.id
"""


def _agrupar(rows):
    pedidos = {}
    ordem = []
    for r in rows:
        pid = r["id"]
        if pid not in pedidos:
            pedidos[pid] = {
                "id": pid,
                "usuario_id": r["usuario_id"],
                "status": r["status"],
                "total": r["total"],
                "criado_em": r["criado_em"],
                "itens": [],
            }
            ordem.append(pid)
        if r["produto_id"] is not None:
            pedidos[pid]["itens"].append(
                {
                    "produto_id": r["produto_id"],
                    "produto_nome": r["produto_nome"] or "Desconhecido",
                    "quantidade": r["quantidade"],
                    "preco_unitario": r["preco_unitario"],
                }
            )
    return [pedidos[pid] for pid in ordem]


def listar_todos():
    cur = get_db().execute(_LISTAGEM.format(where=""))
    return _agrupar(cur.fetchall())


def listar_por_usuario(usuario_id):
    cur = get_db().execute(
        _LISTAGEM.format(where="WHERE p.usuario_id = ?"), (usuario_id,)
    )
    return _agrupar(cur.fetchall())


def criar(usuario_id, total, itens):
    """Cria o pedido, seus itens e decrementa o estoque numa única transação."""
    db = get_db()
    cur = db.execute(
        "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, 'pendente', ?)",
        (usuario_id, total),
    )
    pedido_id = cur.lastrowid
    for it in itens:
        db.execute(
            "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) VALUES (?, ?, ?, ?)",
            (pedido_id, it["produto_id"], it["quantidade"], it["preco_unitario"]),
        )
        db.execute(
            "UPDATE produtos SET estoque = estoque - ? WHERE id = ?",
            (it["quantidade"], it["produto_id"]),
        )
    db.commit()
    return pedido_id


def atualizar_status(pedido_id, novo_status):
    db = get_db()
    db.execute("UPDATE pedidos SET status = ? WHERE id = ?", (novo_status, pedido_id))
    db.commit()


def resumo_vendas():
    db = get_db()
    total_pedidos = db.execute("SELECT COUNT(*) FROM pedidos").fetchone()[0]
    faturamento = db.execute("SELECT COALESCE(SUM(total), 0) FROM pedidos").fetchone()[
        0
    ]
    por_status = {
        s: db.execute("SELECT COUNT(*) FROM pedidos WHERE status = ?", (s,)).fetchone()[
            0
        ]
        for s in ("pendente", "aprovado", "cancelado")
    }
    return total_pedidos, faturamento, por_status
