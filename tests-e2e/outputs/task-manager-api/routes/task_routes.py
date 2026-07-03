"""Rotas de Task: finas (desserializa -> service -> serializa)."""

from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from routes.helpers import handle_service_errors
from services.task_service import TaskService

task_bp = Blueprint("tasks", __name__)
service = TaskService()


@task_bp.route("/tasks", methods=["GET"])
@handle_service_errors
def get_tasks():
    return jsonify(service.list_tasks()), 200


@task_bp.route("/tasks/search", methods=["GET"])
@handle_service_errors
def search_tasks():
    results = service.search_tasks(
        query=request.args.get("q", ""),
        status=request.args.get("status", ""),
        priority=request.args.get("priority", ""),
        user_id=request.args.get("user_id", ""),
    )
    return jsonify(results), 200


@task_bp.route("/tasks/stats", methods=["GET"])
@handle_service_errors
def task_stats():
    return jsonify(service.stats()), 200


@task_bp.route("/tasks/<int:task_id>", methods=["GET"])
@handle_service_errors
def get_task(task_id):
    return jsonify(service.get_task(task_id)), 200


@task_bp.route("/tasks", methods=["POST"])
@jwt_required()
@handle_service_errors
def create_task():
    return jsonify(service.create_task(request.get_json())), 201


@task_bp.route("/tasks/<int:task_id>", methods=["PUT"])
@jwt_required()
@handle_service_errors
def update_task(task_id):
    return jsonify(service.update_task(task_id, request.get_json())), 200


@task_bp.route("/tasks/<int:task_id>", methods=["DELETE"])
@jwt_required()
@handle_service_errors
def delete_task(task_id):
    return jsonify(service.delete_task(task_id)), 200
