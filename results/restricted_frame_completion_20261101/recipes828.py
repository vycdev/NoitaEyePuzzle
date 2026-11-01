"""Immutable physical recipes; ranks generated from the definition only."""
from itertools import permutations
from common828 import constants
from oracle828 import unrank


def query(ident, n, enter=0, start=0, crop=(), anchor=None, names=None):
    return dict(id=ident, n=n, enter=enter, start=start, crop=list(crop), anchor=anchor,
                names=list(range(n)) if names is None else names)


def tiny():
    for n in (3, 4, 5):
        for length in range(n+1):
            for start in range(n-length+1):
                for values in permutations(range(n), length):
                    for anchor in [None]+list(range(n)):
                        ident = f'T{n}/{start}/{length}/'+','.join(map(str, values))+f'/{anchor}'
                        yield query(ident, n, start=start, crop=values, anchor=anchor)


def native():
    n = 83
    c, t = constants(n)
    specs = [(0,0,0,83,False), (1,7,0,83,False), (t-1,0,0,83,False),
             (t,0,0,83,False), (c-1,13,0,83,False), (0,0,0,0,False),
             (1,9,0,7,False), (t,0,76,7,True), (t-1,0,31,9,False),
             (c-1,0,31,9,True), (0,0,83,0,True), (1,0,0,1,True)]
    for i, (r, p, s, length, anchored) in enumerate(specs):
        physical = [(a+p) % n for a in unrank(n, r)]
        q = query(f'N{i:02}', n, p, s, physical[s:s+length], physical[-1] if anchored else None)
        q['source_rank'] = str(r)
        yield q


def pairs():
    n = 83
    _, t = constants(n)
    for i, (r, u, first_start, first_len, second_len, bad) in enumerate([
            (0,1,0,83,83,False), (t,0,0,83,83,False),
            (t-1,0,76,7,7,False), (0,1,0,83,83,True)]):
        a = unrank(n, r)
        context = (a[-1]+int(bad)) % n
        b = [(context+x) % n for x in unrank(n, u)]
        yield {'id': f'P{i}', 'frames': [
            query(f'P{i}/0', n, start=first_start, crop=a[first_start:first_start+first_len]),
            query(f'P{i}/1', n, context, crop=b[:second_len])]}


def invalid():
    yield query('I_START', 4, start=-1)
    yield query('I_OVERFLOW', 4, start=4, crop=[1])
    yield query('I_LABEL', 4, crop=[4])
    yield query('I_ENTER', 4, enter=4)
    yield query('I_REPEAT', 4, crop=[1,2,1])
    yield query('I_DOUBLE', 4, crop=[1,1])
    yield query('I_FIRST', 4, crop=[0])
    yield query('I_ANCHOR', 4, crop=[1,0,2,3], anchor=2)


def controls():
    return list(native())+list(pairs())+list(invalid())


def all_queries():
    return list(tiny())+controls()


def nochange():
    base = query('COVARIANCE', 5, start=1, crop=[0,2], anchor=3)
    translated = dict(base, enter=2, crop=[2,4], anchor=0)
    renamed = dict(base, names=[4,3,2,1,0], crop=[4,2], anchor=1)
    return base, translated, renamed
