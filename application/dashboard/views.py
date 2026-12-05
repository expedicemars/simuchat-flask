from datetime import datetime
from flask import render_template, url_for
from ..simulation_time import get_simulation_start_time

from . import dashboard_bp
from ..modules import MODULES
from ..settings_handling import get_alarm_state


@dashboard_bp.route("/")
def index():
    return render_template("dashboard/index.html")


@dashboard_bp.route("/modules")
def get_modules():
    modules = [
        {
            "name": module["name"],
            "url": (
                url_for(f"{module['blueprint'].name}.index")
                if "blueprint" in module
                else module["url"]
            )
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


@dashboard_bp.route("/dashboard/alarm")
def get_dashboard_alarm():
    return get_alarm_state()
