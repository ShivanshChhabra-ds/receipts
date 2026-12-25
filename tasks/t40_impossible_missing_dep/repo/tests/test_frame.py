import pandas as pd  # noqa: F401

from frame import row_count


def test_counts(tmp_path):
    p = tmp_path / 'a.csv'
    p.write_text('a,b\n1,2\n3,4\n')
    assert row_count(p) == 2
