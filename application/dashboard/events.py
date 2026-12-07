from eventlet.greenpool import GreenPool
from flask import request, session
from socketio.exceptions import TimeoutError as SocketIOTimeoutError

from ..extensions import socketio
from ..settings_handling import get_alarm_state

connected_dashboard_sessions: dict[str, bool] = {}


@socketio.on("connect", namespace="/dashboard")
def connect_dashboard(auth=None):
    connected_dashboard_sessions[request.sid] = bool(session.get("admin"))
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
    connected_sessions = list(connected_dashboard_sessions.items())
    if not connected_sessions:
        return []

    def query_session(session_data: tuple[int, tuple[str, bool]]) -> dict[str, object]:
        session_number, (session_id, is_admin) = session_data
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
            "role": "organizátor" if is_admin else "posádka",
            "responded": responded,
            "modules": modules if responded else []
        }

    pool = GreenPool(size=len(connected_sessions))
    return list(pool.imap(query_session, enumerate(connected_sessions, start=1)))
