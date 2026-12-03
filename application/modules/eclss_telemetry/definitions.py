PARAMETERS = {
    "pogo": {
        "label": "POGO SS.",
        "unit": "",
        "initial": True,
        "range": [True],
        "fluctuation": 0,
    },
    "temperature": {
        "label": "Cabin temperature",
        "unit": "°C",
        "initial": 20.0,
        "range": [19, 21],
        "fluctuation": 0.1,
        "precision": 2,
    },
}


FAILURES = {
    "pogo_failure": {
        "pogo": False,
    },
    "temperature_failure": {
        "temperature": 17,
    },
}


COMMANDS = {
    "repogo:true": {
        "pogo": True,
    },
    "repogo:false": {
        "pogo": False,
    },
    "tempres": {
        "temperature": 20,
    },
    "tempfail": {
        "temperature": 17,
    },
}