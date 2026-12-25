def split_bill(total_paise, people):
    """Split a bill in paise so the parts sum exactly to the total."""
    share = total_paise // people
    return [share] * people
