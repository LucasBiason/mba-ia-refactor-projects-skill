"""Rotas de Category: finas (desserializa -> service -> serializa).

Extraidas do blueprint de reports para um blueprint proprio.
"""

from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from routes.helpers import handle_service_errors
from services.category_service import CategoryService

category_bp = Blueprint("categories", __name__)
service = CategoryService()


@category_bp.route("/categories", methods=["GET"])
@handle_service_errors
def get_categories():
    return jsonify(service.list_categories()), 200


@category_bp.route("/categories", methods=["POST"])
@jwt_required()
@handle_service_errors
def create_category():
    return jsonify(service.create_category(request.get_json())), 201


@category_bp.route("/categories/<int:cat_id>", methods=["PUT"])
@jwt_required()
@handle_service_errors
def update_category(cat_id):
    return jsonify(service.update_category(cat_id, request.get_json())), 200


@category_bp.route("/categories/<int:cat_id>", methods=["DELETE"])
@jwt_required()
@handle_service_errors
def delete_category(cat_id):
    return jsonify(service.delete_category(cat_id)), 200
