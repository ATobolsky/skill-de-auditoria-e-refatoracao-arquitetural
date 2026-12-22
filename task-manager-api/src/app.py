from datetime import UTC, datetime

from flask import Flask
from flask_cors import CORS

from src.config.settings import Settings
from src.database import db
from src.middlewares.error_handler import register_error_handlers
from src.views.report_routes import report_bp
from src.views.task_routes import task_bp
from src.views.user_routes import user_bp


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = Settings.SECRET_KEY
    app.config["SQLALCHEMY_DATABASE_URI"] = Settings.SQLALCHEMY_DATABASE_URI
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = Settings.SQLALCHEMY_TRACK_MODIFICATIONS
    app.config["DEBUG"] = Settings.DEBUG

    CORS(app)
    db.init_app(app)

    app.register_blueprint(task_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(report_bp)

    @app.route("/health")
    def health():
        return {"status": "ok", "timestamp": str(datetime.now(UTC))}

    @app.route("/")
    def index():
        return {"message": "Task Manager API", "version": "1.0"}

    register_error_handlers(app)

    with app.app_context():
        db.create_all()

    return app


app = create_app()
