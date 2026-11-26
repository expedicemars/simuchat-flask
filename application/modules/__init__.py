from .chat import chat_bp
from .documentation import documentation_bp


MODULES = [
    {
        "name": "Chat",
        "blueprint": chat_bp,
        "endpoint": "chat.index"
    },
    {
        "name": "Dokumentace",
        "blueprint": documentation_bp,
        "endpoint": "documentation.index"
    }
]


def register_modules(app):
    for module in MODULES:
        app.register_blueprint(module["blueprint"])