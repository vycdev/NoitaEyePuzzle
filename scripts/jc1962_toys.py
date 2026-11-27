"""Check the joint SAT model against enumeration of physical toy decks."""
from itertools import combinations, islice, permutations
from random import Random

from jc1962_cases import absent_letters, replay, replay_class
from jc1962_model import build, next_key


def moves(n, width, first=None):
    if first is not None:
        yield first
    for support in combinations(range(n), width):
        for images in permutations(support):
            if any(a == b for a, b in zip(support, images, strict=True)):
                continue
            row = list(range(n))
            for a, b in zip(support, images, strict=True):
                row[a] = b
            if row != first:
                yield row


def toy_encode(sites, reset, move, plain):
    ciphertext = []
    for line in plain:
        deck = reset[:]
        glyphs = []
        for letter in line:
            glyphs.append(deck[sites[letter]])
            deck = deck[1:] + deck[:1]
            if letter == len(sites) - 1:
                deck = [deck[spot] for spot in move]
        ciphertext.append(glyphs)
    return ciphertext


def exhaust(case, first_move=None, exclude=None):
    """Enumerate using physical forward play on symbolic initial card identities."""
    n, count, space_site = (case[k] for k in ("n", "reader_count", "space_site"))
    prefixes, ciphertext = case["prefixes"], case["ciphertext"]
    absent = sorted(absent_letters(case))
    space = count - 1
    root_ids = list(range(n))
    sites = [None] * space + [space_site]
    q = [None] * n
    slots = [None] * n
    plain = [[] for _ in ciphertext]

    def site_candidates(label, options):
        for p in options:
            if sites[label] is not None:
                if sites[label] == p:
                    yield p
                continue
            if p in sites:
                continue
            if label in absent and any(sites[a] is not None and (a < label) != (sites[a] < p)
                                       for a in absent if a != label):
                continue
            yield p

    def finish(move):
        unknown = [a for a in range(count) if sites[a] is None]
        free_positions = set(range(n)) - set(sites)
        unknown_cards = [p for p in range(n) if q[p] is None]
        free_cards = set(range(n)) - set(q)
        for positions in combinations(sorted(free_positions), len(unknown)):
            for a, p in zip(unknown, positions, strict=True):
                sites[a] = p
            if [sites[a] for a in absent] == sorted(sites[a] for a in absent):
                for glyphs in permutations(sorted(free_cards)):
                    for p, g in zip(unknown_cards, glyphs, strict=True):
                        q[p] = g
                    yield dict(q=q[:], sites=sites[:], separator_row=move,
                               plaintext=[line[:] for line in plain])
            for a in unknown:
                sites[a] = None
            for p in unknown_cards:
                q[p] = None

    def walk(m, t, board, move):
        if m == len(ciphertext):
            if exclude is None or replay_class(plain, absent) != exclude:
                yield from finish(move)
            return
        if t == len(ciphertext[m]):
            yield from walk(m + 1, 0, root_ids, move)
            return
        glyph = ciphertext[m][t]
        domain = [prefixes[m][t]] if t < len(prefixes[m]) else range(count)
        previous_slot = slots[glyph]
        options = range(n) if previous_slot is None else [board.index(previous_slot)]
        advanced = board[1:] + board[:1]
        for a in domain:
            previous_site = sites[a]
            for p in site_candidates(a, options):
                pos = board[p]
                if previous_slot is None and q[pos] is not None:
                    continue
                sites[a] = p
                q[pos], slots[glyph] = glyph, pos
                plain[m].append(a)
                yield from walk(m, t + 1, [advanced[s] for s in move] if a == space else advanced, move)
                plain[m].pop()
                sites[a] = previous_site
                if previous_slot is None:
                    q[pos] = slots[glyph] = None

    for move in moves(n, case["width"], first_move):
        yield from walk(0, 0, root_ids, move)


def world(seed, kind, variant):
    rng = Random(seed)
    if kind == "full":
        n, count, width = 11 + variant % 3, 4 + variant % 3, 3
    else:
        n, count, width = 11 + variant % 7, 4 + variant % 3, 3 + variant % 3
    sites = rng.sample(range(n), count)
    q = rng.sample(range(n), n)
    support = rng.sample(range(n), width)
    images = support[:]
    while any(a == b for a, b in zip(support, images, strict=True)):
        rng.shuffle(images)
    move = list(range(n))
    for a, b in zip(support, images, strict=True):
        move[a] = b
    if kind == "full":
        plain = [[a] + rng.choices(range(count), k=26) for a in range(count)]
        cipher = toy_encode(sites, q, move, plain)
        prefixes = plain
    elif kind == "short":
        plain = [rng.choices(range(count), k=4) for _ in range(2)]
        cipher = toy_encode(sites, q, move, plain)
        k = variant % 4
        prefixes = [line[:k] for line in plain]
    elif variant % 2:
        # One known ordinary letter cannot read the same glyph at successive clocks.
        cipher = [[2, 2]]
        prefixes = [[0, 0]]
    else:
        # One reset glyph cannot belong to two distinct labelled sites.
        cipher = [[2, 3], [2, 4]]
        prefixes = [[0], [1]]
    return dict(n=n, reader_count=count, width=width, space_site=sites[-1],
                ciphertext=cipher, prefixes=prefixes), move


def get_sat(case, *, blocked=None, two_keys=False):
    model = build(case)
    try:
        if blocked is not None:
            model.block_replay(blocked)
        first = next_key(model)
        if not first:
            return []
        replay(case, first)
        found = [first]
        if two_keys:
            model.block_joint_key(first["q"], first["separator_row"], first["sites"])
            second = next_key(model)
            if second:
                replay(case, second)
                assert (second["q"], second["sites"], second["separator_row"]) != (
                    first["q"], first["sites"], first["separator_row"])
                found.append(second)
        return found
    finally:
        model.solver.delete()


def validate(checkpoint):
    rows = []
    for kind in ("short", "keyless", "full"):
        for variant in range(8):
            seed = 19621100 + len(rows)
            case, planted = world(seed, kind, variant)
            expected = list(islice(exhaust(case, planted), 2))
            found = get_sat(case, two_keys=True)
            assert len(expected) == len(found), (seed, len(expected), len(found))
            row = dict(seed=seed, n=case["n"], readers=case["reader_count"], width=case["width"],
                       crib_lengths=list(map(len, case["prefixes"])), kind=kind,
                       key_count_floor=len(found), exact_key_count=len(found) < 2)
            if found:
                if len(expected) == 1:
                    assert expected == found, seed
                absent = absent_letters(case)
                blocked = found[0]["plaintext"]
                first = replay_class(blocked, absent)
                alternative = get_sat(case, blocked=blocked)
                other = next(exhaust(case, planted, exclude=first), None)
                assert bool(alternative) == bool(other), (seed, "replay classes")
                if alternative:
                    assert replay_class(alternative[0]["plaintext"], absent) != first
                row["class_count_floor"] = 1 + bool(alternative)
            rows.append(row)
            checkpoint(rows)
    assert {r["key_count_floor"] for r in rows} == {0, 1, 2}
    return rows
