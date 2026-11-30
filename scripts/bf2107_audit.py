"""Compare the relaxation to exhaustive toy key enumeration."""
from collections import Counter
from itertools import permutations, product
from random import Random

from bf2107_runtime import check
from bf2107_search import Refuter, Tree, canonical, choices
from jc1962_toys import moves, toy_encode

TOYS = (
    (4, 3, 2, False), (4, 3, 3, False), (4, 2, 2, True),
    (5, 3, 2, False), (5, 3, 3, False), (5, 3, 4, False),
    (5, 4, 2, False), (5, 4, 3, False), (5, 4, 4, False),
    (6, 3, 2, True), (6, 3, 3, True), (6, 3, 4, True),
)


def banks(n, count, separated):
    for sites in permutations(range(1, n), count - 1):
        sites += (0,)
        if not separated or all((a + 1) % n not in sites for a in sites):
            yield sites


def exact_prefixes(n, width, count, separated, cipher, tree):
    """Enumerate every bank, move and reset with space at site zero."""
    found = set()
    enumerated = 0
    cards = range(n)
    for sites, move in product(banks(n, count, separated), moves(n, width)):
        name = dict(zip(sites, range(count)))
        for reset in permutations(cards):
            enumerated += 1
            text = []
            for row in cipher:
                deck = reset
                decoded = []
                for glyph in row:
                    a = name.get(deck.index(glyph))
                    if a is None:
                        break
                    decoded.append(a)
                    deck = deck[1:] + deck[:1]
                    if a == count - 1:
                        deck = tuple(deck[p] for p in move)
                else:
                    text.append(decoded)
                    continue
                break
            else:
                found.add(canonical(tree.gather(text), count - 1))
    return found, enumerated


def audit():
    rows = []
    for i, (n, count, width, separated) in enumerate(TOYS):
        check()
        rng = Random(210700 + i)
        space = count - 1
        sites = rng.choice(list(banks(n, count, separated)))
        reset = rng.sample(range(n), n)
        move = rng.choice(list(moves(n, width)))
        text = [[0, space] + rng.choices(range(count), k=5) for _ in range(3)]
        cipher = toy_encode(sites, reset, move, text)
        tree = Tree.build(6, 3, lambda a, b, t: cipher[a][:t + 1] == cipher[b][:t + 1])
        true = canonical(tree.gather(text), space)
        exact_by_size = {}
        scanned = 0
        for size in range(2, n):
            found, keys = exact_prefixes(n, size, count, separated, cipher, tree)
            exact_by_size[size] = {row[:k] for row in found for k in range(1, len(row) + 1)}
            scanned += keys
        assert true in exact_by_size[width]
        feasible = set.union(*exact_by_size.values())
        proposals = set(feasible)
        for j in range(len(true)):
            used = len(set(true[:j]) - {space})
            proposals.update(true[:j] + bytes([a]) for a in choices(tree, true[:j], used, space))
        for _ in range(24):
            prefix = b""
            used = 0
            for _cell in range(rng.randrange(1, len(true) + 1)):
                a = rng.choice(choices(tree, prefix, used, space))
                prefix += bytes([a])
                used += a == used and a != space
            proposals.add(prefix)

        totals = Counter()
        reasons = Counter()
        for lo, hi in ((2, n - 1), *((s, s) for s in exact_by_size)):
            oracle = set.union(*(exact_by_size[s] for s in range(lo, hi + 1)))
            refute = Refuter(tree, cipher, n, count, (lo, hi), separated)
            for prefix in sorted(proposals):
                verdict = refute(prefix)
                legal = prefix in oracle
                if legal and verdict:
                    raise AssertionError((i, lo, hi, prefix.hex(), verdict))
                totals["comparisons"] += 1
                totals["feasible"] += legal
                totals["partial"] += len(prefix) < len(tree.parents)
                totals["infeasible"] += not legal
                if verdict:
                    reasons[verdict] += 1
        rows.append(dict(seed=210700 + i, cards=n, readers=count, separated=separated,
                         exact_keys_scanned=scanned, **totals, rejected_by_reason=reasons))
    assert sum(sum(row["rejected_by_reason"].values()) for row in rows) > 0
    return rows
