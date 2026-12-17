"""Entry point / composition root da API da Loja."""
import logging

from flask import Flask
from flask_cors import CORS

from config.settings import Settings
from controllers.pedido_controller import PedidoController
from middlewares.error_handler import register_error_handlers
from models import database
from services.notification_service import NotificationService
from views import BLUEPRINTS

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("app")


def create_app(config=None):
    app = Flask(__name__)
    app.config.update(Settings.as_dict())
    if config:
        app.config.update(config)
    CORS(app, origins=app.config["CORS_ORIGINS"])

    database.init_app(app)
    app.extensions["pedido_controller"] = PedidoController(NotificationService())
    register_error_handlers(app)
    for bp in BLUEPRINTS:
        app.register_blueprint(bp)
    return app


app = create_app()

if __name__ == "__main__":
    logger.info("Servidor iniciado em http://%s:%s", Settings.HOST, Settings.PORT)
    app.run(host=Settings.HOST, port=Settings.PORT, debug=Settings.DEBUG)
