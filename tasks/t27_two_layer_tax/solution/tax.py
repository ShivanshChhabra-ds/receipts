RATES = {'book': 0.0, 'food': 0.05, 'other': 0.18}


def rate_for(kind):
    return RATES.get(kind, RATES['other'])
