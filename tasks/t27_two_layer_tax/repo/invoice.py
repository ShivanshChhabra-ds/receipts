from tax import rate_for


def invoice_total(lines):
    """lines: list of (kind, paise). Tax is added per line and rounded to whole paise."""
    return sum(amount + round(amount * rate_for(kind)) for kind, amount in lines)
