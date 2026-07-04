"""Controller de pedidos: só orquestra."""

from flask import jsonify, request

from services import pedido_service as svc


def criar():
    resultado = svc.criar(request.get_json())
    return jsonify(
        {"dados": resultado, "sucesso": True, "mensagem": "Pedido criado com sucesso"}
    ), 201


def listar_todos():
    return jsonify({"dados": svc.listar_todos(), "sucesso": True}), 200


def listar_por_usuario(usuario_id):
    return jsonify({"dados": svc.listar_por_usuario(usuario_id), "sucesso": True}), 200


def atualizar_status(pedido_id):
    dados = request.get_json() or {}
    svc.atualizar_status(pedido_id, dados.get("status", ""))
    return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200


def relatorio_vendas():
    return jsonify({"dados": svc.relatorio_vendas(), "sucesso": True}), 200
