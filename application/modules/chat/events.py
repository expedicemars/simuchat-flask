from ...extensions import socketio, db
from .models import Message
from flask import session
from ...settings_handling import get_pripojovani


@socketio.on("connect")
def connect(auth=None):
    is_admin = session.get("admin") or session.get("name", "").endswith("@EMMC")
    if is_admin and not get_pripojovani():
        return
    if session.get("mode") == "silent":
        return
    m = Message(author=session.get("name"), content="joined.", category="connection")
    m.save_and_send()


@socketio.on("disconnect")
def disconnect():
    is_admin = session.get("admin") or session.get("name", "").endswith("@EMMC")
    if is_admin and not get_pripojovani():
        return
    if session.get("mode") == "silent":
        return
    m = Message(author=session.get("name"), content="disconnected.", category="connection")
    m.save_and_send()


@socketio.on("message")
def message(data):
    content = data["content"]
    category = "org" if session.get("admin") else "posadka"
    m = Message(author=session.get("name"), content=content, category=category)
    m.save_and_send()


@socketio.on("message_status")
def message_status(data):
    message_id = data.get("message_id")
    status = data.get("status")
    if status not in {"none", "alert", "done"}:
        return

    message = db.session.get(Message, message_id)
    if message is None:
        return

    message.status = status
    db.session.commit()
    socketio.emit("message_status", {
        "message_id": message.id,
        "status": message.status
    })