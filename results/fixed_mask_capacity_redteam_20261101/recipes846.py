"""Declared historical INPUT RECIPES only; independently expanded, no844 imports.

Dependency read after law seal72235606: committed844 PROTOCOL.md and ONLY
engine844.py lines208..220 (function header/spec/block/pair declarations).
No historical observer, consumer, IDs or algorithm body were read/reused.
"""
from itertools import product
from law846 import config


def recipes():
    # Descriptive recipe coordinates, not row ordinals or hash identities.
    specs = [(3, 2, ()), (4, 2, (1,)), (5, 3, (0,)),
             (83, 27, tuple(range(55))), (83, 30, tuple(range(52)))]
    result = []
    for n, a, f in reversed(specs):
        c = config(n, a, f, min(set(range(n)).difference(f)))
        m = len(c['order'])
        blocks = ((), (0,), (0, 0, 0), (0, 1, 0, 1),
                  tuple(range(min(3, a))), (1, 0, 1, 1))
        pairs = ((m-1, 1), (0, m-1), (0, 0))
        for pair, block in product(pairs, reversed(blocks)):
            result.append(dict(config=c, block=list(block),
                               entering=[c['order'][i] for i in pair]))
    return result
