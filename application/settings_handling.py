from .paths import settings_path, settings_example_path
import json
from datetime import datetime


def ensure_settings() -> None:
    if not settings_path().exists():
        with open(settings_example_path()) as file:
            settings = file.read()
        with open(settings_path(), "w") as file:
            file.write(settings)
    else:
        # add missing keys from example
        with open(settings_example_path()) as file:
            example_settings = json.load(file)
        with open(settings_path()) as file:
            current_settings = json.load(file)
        updated = False
        for key, value in example_settings.items():
            if key not in current_settings:
                current_settings[key] = value
                updated = True
        if updated:
            with open(settings_path(), "w") as file:
                file.write(json.dumps(current_settings, indent=4))


def get_settings() -> dict:
    with open(settings_path()) as file:
        return json.load(file)
    
    
def set_settings(settings: dict) -> None:
    with open(settings_path(), "w") as file:
        file.write(json.dumps(settings, indent=4))
        
        
def get_jmena_posadky_for_admin() -> str:
    settings = get_settings()
    return "\n".join(settings["jmena_posadky"])
    

def get_jmena_posadky_for_user() ->list[str]:
    settings = get_settings()
    return [x.strip() for x in settings["jmena_posadky"] if x.strip() != ""]


def set_jmena_posadky_from_admin(data) -> None:
    settings = get_settings()
    settings["jmena_posadky"] = [x.strip() for x in data.split("\n") if x.strip() != ""]
    set_settings(settings)
        
        
def set_datetime_zacatku(request_form: dict) -> None:
    rok = int(request_form.get("rok"))
    mesic = int(request_form.get("mesic"))
    den = int(request_form.get("den"))
    hodina = int(request_form.get("hodina"))
    minuta = int(request_form.get("minuta"))
    d = datetime(year=rok, month=mesic, day=den, hour=hodina, minute=minuta)
    settings = get_settings()
    settings["datetime_zacatku"] = d.isoformat()
    set_settings(settings=settings)


def get_datetime_zacatku() -> datetime:
    settings = get_settings()
    return datetime.fromisoformat(settings["datetime_zacatku"])


def toggle_pripojovani() -> int:
    settings = get_settings()
    settings["zobrazaovani_pripojeni_adminu"] = not settings["zobrazaovani_pripojeni_adminu"]
    set_settings(settings)
    
    
def get_pripojovani() -> bool:
    settings = get_settings()
    return settings["zobrazaovani_pripojeni_adminu"]


def get_port() -> int:
    settings = get_settings()
    return int(settings["port"])


def set_port(port: int) -> None:
    settings = get_settings()
    settings["port"] = port
    set_settings(settings)


def get_prodleva() -> int:
    settings = get_settings()
    return int(settings["prodleva"])


def set_prodleva(prodleva: int) -> None:
    settings = get_settings()
    settings["prodleva"] = prodleva
    set_settings(settings)
    
    
def get_last_n() -> int:
    settings = get_settings()
    print(settings["last_n"])
    return int(settings["last_n"])


def set_last_n(last_n: int) -> None:
    settings = get_settings()
    settings["last_n"] = last_n
    set_settings(settings)


def get_documentation_html() -> str:
    return get_settings()["documentation_html"]


def set_documentation_html(documentation_html: str) -> None:
    settings = get_settings()
    settings["documentation_html"] = documentation_html
    set_settings(settings)


def get_alarm_state() -> dict[str, bool | str]:
    settings = get_settings()
    return {
        "active": bool(settings["alarm_active"]),
        "message": settings["alarm_message"]
    }


def set_alarm_state(active: bool, message: str = "") -> dict[str, bool | str]:
    settings = get_settings()
    settings["alarm_active"] = active
    settings["alarm_message"] = message if active else ""
    set_settings(settings)
    return get_alarm_state()
