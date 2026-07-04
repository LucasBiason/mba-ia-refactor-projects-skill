"""Extensions Flask instanciadas sem app (application factory pattern).

Sao vinculadas a aplicacao dentro de `create_app()` via `init_app(app)`.
`db` continua reexportado por `database.py` para manter compatibilidade.
"""

from flask_cors import CORS
from flask_jwt_extended import JWTManager

from database import db

cors = CORS()
jwt = JWTManager()

__all__ = ["db", "cors", "jwt"]
