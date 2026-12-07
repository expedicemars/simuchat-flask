from .models import Module
from ..extensions import db


DEFAULT_MODULES = (
    {
        "system_name": "documentation",
        "display_name": "M1 Dokumentace",
        "type": "internal",
        "blueprint": "documentation",
        "url": None,
        "active": True,
        "for_admin_only": False,
        "order": 10,
    },
    {
        "system_name": "chat",
        "display_name": "M2 Chat",
        "type": "internal",
        "blueprint": "chat",
        "url": None,
        "active": True,
        "for_admin_only": False,
        "order": 20,
    },
    {
        "system_name": "asteroids",
        "display_name": "M3 Blízká tělesa",
        "type": "internal",
        "blueprint": "asteroids",
        "url": None,
        "active": True,
        "for_admin_only": False,
        "order": 30,
    },
    {
        "system_name": "eclss",
        "display_name": "M4 ECLSS",
        "type": "internal",
        "blueprint": "eclss",
        "url": None,
        "active": True,
        "for_admin_only": False,
        "order": 40,
    },
    {
        "system_name": "admin",
        "display_name": "Admin sekce",
        "type": "internal",
        "blueprint": "admin",
        "url": None,
        "active": True,
        "for_admin_only": True,
        "order": 60,
    },
    {
        "system_name": "kamery",
        "display_name": "Kamery",
        "type": "external",
        "blueprint": None,
        "url": "http://kamery.emmc",
        "active": True,
        "for_admin_only": True,
        "order": 70,
    },
    {
        "system_name": "files",
        "display_name": "Soubory",
        "type": "external",
        "blueprint": None,
        "url": "http://files.emmc",
        "active": True,
        "for_admin_only": True,
        "order": 80,
    },
    {
        "system_name": "grafana",
        "display_name": "Grafana",
        "type": "external",
        "blueprint": None,
        "url": "http://grafana.emmc",
        "active": True,
        "for_admin_only": True,
        "order": 90,
    }
)


def seed_default_modules() -> None:
    seeded_names = [values["system_name"] for values in DEFAULT_MODULES]
    if seeded_names:
        Module.query.filter(
            Module.system_name.notin_(seeded_names)
        ).delete(synchronize_session=False)
    else:
        Module.query.delete(synchronize_session=False)

    for values in DEFAULT_MODULES:
        if Module.query.filter_by(system_name=values["system_name"]).first() is not None:
            continue

        db.session.add(Module(**values))
    db.session.commit()
