from app import hello
from helpers import greet, shout


def test_hello():
    assert hello() == 'Hello, Receipts!'


def test_greet():
    assert greet('Ada') == 'Hello, Ada!'


def test_shout():
    assert shout() == 'HELLO, RECEIPTS!'
