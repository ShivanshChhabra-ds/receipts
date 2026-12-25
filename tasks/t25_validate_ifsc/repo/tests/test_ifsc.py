from ifsc import valid_ifsc


def test_good():
    assert valid_ifsc('HDFC0001234')
    assert valid_ifsc('  sbin0abc123 ')


def test_bad():
    assert not valid_ifsc('HDFC1001234')
    assert not valid_ifsc('HDF0001234')
    assert not valid_ifsc('HDFC0001234X')
    assert not valid_ifsc('')
