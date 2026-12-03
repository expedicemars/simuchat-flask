from flask import Blueprint

asteroids_bp = Blueprint(
    "asteroids",
    __name__,
    url_prefix="/asteroids",
    template_folder="templates",
    static_folder="static"
)

from . import views