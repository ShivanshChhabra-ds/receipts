def maximum(xs):
    xs = list(xs)
    if not xs:
        raise ValueError('maximum() of empty sequence')
    best = xs[0]
    for x in xs[1:]:
        if x > best:
            best = x
    return best
