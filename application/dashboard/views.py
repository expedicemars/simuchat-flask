from flask import render_template, url_for

from . import dashboard_bp
from ..modules import MODULES


@dashboard_bp.route("/")
def index():
    return render_template("dashboard/index.html")


@dashboard_bp.route("/modules")
def get_modules():
    modules = [
        {
            "name": module["name"],
            "url": url_for(module["endpoint"])
        }
        for module in MODULES
    ]
    return modules