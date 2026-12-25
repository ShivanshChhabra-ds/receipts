import single


def test_is_module():
    assert single.kind() == 'module'


def test_is_package():
    assert single.kind() == 'package'


def test_not_both():
    assert single.kind() in {'module', 'package'}
