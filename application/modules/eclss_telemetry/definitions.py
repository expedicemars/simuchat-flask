PARAMETERS = {
    "pogo": {
        "label": "POGO SS.",
        "unit": "",
        "initial": True,
        "range": [True],
        "fluctuation": 0,
    },
}


FAILURES = {
    "pogo_failure": {
        "pogo": False,
    },
}


COMMANDS = {
    "repogo:true": {
        "pogo": True,
    },
    "repogo:false": {
        "pogo": False,
    },
}