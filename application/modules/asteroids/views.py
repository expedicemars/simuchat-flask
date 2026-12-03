from . import asteroids_bp
from flask import render_template


@asteroids_bp.route("/")
def index():
    return render_template("asteroids/index.html")