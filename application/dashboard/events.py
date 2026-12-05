from eventlet.greenpool import GreenPool
from flask import request
from socketio.exceptions import TimeoutError as SocketIOTimeoutError

from ..extensions import socketio
from ..settings_handling import get_alarm_state

connected_dashboard_sessions: dict[str, None] = {}


@socketio.on("connect", namespace="/dashboard")
def connect_dashboard(auth=None):
    connected_dashboard_sessions[request.sid] = None
    socketio.emit(
        "alarm_state",
        get_alarm_state(),
        to=request.sid,
        namespace="/dashboard"
    )


@socketio.on("disconnect", namespace="/dashboard")
def disconnect_dashboard():
    connected_dashboard_sessions.pop(request.sid, None)


def get_dashboard_statuses() -> list[dict[str, object]]:
    session_ids = list(connected_dashboard_sessions)
    if not session_ids:
        return []

    def query_session(session_data: tuple[int, str]) -> dict[str, object]:
        session_number, session_id = session_data
        try:
            response = socketio.call(
                "dashboard_status_request",
                {},
                namespace="/dashboard",
                to=session_id,
                timeout=2
            )
        except SocketIOTimeoutError:
            response = None

        modules = response.get("modules") if isinstance(response, dict) else None
        responded = isinstance(modules, list) and all(
            isinstance(module, str) for module in modules
        )
        return {
            "session": f"Dashboard {session_number}",
            "responded": responded,
            "modules": modules if responded else []
        }

    pool = GreenPool(size=len(session_ids))
    return list(pool.imap(query_session, enumerate(session_ids, start=1)))
