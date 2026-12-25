def calculate_total(items):
    total = 0
    for item in items:
        total += item.price
    return total

def shipping_cost(items):
    return 3 + 2 * len(items)