import json


def save(path, cfg):
    path.write_text(json.dumps(cfg))


def load(path):
    return json.loads(path.read_text())
