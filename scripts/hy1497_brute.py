"""Brute-force key and text sets for finite synthetic puzzles."""
from functools import cache
from itertools import permutations, product

from hy1497_packets import decrypt, legal_row

@cache
def banks(n, readers):
    return [[row for row in permutations(range(n)) if legal_row(row, x, readers, n)]
            for x in range(len(readers))]


def signature(q, moves):
    return tuple(q), tuple(map(tuple, moves))


def brute(case):
    observed = {}
    unused = sorted(set(range(case.n)) - set(case.names.values()))
    slots = sorted(set(range(case.n)) - set(case.names))
    legal = banks(case.n, tuple(case.readers))
    moves = [legal[x] if x not in case.moves else [case.moves[x]] for x in range(case.a)]
    for rest in permutations(unused):
        mapping = case.names | dict(zip(slots, rest, strict=True))
        q = [mapping[i] for i in range(case.n)]
        if any(q[case.readers[crib[0]]] != line[0]
               for crib, line in zip(case.crib, case.ciphertext, strict=True)):
            continue
        for rows in product(*moves):
            text = decrypt(case.ciphertext, q, rows, case.readers, case.crib)
            if text is not None:
                observed[signature(q, rows)] = tuple(map(tuple, text))
    return observed
