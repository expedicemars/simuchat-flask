from .definitions import PARAMETERS
from .models import EclssEvent
import random

FLUCTUATION_INTERVAL = 5
SEED = "ECLSS původně vytvořila a před AI v Javě napsala Brch"


def get_be_state(t: int):
    state = {
        key: parameter["initial"]
        for key, parameter in PARAMETERS.items()
    }

    events = (
        EclssEvent.query
        .filter(EclssEvent.time <= t)
        .order_by(EclssEvent.time, EclssEvent.id)
        .all()
    )

    for event in events:
        state.update(event.change)

    for key, definition in PARAMETERS.items():
        amplitude = definition.get("fluctuation", 0)
        if amplitude > 0:
            state[key] += get_fluctuation(t, key, amplitude)

    return state


def get_fe_state(t):
    state = get_be_state(t)
    parameters = []

    for key, definition in PARAMETERS.items():
        value = state[key]
        allowed = definition["range"]

        if isinstance(value, bool):
            error = value not in allowed
            display_value = str(value).upper()
        elif isinstance(value, (int, float)):
            error = not allowed[0] <= value <= allowed[1]
            display_value = f"{value:.{definition.get('precision', 2)}f}"
        else:
            error = value not in allowed
            display_value = str(value)

        parameters.append({
            "id": key,
            "label": definition["label"],
            "value": display_value,
            "unit": definition["unit"],
            "range": " – ".join(str(v) for v in allowed),
            "error": error,
        })

    return parameters


def get_fluctuation(t, parameter_id, amplitude):
    tick = int(t // FLUCTUATION_INTERVAL)

    rng = random.Random(f"{SEED}:{parameter_id}:{tick}")

    return rng.uniform(-amplitude, amplitude)