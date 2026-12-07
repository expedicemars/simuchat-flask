from .chat import chat_bp
from .documentation import documentation_bp
from .eclss_telemetry import eclss_bp
from .asteroids import asteroids_bp


INTERNAL_BLUEPRINT_ENDPOINTS = {
    "documentation": "documentation.index",
    "chat": "chat.chat",
    "asteroids": "asteroids.index",
    "eclss": "eclss.index",
    "admin": "admin.admin",
}

INTERNAL_BLUEPRINTS = {
    "documentation": documentation_bp,
    "chat": chat_bp,
    "asteroids": asteroids_bp,
    "eclss": eclss_bp,
}


def register_modules(app) -> None:
    for blueprint in INTERNAL_BLUEPRINTS.values():
        app.register_blueprint(blueprint)