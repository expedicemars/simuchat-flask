from datetime import datetime
from flask import render_template
from ..simulation_time import get_simulation_start_time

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
            "url": module["url"]
        }
        for module in MODULES
    ]
    return modules


@dashboard_bp.route("/dashboard/simulation-time")
def get_simulation_time():
    return {
        "start_time": get_simulation_start_time(),
        "server_time": datetime.now().isoformat()
    }
