def flatten(obj, sep='.'):
    out = {}
    for k, v in obj.items():
        if isinstance(v, dict):
            for k2, v2 in flatten(v, sep).items():
                out[f'{k}{sep}{k2}'] = v2
        else:
            out[k] = v
    return out
