from names import tidy


def test_simple():
    assert tidy('  Ada  Lovelace ') == 'Ada Lovelace'


def test_many_spaces():
    assert tidy('Ada     Lovelace') == 'Ada Lovelace'


def test_tabs_and_newlines():
    assert tidy('Ada\t\nLovelace') == 'Ada Lovelace'
