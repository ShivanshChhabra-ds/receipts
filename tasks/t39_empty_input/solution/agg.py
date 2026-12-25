def summary(xs):
    xs = list(xs)
    if not xs:
        return {'min': None, 'max': None, 'mean': None}
    return {'min': min(xs), 'max': max(xs), 'mean': sum(xs) / len(xs)}
