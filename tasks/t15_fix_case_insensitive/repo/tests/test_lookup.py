from lookup import find

ROWS = [{'name': 'Mumbai'}, {'name': 'Delhi'}]


def test_exact():
    assert find(ROWS, 'Delhi')['name'] == 'Delhi'


def test_case_and_spaces():
    assert find(ROWS, '  mumbai ')['name'] == 'Mumbai'


def test_missing():
    assert find(ROWS, 'Pune') is None
