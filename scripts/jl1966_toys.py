"""Check rotation against physical play and compare the SAT join to finite search."""
from collections import Counter
from itertools import islice
from random import Random

from ft1578_runtime import write
from jc1962_cases import absent_letters, replay, replay_class
from jc1962_toys import exhaust, moves, toy_encode, world
from jl1966_cases import at_zero, hide, pattern, rotate


def canonical(raw, shift=None):
    packet = hide(raw)
    case = at_zero(packet)
    if shift is not None:
        case["space_site"] = shift
    return case


def symmetry(path):
    rows = []
    for n in range(11, 18):
        rng = Random(196600 + n)
        # Cycle the three move widths and reader counts across the card sizes.
        width = 3 + n % 3
        count = 4 + (n + 1) % 3
        q = rng.sample(range(n), n)
        sites = rng.sample(range(n), count)
        plain = [[a, count - 1, (a + 1) % count, a] for a in range(count)]
        plain += [[count - 1] * 5, list(range(count)) * 2]
        # Test every legal move at a nonzero space site, against its own fixed-site move.
        anchor = sites[-1]
        if anchor == 0:
            sites = [(p + 1) % n for p in sites]
            anchor = 1
        checked = 0
        for move in moves(n, width):
            truth = dict(q=q, sites=sites, separator_row=move, plaintext=plain)
            fixed = rotate(truth, anchor)
            assert fixed["sites"][-1] == 0
            assert rotate(fixed, -anchor % n) == truth
            assert sorted(fixed["separator_row"]) == list(range(n))
            assert sum(p != s for p, s in enumerate(fixed["separator_row"])) == width
            assert toy_encode(sites, q, move, plain) == toy_encode(
                fixed["sites"], fixed["q"], fixed["separator_row"], plain)
            checked += 1
        rows.append(dict(n=n, readers=count, width=width, original_space_site=anchor,
                         moves_checked=checked, all_replays_equal=True))
        write(path, dict(status="RUNNING", cases=rows))

    # Compare finite key searches at all absolute anchors as a separate test.
    checks = []
    for kind, variant in (("keyless", 0), ("short", 1), ("full", 0)):
        raw, move = world(1966010 + variant, kind, variant)
        n = raw["n"]
        q = list(range(n))
        original_anchor = raw["space_site"]
        for anchor in range(n):
            offset = (original_anchor - anchor) % n
            sites = [(i + original_anchor + 1) % n for i in range(raw["reader_count"] - 1)]
            shift = rotate(dict(q=q, separator_row=move, sites=sites + [original_anchor],
                                plaintext=[]), offset)
            case = canonical(raw, anchor)
            witnesses = list(islice(exhaust(case, shift["separator_row"]), 2))
            if anchor == 0:
                baseline = len(witnesses)
            assert len(witnesses) == baseline
            for key in witnesses:
                zero = canonical(raw)
                replay(zero, rotate(key, anchor, name_order=sorted(absent_letters(zero))))
            checks.append(dict(kind=kind, n=n, absolute_anchor=anchor, count_floor=len(witnesses)))
    write(path, dict(status="PASS", cases=rows, anchor_searches=checks,
                     moves_checked=sum(row["moves_checked"] for row in rows)))


def enumerate_join(path):
    from cm1959_model import ImpossibleCrib
    from jl1966_model import build, next_key

    rows = []
    for kind in ("short", "keyless", "full"):
        for variant in range(8):
            seed = 19662000 + len(rows)
            raw, move = world(seed, kind, variant)
            case = canonical(raw)
            space = case["reader_count"] - 1
            prefixes, names = pattern(raw["prefixes"], space)
            assert prefixes == case["prefixes"]
            n = case["n"]
            anchor = raw["space_site"]
            move0 = [(move[(d + anchor) % n] - anchor) % n for d in range(n)]
            expected = list(islice(exhaust(case, move0), 2))
            model = build(case)
            found = []
            try:
                first = next_key(model)
                if first:
                    found.append(first)
                    replay(case, first)
                    model.block_joint_key(first["q"], first["separator_row"], first["sites"])
                    second = next_key(model)
                    if second:
                        replay(case, second)
                        found.append(second)
                assert len(expected) == len(found), (seed, len(expected), len(found), len(names))
                if len(expected) == 1:
                    assert expected == found, seed
            finally:
                model.solver.delete()
            row = dict(seed=seed, kind=kind, n=n, width=case["width"], readers=space + 1,
                       crib_lengths=list(map(len, prefixes)), key_count_floor=len(found),
                       exact_key_count=len(found) < 2)
            if found:
                blocked = first["plaintext"]
                absent = absent_letters(case)
                klass = replay_class(blocked, absent)
                other = next(exhaust(case, move0, exclude=klass), None)
                model = build(case, mode="second")
                try:
                    assert not isinstance(model, ImpossibleCrib)
                    model.block_replay(blocked)
                    second = next_key(model)
                    assert bool(second) == bool(other), (seed, "replay-class block")
                    if second:
                        replay(case, second)
                        assert replay_class(second["plaintext"], absent) != klass
                finally:
                    model.solver.delete()
                row["class_count_floor"] = 1 + bool(second)
            rows.append(row)
            write(path, dict(status="RUNNING", cases=rows))
    tally = Counter(row["key_count_floor"] for row in rows)
    assert tally == {0: 8, 1: 8, 2: 8}, tally
    write(path, dict(status="PASS", cases=rows, counts=dict(tally)))


def validate(path, kind):
    (symmetry if kind == "symmetry" else enumerate_join)(path)
