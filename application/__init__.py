from flask import Flask, render_template

from .extensions import db, socketio
from .config import Config
from .settings_handling import ensure_settings


def create_app() -> Flask:
    ensure_settings()

    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    socketio.init_app(app)

    from .admin import admin_bp
    from .dashboard import dashboard_bp
    from .modules import register_modules
    from .modules.availability import enforce_internal_module_access
    from .modules.seed import seed_default_modules

    app.register_blueprint(admin_bp)
    app.register_blueprint(dashboard_bp)

    register_modules(app)
    app.before_request(enforce_internal_module_access)

    with app.app_context():
        db.create_all()
        seed_default_modules()

    @app.errorhandler(404)
    def not_found(e):
        return render_template("dashboard/not_found.html"), 404

    return app