from . import chat_bp
from flask import render_template, request, redirect, url_for, session
from ...settings_handling import get_jmena_posadky_for_user, get_prodleva
from .models import Message


@chat_bp.route("/join", methods=["GET", "POST"])
def index():
    if session.get("admin"):
        return redirect(url_for("chat.chat"))

    if request.method == "GET":
        return render_template("chat/join.html", jmena_posadky = get_jmena_posadky_for_user())
    else:
        if name := request.form.get("name"):
            session["name"] = f"{name}@posadka"
            return redirect(url_for("chat.chat"))
        return redirect(url_for("chat.index"))


@chat_bp.route("/")
def chat():
    if session.get("admin") and not session.get("name"):
        session["name"] = "Admin@EMMC"
    if not session.get("name"):
        return redirect(url_for("chat.index"))
    return render_template("chat/chat.html", name = session.get("name"), messages = Message.get_history_on_join(), prodleva = get_prodleva(), is_admin = session.get("admin"))

