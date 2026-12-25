from clean import norm


def report(rows):
    """rows: (city, amount). Group by city and sum, ignoring case and spacing."""
    out = {}
    for city, amount in rows:
        out[norm(city)] = out.get(norm(city), 0) + amount
    return out
