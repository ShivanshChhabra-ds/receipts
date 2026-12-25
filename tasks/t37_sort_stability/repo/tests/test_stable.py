from stable import group_sort


def test_keeps_input_order_inside_team():
    rows = [('b', 'zara'), ('a', 'omar'), ('b', 'anil'), ('a', 'ben')]
    assert group_sort(rows) == [('a', 'omar'), ('a', 'ben'), ('b', 'zara'), ('b', 'anil')]
