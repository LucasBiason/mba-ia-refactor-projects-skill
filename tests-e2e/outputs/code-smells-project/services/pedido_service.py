"""Regras de negócio de pedido: cálculo de total/estoque, desconto por faixa e relatório."""

from config import FAIXAS_DESCONTO, STATUS_PEDIDO
from errors import ValidationError
from models import pedido_repository as pedido_repo
from models import produto_repository as produto_repo
from services import notificacao_service


def listar_todos():
    return pedido_repo.listar_todos()


def listar_por_usuario(usuario_id):
    return pedido_repo.listar_por_usuario(usuario_id)


def criar(dados):
    if not dados:
        raise ValidationError("Dados inválidos")
    usuario_id = dados.get("usuario_id")
    itens = dados.get("itens", [])
    if not usuario_id:
        raise ValidationError("usuario_id é obrigatório")
    if not itens:
        raise ValidationError("Pedido deve ter pelo menos 1 item")

    total = 0
    itens_calc = []
    for item in itens:
        produto = produto_repo.buscar_por_id(item.get("produto_id"))
        if not produto:
            raise ValidationError(f"Produto {item.get('produto_id')} não encontrado")
        quantidade = item.get("quantidade", 0)
        if produto["estoque"] < quantidade:
            raise ValidationError(f"Estoque insuficiente para {produto['nome']}")
        total += produto["preco"] * quantidade
        itens_calc.append(
            {
                "produto_id": produto["id"],
                "quantidade": quantidade,
                "preco_unitario": produto["preco"],
            }
        )

    pedido_id = pedido_repo.criar(usuario_id, total, itens_calc)
    notificacao_service.pedido_criado(pedido_id, usuario_id)
    return {"pedido_id": pedido_id, "total": total}


def atualizar_status(pedido_id, novo_status):
    if novo_status not in STATUS_PEDIDO:
        raise ValidationError("Status inválido")
    pedido_repo.atualizar_status(pedido_id, novo_status)
    notificacao_service.status_alterado(pedido_id, novo_status)


def relatorio_vendas():
    total_pedidos, faturamento, por_status = pedido_repo.resumo_vendas()
    desconto = 0
    for limiar, taxa in FAIXAS_DESCONTO:
        if faturamento > limiar:
            desconto = faturamento * taxa
            break
    return {
        "total_pedidos": total_pedidos,
        "faturamento_bruto": round(faturamento, 2),
        "desconto_aplicavel": round(desconto, 2),
        "faturamento_liquido": round(faturamento - desconto, 2),
        "pedidos_pendentes": por_status["pendente"],
        "pedidos_aprovados": por_status["aprovado"],
        "pedidos_cancelados": por_status["cancelado"],
        "ticket_medio": round(faturamento / total_pedidos, 2) if total_pedidos else 0,
    }
