"""Rotas de User e autenticacao: finas (desserializa -> service -> serializa)."""

from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from routes.helpers import handle_service_errors
from services.user_service import UserService

user_bp = Blueprint("users", __name__)
service = UserService()


@user_bp.route("/users", methods=["GET"])
@handle_service_errors
def get_users():
    return jsonify(service.list_users()), 200


@user_bp.route("/users/<int:user_id>", methods=["GET"])
@handle_service_errors
def get_user(user_id):
    return jsonify(service.get_user(user_id)), 200


@user_bp.route("/users/<int:user_id>/tasks", methods=["GET"])
@handle_service_errors
def get_user_tasks(user_id):
    return jsonify(service.get_user_tasks(user_id)), 200


@user_bp.route("/users", methods=["POST"])
@handle_service_errors
def create_user():
    return jsonify(service.create_user(request.get_json())), 201


@user_bp.route("/users/<int:user_id>", methods=["PUT"])
@jwt_required()
@handle_service_errors
def update_user(user_id):
    return jsonify(service.update_user(user_id, request.get_json())), 200


@user_bp.route("/users/<int:user_id>", methods=["DELETE"])
@jwt_required()
@handle_service_errors
def delete_user(user_id):
    return jsonify(service.delete_user(user_id)), 200


@user_bp.route("/login", methods=["POST"])
@handle_service_errors
def login():
    return jsonify(service.login(request.get_json())), 200
