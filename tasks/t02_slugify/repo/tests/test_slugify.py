from text_utils import slugify


def test_basic():
    assert slugify('Hello World') == 'hello-world'


def test_punctuation_and_spaces():
    assert slugify('  Hello, World! 2026 ') == 'hello-world-2026'


def test_repeated_separators():
    assert slugify('a -- b__c') == 'a-b-c'


def test_empty():
    assert slugify('!!!') == ''
