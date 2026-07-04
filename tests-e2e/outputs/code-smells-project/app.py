"""Composition root: cria o app, conecta as camadas e inicializa o banco.

Refatoração MVC do monolito original (app.py + controllers.py + models.py + database.py).
Endpoints preservados; anti-patterns eliminados (SQL injection, credenciais hardcoded, senhas
em plaintext, endpoints admin perigosos, N+1, lógica de negócio no controller, estado global).
"""

import logging

from flask import Flask
from flask_cors import CORS

from config import Settings
from db import close_db, init_db
from middlewares.error_handler import register_error_handlers
from routes import register_routes


def create_app():
    logging.basicConfig(level=logging.INFO)
    app = Flask(__name__)
    app.config["SECRET_KEY"] = Settings.SECRET_KEY
    CORS(app)

    app.teardown_appcontext(close_db)
    register_routes(app)
    register_error_handlers(app)

    init_db()
    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=Settings.PORT, debug=Settings.DEBUG)
