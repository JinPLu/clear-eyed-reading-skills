import sys

import yaml

DEFAULTS = {"fusion": {"enabled": True, "views": 3}}


def load_config(path):
    with open(path) as f:
        user = yaml.safe_load(f)
    cfg = dict(DEFAULTS)
    for key, value in user.items():
        if key == "fusion_enabled":
            print(f"warning: unknown key '{key}' ignored", file=sys.stderr)
            continue
        cfg[key] = value
    return cfg
