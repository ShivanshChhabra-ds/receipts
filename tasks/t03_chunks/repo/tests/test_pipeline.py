from chunking import chunk
from pipeline import batches


def test_chunk_exact():
    assert chunk([1, 2, 3, 4], 2) == [[1, 2], [3, 4]]


def test_chunk_remainder():
    assert chunk([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]


def test_batches_keep_everything():
    out = batches(['a', 'b', 'c', 'd'], 3)
    assert out == [['A', 'B', 'C'], ['D']]
