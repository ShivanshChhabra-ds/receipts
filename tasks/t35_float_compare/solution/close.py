def same_price(a, b):
    """True if two rupee amounts agree to the paisa (two decimal places)."""
    return round(a, 2) == round(b, 2)
