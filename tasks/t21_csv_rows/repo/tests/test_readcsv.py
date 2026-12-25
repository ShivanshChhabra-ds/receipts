from readcsv import read_rows


def test_reads(tmp_path):
    p = tmp_path / 'd.csv'
    p.write_text('city,pop\nPune,7000000\n\nKochi,abc\n')
    assert read_rows(p) == [{'city': 'Pune', 'pop': 7000000}, {'city': 'Kochi', 'pop': 'abc'}]


def test_header_only(tmp_path):
    p = tmp_path / 'e.csv'
    p.write_text('a,b\n')
    assert read_rows(p) == []
