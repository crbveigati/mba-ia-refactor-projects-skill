"""Entry point / composition root da Task Manager API."""
import logging

from flask import Flask
from flask_cors import CORS

from config.settings import Settings
from database import db
from middlewares.error_handler import register_error_handlers
from routes import BLUEPRINTS
from services.auth_service import AuthService
from services.notification_service import NotificationService
from utils.helpers import utcnow

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("app")


def create_app(config=None):
    app = Flask(__name__)
    app.config.update(Settings.as_dict())
    if config:
        app.config.update(config)

    CORS(app, origins=app.config["CORS_ORIGINS"])
    db.init_app(app)
    app.extensions["auth"] = AuthService(app.config["SECRET_KEY"], app.config["TOKEN_MAX_AGE_SECONDS"])
    app.extensions["notifications"] = NotificationService(
        host=app.config["SMTP_HOST"], port=app.config["SMTP_PORT"],
        user=app.config["SMTP_USER"], password=app.config["SMTP_PASSWORD"],
    )
    register_error_handlers(app)
    for bp in BLUEPRINTS:
        app.register_blueprint(bp)

    @app.get('/health')
    def health():
        return {'status': 'ok', 'timestamp': str(utcnow())}

    @app.get('/')
    def index():
        return {'message': 'Task Manager API', 'version': '1.0'}

    with app.app_context():
        db.create_all()
    return app


if __name__ == '__main__':
    app = create_app()
    logger.info("Task Manager API em http://%s:%s", Settings.HOST, Settings.PORT)
    app.run(host=Settings.HOST, port=Settings.PORT, debug=Settings.DEBUG)
