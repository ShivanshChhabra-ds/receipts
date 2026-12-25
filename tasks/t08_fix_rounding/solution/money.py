def split_bill(total_paise, people):
    """Split a bill in paise so the parts sum exactly to the total."""
    share, rest = divmod(total_paise, people)
    return [share + (1 if i < rest else 0) for i in range(people)]
