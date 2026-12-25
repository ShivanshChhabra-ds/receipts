import csv


def _conv(v):
    s = v.strip()
    return int(s) if s.lstrip('-').isdigit() else s


def read_rows(path):
    with open(path, newline='') as f:
        return [{k: _conv(v) for k, v in row.items()}
                for row in csv.DictReader(f) if any(x.strip() for x in row.values())]
