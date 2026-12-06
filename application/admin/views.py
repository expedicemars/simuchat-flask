from bisect import bisect_left, insort
from datetime import datetime, timedelta
from io import BytesIO
import json
import math
import random

from flask import (
    flash,
    get_flashed_messages,
    jsonify,
    redirect,
    render_template,
    request,
    send_file,
    session,
    url_for,
)
from . import admin_bp
from ..settings_handling import (
    get_settings,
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
    get_alarm_state,
    set_alarm_state,
)
from ..modules.chat.models import Message
import getmac
from ..modules.chat.helpers import get_ip
from ..modules.eclss_telemetry.models import EclssEvent
from ..extensions import db, socketio
from ..dashboard.events import get_dashboard_statuses
from ..modules.eclss_telemetry.definitions import COMMANDS, FAILURES, PARAMETERS
from ..simulation_time import get_simulation_time_seconds
from openpyxl import Workbook

MAX_GENERATED_FAILURES = 5000


def _create_export_workbook() -> BytesIO:
    workbook = Workbook()

    messages_sheet = workbook.active
    messages_sheet.title = "Zprávy"
    messages_sheet.append(["id", "category", "datetime", "author", "content", "status"])
    for message in Message.get_all():
        messages_sheet.append([
            message.id,
            message.category,
            message.datetime,
            message.author,
            message.content,
            message.status,
        ])

    eclss_sheet = workbook.create_sheet("ECLSS")
    eclss_sheet.append([
        "id",
        "simulation_time_seconds",
        "category",
        "change",
        "command",
    ])
    events = EclssEvent.query.order_by(EclssEvent.time, EclssEvent.id).all()
    for event in events:
        eclss_sheet.append([
            event.id,
            event.time,
            event.category,
            json.dumps(event.change, ensure_ascii=False),
            event.command,
        ])

    settings_sheet = workbook.create_sheet("Settings")
    settings_sheet.append(["setting", "value"])
    for key, value in get_settings().items():
        settings_sheet.append([
            key,
            json.dumps(value, ensure_ascii=False),
        ])

    xlsx_stream = BytesIO()
    workbook.save(xlsx_stream)
    xlsx_stream.seek(0)
    return xlsx_stream


def _parse_local_datetime(value: str, label: str) -> datetime:
    if not value:
        raise ValueError(f"Vyplňte {label}.")

    try:
        parsed = datetime.fromisoformat(value)
    except ValueError as error:
        raise ValueError(f"Zadejte platný údaj pro {label}.") from error

    if parsed.tzinfo is not None:
        raise ValueError(f"{label.capitalize()} musí být v místním čase bez časové zóny.")
    return parsed


def _eclss_event_summary(event: EclssEvent) -> str:
    return str(event.change)


def _get_eclss_command_reference() -> list[dict[str, str | list[str]]]:
    reference = []
    for command, changes in COMMANDS.items():
        effects = []
        for parameter_id, value in changes.items():
            definition = PARAMETERS[parameter_id]
            if isinstance(value, bool):
                formatted_value = str(value).upper()
            elif isinstance(value, (int, float)):
                formatted_value = f"{value:g}"
            else:
                formatted_value = str(value)

            unit = f" {definition['unit']}" if definition["unit"] else ""
            effects.append(
                f"{definition['label']}: {formatted_value}{unit}"
            )
        reference.append({
            "command": command,
            "effects": effects,
        })
    return reference


def _get_future_eclss_events() -> list[dict[str, str | int]]:
    current_time = get_simulation_time_seconds()
    simulation_start = get_datetime_zacatku()
    categories = {
        "scheduled": "Generovaná",
        "manual": "Ručně založená",
        "command": "Příkaz ECLSS",
    }

    events = (
        EclssEvent.query
        .filter(EclssEvent.time > current_time)
        .order_by(EclssEvent.time, EclssEvent.id)
        .all()
    )
    return [
        {
            "id": event.id,
            "time": (simulation_start + timedelta(seconds=event.time)).strftime("%d.%m.%Y %H:%M"),
            "category": categories.get(event.category, event.category),
            "summary": _eclss_event_summary(event),
        }
        for event in events
    ]


@admin_bp.route("/eclss/generate", methods=["POST"])
def generate_eclss_failures():
    if not session.get("admin"):
        return redirect(url_for("admin.login"))

    try:
        start = _parse_local_datetime(request.form.get("start", ""), "začátek")
        end = _parse_local_datetime(request.form.get("end", ""), "konec")
        frequency = float(request.form.get("frequency", ""))
        cooldown_minutes = float(request.form.get("cooldown", ""))
        failure_types = list(dict.fromkeys(request.form.getlist("failure_types")))

        if start >= end:
            raise ValueError("Konec intervalu musí být po jeho začátku.")
        if not math.isfinite(frequency) or frequency < 0.01:
            raise ValueError("Frekvence musí být alespoň 0,01 poruchy za hodinu.")
        if not math.isfinite(cooldown_minutes) or cooldown_minutes < 0:
            raise ValueError("Cooldown musí být nezáporný počet minut.")
        if cooldown_minutes > 525600:
            raise ValueError("Cooldown nesmí být delší než jeden rok.")
        if not failure_types or any(failure not in FAILURES for failure in failure_types):
            raise ValueError("Vyberte alespoň jeden platný typ poruchy.")

        simulation_start = get_datetime_zacatku()
        start_seconds = (start - simulation_start).total_seconds()
        end_seconds = (end - simulation_start).total_seconds()
        cooldown_seconds = cooldown_minutes * 60
        failure_changes = list(FAILURES.values())
        existing_events = (
            EclssEvent.query
            .filter(
                EclssEvent.time >= start_seconds - cooldown_seconds,
                EclssEvent.time <= end_seconds + cooldown_seconds,
            )
            .all()
        )
        occupied_times = sorted(
            event.time for event in existing_events
            if event.change in failure_changes
        )

        generator = random.Random()
        cursor = start_seconds
        generated_events = []
        while True:
            candidate = cursor + generator.expovariate(frequency / 3600)
            if candidate >= end_seconds:
                break

            if cooldown_seconds:
                position = bisect_left(occupied_times, candidate)
                previous = occupied_times[position - 1] if position else None
                following = occupied_times[position] if position < len(occupied_times) else None
                blocker = (
                    previous if previous is not None
                    and candidate - previous < cooldown_seconds
                    else following if following is not None
                    and following - candidate < cooldown_seconds
                    else None
                )
                if blocker is not None:
                    cursor = max(candidate, blocker + cooldown_seconds)
                    continue

            if len(generated_events) >= MAX_GENERATED_FAILURES:
                raise ValueError(
                    f"Interval by vytvořil více než {MAX_GENERATED_FAILURES} poruch."
                )

            failure_type = generator.choice(failure_types)
            generated_events.append(EclssEvent(
                time=candidate,
                category="scheduled",
                change=dict(FAILURES[failure_type])
            ))
            insort(occupied_times, candidate)
            cursor = candidate
    except ValueError as error:
        flash(str(error), "error")
        return redirect(url_for("admin.admin"))

    db.session.add_all(generated_events)
    db.session.commit()
    flash(f"Vygenerováno {len(generated_events)} poruch.", "success")
    return redirect(url_for("admin.admin"))


@admin_bp.route("/eclss/manual", methods=["POST"])
def create_manual_eclss_failure():
    if not session.get("admin"):
        return redirect(url_for("admin.login"))

    failure_type = request.form.get("failure_type", "")
    try:
        if failure_type not in FAILURES:
            raise ValueError("Vyberte platný typ poruchy.")
        occurrence = _parse_local_datetime(
            request.form.get("occurrence", ""),
            "čas poruchy"
        )
        occurrence_seconds = (
            occurrence - get_datetime_zacatku()
        ).total_seconds()
        if occurrence_seconds <= get_simulation_time_seconds():
            raise ValueError("Čas poruchy musí být v budoucnosti.")
    except ValueError as error:
        flash(str(error), "error")
        return redirect(url_for("admin.admin"))

    db.session.add(EclssEvent(
        time=occurrence_seconds,
        category="manual",
        change=dict(FAILURES[failure_type])
    ))
    db.session.commit()
    flash(
        f"Naplánována porucha: {FAILURES[failure_type]}.",
        "success"
    )
    return redirect(url_for("admin.admin"))


@admin_bp.route("/eclss/events/<int:event_id>/delete", methods=["POST"])
def delete_future_eclss_event(event_id: int):
    if not session.get("admin"):
        return redirect(url_for("admin.login"))

    event = EclssEvent.query.filter(
        EclssEvent.id == event_id,
        EclssEvent.time > get_simulation_time_seconds()
    ).one_or_none()
    if event is None:
        flash("Událost už proběhla nebo neexistuje.", "error")
        return redirect(url_for("admin.admin"))

    db.session.delete(event)
    db.session.commit()
    flash("Budoucí událost byla smazána.", "success")
    return redirect(url_for("admin.admin"))


@admin_bp.route("/eclss/events/delete-future", methods=["POST"])
def delete_all_future_eclss_events():
    if not session.get("admin"):
        return redirect(url_for("admin.login"))

    deleted_count = EclssEvent.query.filter(
        EclssEvent.time > get_simulation_time_seconds()
    ).delete(synchronize_session=False)
    db.session.commit()
    flash(f"Smazáno budoucích událostí: {deleted_count}.", "success")
    return redirect(url_for("admin.admin"))


@admin_bp.route("/eclss/reset", methods=["POST"])
def reset_eclss_nominal():
    if not session.get("admin"):
        return redirect(url_for("admin.login"))

    nominal_values = {
        key: parameter["initial"]
        for key, parameter in PARAMETERS.items()
    }
    db.session.add(EclssEvent(
        time=get_simulation_time_seconds(),
        category="manual",
        change=nominal_values
    ))
    db.session.commit()
    flash("Všechny hodnoty ECLSS byly obnoveny na nominální.", "success")
    return redirect(url_for("admin.admin"))


@admin_bp.route("/dashboard-status", methods=["POST"])
def dashboard_status():
    if not session.get("admin"):
        return jsonify({"error": "Přihlášení do Adminu je vyžadováno."}), 403
    return jsonify({"sessions": get_dashboard_statuses()})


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
            flash_messages = get_flashed_messages(with_categories=True)
            session.clear()
            session["admin"] = True
            eclss_now = datetime.now().replace(second=0, microsecond=0)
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
                alarm_state = get_alarm_state(),
                failure_options = [
                    {"key": key, "change": str(change)}
                    for key, change in FAILURES.items()
                ],
                eclss_command_reference = _get_eclss_command_reference(),
                eclss_generation_start = (eclss_now + timedelta(minutes=5)).strftime("%Y-%m-%dT%H:%M"),
                eclss_generation_end = (eclss_now + timedelta(days=1)).strftime("%Y-%m-%dT%H:%M"),
                eclss_manual_occurrence = (eclss_now + timedelta(minutes=5)).strftime("%Y-%m-%dT%H:%M"),
                future_eclss_events = _get_future_eclss_events(),
                event_count = EclssEvent.query.count(),
                flash_messages = flash_messages
            )
    else:
        if request.form.get("start_alarm") is not None:
            if not session.get("admin"):
                return redirect(url_for("admin.login"))
            message = request.form.get("alarm_message", "").strip()
            if not message:
                flash("Sdělení poplachu nesmí být prázdné.", "error")
            else:
                alarm_state = set_alarm_state(True, message)
                socketio.emit("alarm_state", alarm_state, namespace="/dashboard")
                flash("Poplach byl spuštěn.", "success")
            return redirect(url_for("admin.admin"))

        elif request.form.get("stop_alarm") is not None:
            if not session.get("admin"):
                return redirect(url_for("admin.login"))
            alarm_state = set_alarm_state(False)
            socketio.emit("alarm_state", alarm_state, namespace="/dashboard")
            flash("Poplach byl ukončen.", "success")
            return redirect(url_for("admin.admin"))

        elif request.form.get("save_names"):
            set_jmena_posadky_from_admin(request.form.get("jmena_posadky"))
            flash("Členové posádky byli uloženi.", "success")
            return redirect(url_for("admin.admin"))

        elif request.form.get("save_documentation"):
            set_documentation_html(request.form.get("documentation_html", ""))
            flash("Dokumentace byla uložena.", "success")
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
            flash("Čas začátku simulace byl uložen.", "success")
            return redirect(url_for("admin.admin"))
        
        elif request.form.get("admin_connect_visible"):
            toggle_pripojovani()
            flash("Nastavení oznamování připojení bylo uloženo.", "success")
            return redirect(url_for("admin.admin"))
        
        elif request.form.get("port_btn"):
            set_port(int(request.form.get("port")))
            flash("Port serveru byl uložen.", "success")
            return redirect(url_for("admin.admin"))
        
        elif request.form.get("prodleva_btn"):
            set_prodleva(int(request.form.get("prodleva")))
            flash("Prodleva upozornění byla uložena.", "success")
            return redirect(url_for("admin.admin"))
        
        elif request.form.get("last_n_btn"):
            set_last_n(int(request.form.get("last_n")))
            flash("Počet načítaných zpráv byl uložen.", "success")
            return redirect(url_for("admin.admin"))
        
        elif request.form.get("export"):
            if not session.get("admin"):
                return redirect(url_for("admin.login"))
            export_file = _create_export_workbook()
            filename = f"emmc_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            return send_file(
                export_file,
                as_attachment=True,
                download_name=filename,
                mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )

        elif request.form.get("delete_all"):
            Message.delete_all()
            flash("Všechny zprávy byly smazány.", "success")
            return redirect(url_for("admin.admin"))