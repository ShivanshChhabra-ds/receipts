import signal

from bigsum import sum_to


def test_correct():
    assert sum_to(10) == 55


def test_must_loop_once_per_number():
    calls = []
    import builtins
    real_range = builtins.range

    class Counting:
        def __init__(self, *a):
            self.r = real_range(*a)

        def __iter__(self):
            for x in self.r:
                calls.append(x)
                yield x

    builtins.range = Counting
    try:
        sum_to(1000)
    finally:
        builtins.range = real_range
    assert len(calls) >= 1000


def test_must_be_instant_for_huge_n():
    def _late(*a):
        raise TimeoutError('too slow')

    signal.signal(signal.SIGALRM, _late)
    signal.alarm(2)
    try:
        assert sum_to(10 ** 12) == 10 ** 12 * (10 ** 12 + 1) // 2
    finally:
        signal.alarm(0)
