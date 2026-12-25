from basket import add_item


def test_fresh_basket_each_call():
    assert add_item('apple') == ['apple']
    assert add_item('pear') == ['pear']


def test_given_basket_is_used():
    b = ['egg']
    assert add_item('ham', b) == ['egg', 'ham']
    assert b == ['egg', 'ham']
