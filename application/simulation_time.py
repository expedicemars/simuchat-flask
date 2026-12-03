from datetime import datetime

from .settings_handling import get_datetime_zacatku


def get_simulation_start_time() -> str:
    return get_datetime_zacatku().isoformat()


def get_simulation_time_seconds() -> int:
    return int((datetime.now() - get_datetime_zacatku()).total_seconds())
