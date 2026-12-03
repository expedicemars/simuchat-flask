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
    "purge_sequence": {
        "label": "Purge sequence",
        "unit": "",
        "initial": False,
        "range": [False],
        "fluctuation": 0,
    },
    "lh2_psia": {
        "label": "LH2 pressure",
        "unit": "psia",
        "initial": 40,
        "range": [28, 60],
        "fluctuation": 10,
        "precision": 2,
    },
    "lpot_rpm": {
        "label": "LPOT speed",
        "unit": "rpm",
        "initial": 5150,
        "range": [5150, 5150],
        "fluctuation": 0,
        "precision": 0,
    },
    "lpot_psia": {
        "label": "LPOT pressure",
        "unit": "psia",
        "initial": 394,
        "range": [100, 422],
        "fluctuation": 28,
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
    "lh2_failure": {
        "lh2_psia": 10,
    },
    "lpot_psia_failure": {
        "lpot_psia": 464,
    },
    "lpot_rpm_failure": {
        "lpot_rpm": 0,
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
    "setpsm:true": {
        "purge_sequence": True,
    },
    "setpsm:false": {
        "purge_sequence": False,
    },
    "stlh2s": {
        "lh2_psia": PARAMETERS["lh2_psia"]["initial"],
    },
    "stlh2f": {
        "lh2_psia": 10,
    },
    "stlpot": {
        "lpot_rpm": PARAMETERS["lpot_rpm"]["initial"],
        "lpot_psia": PARAMETERS["lpot_psia"]["initial"],
    },
    "stlpotf": {
        "lpot_rpm": 0,
        "lpot_psia": 464,
    },
}