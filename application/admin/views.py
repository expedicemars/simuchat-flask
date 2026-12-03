from . import admin_bp
from flask import render_template, request, redirect, url_for, session, send_file
from ..settings_handling import (
    get_jmena_posadky_for_admin,
    set_jmena_posadky_from_admin,
    get_datetime_zacatku,
    set_datetime_zacatku,
    get_pripojovani,
    toggle_pripojovani,
    get_port,
    set_port,
    get_prodleva,
    set_prodleva,
    get_last_n,
    set_last_n,
    get_documentation_html,
    set_documentation_html,
)
from ..modules.chat.models import Message
from datetime import datetime
import getmac
from ..modules.chat.helpers import get_ip
from ..modules.eclss_telemetry.models import EclssEvent


@admin_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("admin/login.html")
    else:
        if request.form.get("heslo") == "hroch314":
            session["admin"] = True
            return redirect(url_for("admin.admin"))
        else:
            return redirect(url_for("admin.login"))
        

@admin_bp.route("/", methods=["GET", "POST"])
def admin():
    if request.method == "GET":
        if not session.get("admin"):
            return redirect(url_for("admin.login"))
        else:
            session.clear()
            session["admin"] = True
            return render_template(
                "admin/admin.html", 
                jmena_posadky = get_jmena_posadky_for_admin(), 
                datetime_zacatku = get_datetime_zacatku(), 
                pripojovani_sloveso = "zobrazuje" if get_pripojovani() else "nezobrazuje",
                pripojovani_button = "Nezobrazovat" if get_pripojovani() else "Zobrazovat",
                local_ip = f"{get_ip()}:{get_port()}",
                mac_adress = getmac.get_mac_address(),
                port = get_port(), 
                prodleva = get_prodleva(),
                last_n = get_last_n(),
                documentation_html = get_documentation_html(),
                event_count = EclssEvent.query.count()
            )
    else:
        if request.form.get("save_names"):
            set_jmena_posadky_from_admin(request.form.get("jmena_posadky"))
            return redirect(url_for("admin.admin"))

        elif request.form.get("save_documentation"):
            set_documentation_html(request.form.get("documentation_html", ""))
            return redirect(url_for("admin.admin"))

        elif mode := request.form.get("connect_admin"):
            name = request.form.get("admin_name")
            if name == "":
                return redirect(url_for("admin.admin"))
            else:
                name = name + "@EMMC"
                if mode == "silent":
                    session["mode"] = "silent"
                session["name"] = name
                return redirect(url_for("chat.chat"))
        
        elif request.form.get("datum_btn"):
            set_datetime_zacatku(request_form=request.form.to_dict())
            return redirect(url_for("admin.admin"))
        
        elif request.form.get("admin_connect_visible"):
            toggle_pripojovani()
            return redirect(url_for("admin.admin"))
        
        elif request.form.get("port_btn"):
            set_port(int(request.form.get("port")))
            return redirect(url_for("admin.admin"))
        
        elif request.form.get("prodleva_btn"):
            set_prodleva(int(request.form.get("prodleva")))
            return redirect(url_for("admin.admin"))
        
        elif request.form.get("last_n_btn"):
            set_last_n(int(request.form.get("last_n")))
            return redirect(url_for("admin.admin"))
        
        elif request.form.get("export"):
            bytes = Message.export_messages()
            filename = f"messages_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            return send_file(bytes, as_attachment=True, download_name=filename, mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

        elif request.form.get("delete_all"):
            Message.delete_all()
            return redirect(url_for("admin.admin"))