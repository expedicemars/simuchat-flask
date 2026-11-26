from . import chat_bp
from .models import Message
from flask import render_template, request, redirect, url_for, session
from ...settings_handling import get_prodleva, get_last_n
from .helpers import get_simulation_start_time
from datetime import datetime
import json

@chat_bp.route("/load")
def get_last_messages():
    messages = Message.get_history_on_join()
    result = {
        "prodleva": get_prodleva(),
        "last_messages": messages,
        "has_older_messages": bool(messages) and Message.has_before(messages[0]["id"]),
        "start_time": get_simulation_start_time(),
        "server_time": datetime.now().isoformat()
    }
    return json.dumps(result)


@chat_bp.route("/load_older_messages")
def get_older_messages():
    before_id = request.args.get("before_id", type=int)
    if before_id is None:
        return {"error": "before_id is required"}, 400

    limit = get_last_n()
    messages = Message.get_before(before_id, limit + 1)
    has_older_messages = len(messages) > limit
    if has_older_messages:
        messages = messages[1:]
    return {
        "messages": Message.messages_as_dict(messages),
        "has_older_messages": has_older_messages
    }
            