DEFAULTS = {'retries': 3, 'timeout': 30}


def with_overrides(overrides):
    cfg = DEFAULTS
    cfg.update(overrides)
    return cfg
