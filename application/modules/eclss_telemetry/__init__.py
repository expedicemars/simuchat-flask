from flask import Blueprint

eclss_bp = Blueprint(
    "eclss",
    __name__,
    url_prefix="/eclss",
    template_folder="templates",
    static_folder="static"
)

from . import views