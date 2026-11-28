"""Compare every widened SAT key with physical enumeration on small decks."""
from collections import Counter
from itertools import permutations
from random import Random

from cm1959_model import ImpossibleCrib
from ft1578_runtime import read, write
from jc1962_cases import absent_letters
from jc1962_toys import toy_encode
from jl1966_cases import at_zero, pattern
from ws1993_model import WidenedJoin, build, next_key


def width(move):
    return sum(d != s for d, s in enumerate(move))


def signature(q, move, sites, plain):
    return tuple(q), tuple(move), tuple(sites), tuple(map(tuple, plain))


def physical(case):
    n, low, high = case["n"], *case["width"]
    space = case["reader_count"] - 1
    absent = sorted(absent_letters(case))
    for sites in permutations(range(1, n), space):
        if [sites[a] for a in absent] != sorted(sites[a] for a in absent):
            continue
        sites = (*sites, 0)
        for move in permutations(range(n)):
            if not low <= width(move) <= high:
                continue
            for q in permutations(range(n)):
                plain = []
                for glyphs, crib in zip(case["ciphertext"], case["prefixes"], strict=True):
                    deck, line = q, []
                    for t, glyph in enumerate(glyphs):
                        candidates = [a for a, s in enumerate(sites) if deck[s] == glyph]
                        if not candidates or (t < len(crib) and candidates[0] != crib[t]):
                            break
                        a = candidates[0]
                        line.append(a)
                        deck = deck[1:] + deck[:1]
                        if a == space:
                            deck = tuple(deck[s] for s in move)
                    else:
                        plain.append(line)
                        continue
                    break
                else:
                    yield signature(q, move, sites, plain)


def sat(case):
    model = build(case)
    try:
        while witness := next_key(model):
            assert not isinstance(model, ImpossibleCrib)
            q, move, sites, plain = (witness[k] for k in ("q", "separator_row", "sites", "plaintext"))
            yield signature(q, move, sites, plain)
            model.block_joint_key(q, move, sites)
    finally:
        model.solver.delete()


def audit(path, base_seed=1993000):
    rows = []
    for i in range(24):
        seed = base_seed + i
        rng = Random(seed)
        n = 4 + i % 2
        space = 2 if i % 4 in (0, 3) else 1
        truth = 2 + (i // 2) % (n - 1)
        low, high = ((2, n), (2, 3), (3, n), (0, 2))[i % 4]
        sizes = [w for w in range(low, high + 1) if w != 1]
        moves = [list(row) for row in permutations(range(n)) if width(row) == truth]
        move = rng.choice(moves)
        q = rng.sample(range(n), n)
        sites = rng.sample(range(1, n), space) + [0]
        if i % 3 == 0:
            plain = [[a, space, *rng.choices(range(space + 1), k=14)] for a in range(space + 1)]
            lengths = [len(line) for line in plain]
        elif i % 3 == 1:
            plain = [[space, *rng.choices(range(space + 1), k=3)] for _ in range(2)]
            lengths = [1, 1]
        else:
            plain = [[space, *rng.choices(range(space + 1), k=7)]]
            lengths = [4]
        cipher = toy_encode(sites, q, move, plain)
        prefixes, _ = pattern([line[:k] for line, k in zip(plain, lengths, strict=True)], space)
        case = dict(n=n, width=(low, high), reader_count=space + 1, space_site=0,
                    ciphertext=cipher, prefixes=prefixes)
        expected = set(physical(case))
        found = list(sat(case))
        assert len(found) == len(set(found)) and set(found) == expected, (seed, len(found), len(expected))
        counts = Counter(width(key[1]) for key in expected)
        rows.append(dict(seed=seed, cards=n, planted_m=truth, allowed_m=sizes,
                         expected_keys=len(expected), sat_keys=len(found), keys_by_m=counts))
        write(path, dict(status="RUNNING", cases=rows))
    assert any(r["expected_keys"] == 0 for r in rows)
    assert any(r["expected_keys"] == 1 for r in rows)
    assert any(len(r["keys_by_m"]) > 1 for r in rows)
    assert any(r["planted_m"] not in r["allowed_m"] for r in rows)
    write(path, dict(status="PASS", cases=rows, total_exact_keys=sum(r["sat_keys"] for r in rows)))


def archived_membership(path, witness_path, result_path):
    """Check a fixed-reader witness in the widened formula even if search caps."""
    case = at_zero(read(path))
    witness = read(witness_path)[0]
    model = build(case, mode="second")
    try:
        assert isinstance(model, WidenedJoin)
        for row_key, model_rows in (("q", model.reset_map), ("separator_row", model.moves),
                                    ("sites", model.site)):
            for row, value in zip(model_rows, witness[row_key], strict=True):
                literal = row[value]
                if literal is not None:
                    model.f.add([literal])
        assert next_key(model) == witness
        write(result_path, dict(status="PASS", support_width=width(witness["separator_row"]),
                                physical_cells=sum(map(len, witness["plaintext"])),
                                engine=model.shape()["engine"]))
    finally:
        model.solver.delete()
