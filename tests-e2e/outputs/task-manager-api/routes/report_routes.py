"""Rotas de relatorios: finas (desserializa -> service -> serializa)."""

from flask import Blueprint, jsonify

from routes.helpers import handle_service_errors
from services.report_service import ReportService

report_bp = Blueprint("reports", __name__)
service = ReportService()


@report_bp.route("/reports/summary", methods=["GET"])
@handle_service_errors
def summary_report():
    return jsonify(service.summary()), 200


@report_bp.route("/reports/user/<int:user_id>", methods=["GET"])
@handle_service_errors
def user_report(user_id):
    return jsonify(service.user_report(user_id)), 200
