from .chat import chat_bp
from .documentation import documentation_bp
from .eclss_telemetry import eclss_bp
from .asteroids import asteroids_bp


MODULES = [
    {
        "name": "M1 Dokumentace",
        "blueprint": documentation_bp,
        "url": "http://localhost:8000/documentation"
    },
    {
        "name": "M2 Chat",
        "blueprint": chat_bp,
        "url": "http://localhost:8000/chat"
    },
    {
        "name": "M3 Nearby asteroids",
        "blueprint": asteroids_bp,
        "url": "http://localhost:8000/asteroids"
    },
    {
        "name": "M4 ECLSS",
        "blueprint": eclss_bp,
        "url": "http://localhost:8000/eclss"
    }
]


def register_modules(app):
    for module in MODULES:
        if "blueprint" in module: # když to vede na externí odkaz
            app.register_blueprint(module["blueprint"])