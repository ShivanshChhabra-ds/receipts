from cli_tool import main


def test_sum():
    assert main(['1', '2', '3']) == 6


def test_scale():
    assert main(['2', '3', '--scale', '4']) == 20


def test_float_scale():
    assert main(['10', '--scale', '0.5']) == 5
