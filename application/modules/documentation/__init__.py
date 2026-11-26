from flask import Blueprint

documentation_bp = Blueprint(
    "documentation",
    __name__,
    url_prefix="/documentation",
    template_folder="templates",
    static_folder="static"
)

from . import views