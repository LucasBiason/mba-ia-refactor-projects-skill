"""Controller de produtos: só orquestra (request -> service -> response)."""

from flask import jsonify, request

from services import produto_service as svc


def listar():
    return jsonify({"dados": svc.listar(), "sucesso": True}), 200


def buscar(produto_id):
    return jsonify({"dados": svc.obter(produto_id), "sucesso": True}), 200


def criar():
    novo_id = svc.criar(request.get_json())
    return jsonify(
        {"dados": {"id": novo_id}, "sucesso": True, "mensagem": "Produto criado"}
    ), 201


def atualizar(produto_id):
    svc.atualizar(produto_id, request.get_json())
    return jsonify({"sucesso": True, "mensagem": "Produto atualizado"}), 200


def deletar(produto_id):
    svc.deletar(produto_id)
    return jsonify({"sucesso": True, "mensagem": "Produto deletado"}), 200


def busca():
    args = request.args
    resultados = svc.buscar(
        args.get("q"),
        args.get("categoria"),
        args.get("preco_min"),
        args.get("preco_max"),
    )
    return jsonify(
        {"dados": resultados, "total": len(resultados), "sucesso": True}
    ), 200
