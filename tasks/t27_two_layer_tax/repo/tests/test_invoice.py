from invoice import invoice_total
from tax import rate_for


def test_known_kinds():
    assert rate_for('book') == 0.0
    assert rate_for('food') == 0.05


def test_unknown_kind_is_other():
    assert rate_for('laptop') == 0.18


def test_total():
    assert invoice_total([('book', 10000), ('food', 20000)]) == 31000
    assert invoice_total([('laptop', 100000)]) == 118000
