"""Exhaustively compare move sets with independent rotating-deck replay."""

from itertools import combinations, permutations
from random import Random


def inverse(row):
    result = [-1] * len(row)
    for p, q in enumerate(row):
        result[q] = p
    return result


def pushes(n, maximum):
    for width in range(2, maximum + 1):
        for support in combinations(range(n), width):
            for targets in permutations(support):
                if any(p == q for p, q in zip(support, targets, strict=True)):
                    continue
                row = list(range(n))
                for p, q in zip(support, targets, strict=True):
                    row[p] = q
                yield row


def fits(deck, ciphertext, space, pull, banks):
    """Rotate the actual glyph deck and find one separated bank for all reads."""
    required = 1 << space
    for body in ciphertext:
        motion = deck
        for g in body:
            site = motion.index(g)
            bit = 1 << site
            if not required & bit:
                required |= bit
                banks = [bank for bank in banks if bank & bit]
                if not banks:
                    return False
            motion = motion[1:] + motion[:1]
            if site == space:
                motion = [motion[p] for p in pull]
    return bool(banks)


def plant(n, width, rng):
    space = rng.randrange(n)
    banks = [bank for bank in combinations(range(n), 4) if space in bank
             and all((p + 1) % n not in bank for p in bank)]
    bank = rng.choice(banks)
    while True:
        support = rng.sample(range(n), width)
        targets = rng.sample(support, width)
        if any(p == q for p, q in zip(support, targets, strict=True)):
            continue
        push = list(range(n))
        for p, q in zip(support, targets, strict=True):
            push[p] = q
        if push[(space - 1) % n] not in bank:
            break
    deck = rng.sample(range(n), n)
    ciphertext = []
    pull = inverse(push)
    for b in range(9):
        motion, body = deck, []
        for t in range(4 + (b + width) % 7):
            site = space if t in (1, 3) else rng.choice([p for p in bank if p != space])
            body.append(motion[site])
            motion = motion[1:] + motion[:1]
            if site == space:
                motion = [motion[p] for p in pull]
        assert all(a != b for a, b in zip(body, body[1:]))
        ciphertext.append(body)
    masks = [sum(1 << p for p in row) for row in banks]
    return deck, ciphertext, space, pull, masks


def compare(native):
    receipts = []
    for index in range(10):
        n = 13 + index % 5
        maximum = 4 if index % 2 == 0 else 3
        width = 2 + index % (maximum - 1)
        rng = Random(206300 + index)
        deck, glyphs, space, planted, banks = plant(n, width, rng)
        masks = {p: [b for b in banks if not (b >> p & 1)] for p in range(n)}
        for holes in (0, 2 + index % 2):
            hidden = rng.sample(range(n), holes)
            masked = [g if p not in hidden else -1 for p, g in enumerate(deck)]
            fillings = []
            for order in permutations([deck[p] for p in hidden]):
                fill = masked[:]
                for p, g in zip(hidden, order, strict=True):
                    fill[p] = g
                fillings.append(fill)
            moves, physical_checks, exact = 0, 0, set()
            for push in pushes(n, maximum):
                moves += 1
                pull = inverse(push)
                bank_choices = masks[push[(space - 1) % n]]
                for fill in fillings:
                    physical_checks += 1
                    if fits(fill, glyphs, space, pull, bank_choices):
                        exact.add(tuple(pull))
                        break
            found, stats = native(index, masked, glyphs, space, maximum)
            assert stats["reason"] == "exhausted", stats
            assert tuple(planted) in exact
            assert exact == found, (index, n, holes, exact - found, found - exact)
            receipts.append(dict(toy=index, slots=n, holes=holes, max_support=maximum,
                                 planted_support=width, moves=moves, physical_checks=physical_checks,
                                 exact_survivors=len(exact), native=stats))
    return receipts
