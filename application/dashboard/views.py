from datetime import datetime
from flask import render_template, session, url_for
from ..simulation_time import get_simulation_start_time

from . import dashboard_bp
from ..modules import INTERNAL_BLUEPRINT_ENDPOINTS
from ..modules.models import Module
from ..settings_handling import get_alarm_state


@dashboard_bp.route("/")
def index():
    return render_template(
        "dashboard/index.html",
        is_admin=bool(session.get("admin"))
    )


@dashboard_bp.route("/modules")
def get_modules():
    query = Module.query.filter_by(active=True)
    if not session.get("admin"):
        query = query.filter_by(for_admin_only=False)

    modules = query.order_by(Module.order, Module.id).all()
    return [
        {
            "id": module.id,
            "system_name": module.system_name,
            "display_name": module.display_name,
            "url": (
                url_for(INTERNAL_BLUEPRINT_ENDPOINTS[module.blueprint])
                if module.type == "internal"
                else module.url
            ),
            "for_admin_only": module.for_admin_only,
        }
        for module in modules
    ]


@dashboard_bp.route("/dashboard/simulation-time")
def get_simulation_time():
    return {
        "start_time": get_simulation_start_time(),
        "server_time": datetime.now().isoformat()
    }


@dashboard_bp.route("/dashboard/alarm")
def get_dashboard_alarm():
    return get_alarm_state()
