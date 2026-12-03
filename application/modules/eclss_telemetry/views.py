from . import eclss_bp
from flask import render_template, request
from .definitions import COMMANDS
from .models import EclssEvent
from ...extensions import db
from .simulation import get_fe_state
from ...simulation_time import get_simulation_time_seconds


@eclss_bp.route("/")
def index():
    return render_template("eclss/index.html")


@eclss_bp.route("/state")
def state():
    t = get_simulation_time_seconds()

    return {
        "parameters": get_fe_state(t)
    }


@eclss_bp.route("/command", methods=["POST"])
def command():
    command = request.form.get("command", "").strip().lower()

    if command not in COMMANDS:
        return {
            "success": False,
            "message": f"NEZNÁMÝ PŘÍKAZ: {command}"
        }, 400

    t = get_simulation_time_seconds()

    event = EclssEvent(
        time=t,
        category="command",
        change=COMMANDS[command],
        command=command
    )

    db.session.add(event)
    db.session.commit()

    return {
        "success": True,
        "message": f"PŘÍKAZ PŘIJAT: {command}"
    }