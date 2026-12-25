from close import same_price


def test_float_noise():
    assert same_price(0.1 + 0.2, 0.3)


def test_real_difference():
    assert not same_price(10.00, 10.01)


def test_equal():
    assert same_price(5.5, 5.5)
