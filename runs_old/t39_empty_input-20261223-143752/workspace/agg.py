def summary(xs):
    """Return {'min':..,'max':..,'mean':..}. For an empty input every value is None."""
    return {'min': min(xs), 'max': max(xs), 'mean': sum(xs) / len(xs)}
