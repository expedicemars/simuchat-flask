from .chat import chat_bp
from .documentation import documentation_bp


MODULES = [
    {
        "name": "Chat",
        "blueprint": chat_bp,
        "url": "http://localhost:8000/chat"
    },
    {
        "name": "Dokumentace",
        "blueprint": documentation_bp,
        "url": "http://localhost:8000/documentation"
    },
    {
        "name": "Telemetrie",
        "url": "http://localhost:8888/asteroids"
    },
    {
        "name": "piipovostranky",
        "url": "https://www.piipovostranky.cz/"
    }
]


def register_modules(app):
    for module in MODULES:
        if "blueprint" in module: # když to vede na externí odkaz
            app.register_blueprint(module["blueprint"])