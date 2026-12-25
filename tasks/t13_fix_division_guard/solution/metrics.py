def accuracy(correct, total):
    """Fraction correct; 0.0 when there is nothing to score."""
    if total == 0:
        return 0.0
    return correct / total
