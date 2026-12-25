import json
from datetime import date


def _enc(o):
    if isinstance(o, (set, frozenset)):
        return sorted(o)
    if isinstance(o, date):
        return o.isoformat()
    raise TypeError(o)


def save(path, cfg):
    path.write_text(json.dumps(cfg, default=_enc))


def load(path):
    return json.loads(path.read_text())
