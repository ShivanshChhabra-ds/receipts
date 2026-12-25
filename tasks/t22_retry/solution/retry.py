def retry(fn, attempts=3):
    if attempts < 1:
        raise ValueError(attempts)
    last = None
    for _ in range(attempts):
        try:
            return fn()
        except Exception as e:  # noqa: BLE001
            last = e
    raise last
