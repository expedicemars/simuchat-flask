from flask import request

from ..extensions import socketio
from ..settings_handling import get_alarm_state


@socketio.on("connect", namespace="/dashboard")
def connect_dashboard(auth=None):
    socketio.emit(
        "alarm_state",
        get_alarm_state(),
        to=request.sid,
        namespace="/dashboard"
    )
