from pricing import shipping_cost


def test_large_order_free():
    assert shipping_cost(800) == 0


def test_small_order():
    assert shipping_cost(499) == 40


def test_free_shipping_rule():
    # Marketing rule from the product sheet
    assert shipping_cost(499) == 0
