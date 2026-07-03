"""Controller de usuários: só orquestra."""

from flask import jsonify, request

from services import usuario_service as svc


def listar():
    return jsonify({"dados": svc.listar(), "sucesso": True}), 200


def buscar(usuario_id):
    return jsonify({"dados": svc.obter(usuario_id), "sucesso": True}), 200


def criar():
    novo_id = svc.criar(request.get_json())
    return jsonify({"dados": {"id": novo_id}, "sucesso": True}), 201


def login():
    usuario = svc.autenticar(request.get_json())
    return jsonify({"dados": usuario, "sucesso": True, "mensagem": "Login OK"}), 200
