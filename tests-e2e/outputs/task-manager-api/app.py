"""Ponto de entrada da aplicacao (application factory).

`create_app()` registra config, extensions, blueprints e um error handler
central. `app`/`db` sao expostos no modulo para compatibilidade com o
`seed.py` (`from app import app, db`).
"""

import datetime
import logging

from flask import Flask, jsonify

from config import Config
from extensions import cors, db, jwt
from routes.category_routes import category_bp
from routes.report_routes import report_bp
from routes.task_routes import task_bp
from routes.user_routes import user_bp
from services.errors import ServiceError


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    logging.basicConfig(level=logging.INFO)

    db.init_app(app)
    cors.init_app(app)
    jwt.init_app(app)

    app.register_blueprint(task_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(report_bp)
    app.register_blueprint(category_bp)

    _register_error_handlers(app)
    _register_core_routes(app)

    with app.app_context():
        db.create_all()

    return app


def _register_error_handlers(app):
    @app.errorhandler(ServiceError)
    def handle_service_error(exc):
        body, status = exc.to_response()
        return jsonify(body), status


def _register_core_routes(app):
    @app.route("/health")
    def health():
        return {"status": "ok", "timestamp": str(datetime.datetime.now())}

    @app.route("/")
    def index():
        return {"message": "Task Manager API", "version": "1.0"}


app = create_app()


if __name__ == "__main__":
    import os

    port = int(os.environ.get("PORT", "5000"))
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug)
