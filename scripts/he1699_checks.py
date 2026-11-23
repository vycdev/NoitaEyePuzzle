"""Independent literal enumeration and supplied-key replay for the puzzle."""

from itertools import permutations
from random import Random

from cl1466_engine import LayoutCase, load_case
from ds1484_checks import signature
from fm1577_common import encrypt
from fm1577_encoding import opening_root
from ft1578_runtime import read
from nj1606_common import replay
from sc1409_replay_sat import FALSE
from sp1665_checks import literal_read
from sp1665_search import prefix_case
from wt1694_checks import literal_moves
from wt1694_solver import Cuts, LEVELS, relax_core, solver_for, stock


def keyed(packet, root, answer):
    data, truth = read(packet), read(answer)
    physical = replay(data, truth, "L1249")
    case = load_case(packet)
    with solver_for("stock") as solver:
        pool = stock.build(solver, case, read(root), "stock")
        given = stock.assumptions(pool, truth)
        assert FALSE not in given and solver.solve(assumptions=given)
        witness, _ = stock.extract(pool, solver, "eager")
        assert witness == {k: truth[k] for k in ("q", "T", "plaintext")}
        assert replay(data, witness, "L1249") == physical
        return dict(status="PASS", replay=physical, cnf=pool.formula.counts(),
                    suffix_links=pool.topology.get("suffix_links", 0),
                    hidden=sum(x is None for body in data["crib"] for x in body))


def tiny_case(n, i, rng):
    a = 3
    sites = [n*x//a for x in range(a)]
    choices = [list(literal_moves(n, letter, sites)) for letter in range(a)]
    rows = [list(rng.choice(bank)) for bank in choices]
    q = rng.sample(range(n), n)
    plaintext = [[rng.randrange(a) for _ in range(9)] for _ in range(3)]
    cuts = [4, 3, 5]
    crib = [body[:cut] + [None] * (len(body) - cut)
            for body, cut in zip(plaintext, cuts, strict=True)]
    cipher = encrypt(plaintext, q, rows, sites)
    if i == 3:
        cipher[-1][-1] = (cipher[-1][-1] + 1) % n
    names = {site: q[site] for site in rng.sample(range(n), n - 3)}
    fixed = {0: rows[0], 2: rows[2]}
    case = LayoutCase(n, a, names, fixed, cipher, crib, "-", "-", sites)
    rankings = [[list(row) for row in rng.sample(bank, len(bank))] for bank in choices]
    rankings[1].remove(rows[1])
    rankings[1].insert(min(len(rankings[1]), [2, 11, 38, 0][i]), rows[1])
    prefix = prefix_case(case)
    slots = sorted(set(range(n)) - names.keys())
    glyphs = sorted(set(range(n)) - set(names.values()))
    expected, prefix_keys, tried = {}, 0, 0
    for remaining in permutations(glyphs):
        reset = [names.get(i) for i in range(n)]
        for slot, glyph in zip(slots, remaining, strict=True):
            reset[slot] = glyph
        for middle in choices[1]:
            tried += 1
            moves = [rows[0], middle, rows[2]]
            if literal_read(prefix.ciphertext, reset, moves, sites, prefix.crib) is None:
                continue
            prefix_keys += 1
            decoded = literal_read(cipher, reset, moves, sites, crib)
            if decoded is not None:
                expected[signature(reset, moves)] = decoded

    seen, rounds = {}, []
    cutoffs, pins = {1: LEVELS[0]}, {1}
    with solver_for("stock") as solver:
        pool = stock.build(solver, case, opening_root(prefix, "L1249"), "stock")
        gates = Cuts.build(pool, rankings, [1])
        while True:
            active = gates.assumptions(cutoffs, pins)
            eligible = {sig: text for sig, text in expected.items() if sig not in seen
                        and (cutoffs[1] is None or list(sig[1][1]) in rankings[1][:cutoffs[1]])
                        and (not pins or list(sig[1][1]) == rankings[1][0])}
            found = {}
            while solver.solve(assumptions=list(active)):
                key, pushes = stock.extract(pool, solver, "eager")
                sig = signature(key["q"], key["T"])
                assert sig not in seen and sig not in found
                found[sig] = tuple(map(tuple, key["plaintext"]))
                pool.block(key, pushes)
            assert found == eligible
            seen.update(found)
            core = list(solver.get_core() or [])
            if not core:
                break
            before = cutoffs.copy()
            changes = relax_core(core, active, cutoffs, pins)
            rounds.append(dict(before=before, after=cutoffs.copy(), **changes))
    assert seen == expected
    return dict(cards=n, literal_keys=tried, prefix_keys=prefix_keys, whole_keys=len(seen),
                compared_hidden_letters=sum(len(plaintext[0]) - cut for cut in cuts) * len(seen),
                failed_cores=rounds)


def tiny():
    seed = 1699007
    rng = Random(seed)
    cases = [tiny_case(n, i, rng) for i, n in enumerate((7, 9, 11, 8))]
    assert all(row["whole_keys"] > 0 for row in cases[:3])
    assert any(core["pins_dropped"] for row in cases for core in row["failed_cores"])
    assert any(core["rows_widened"] for row in cases for core in row["failed_cores"])
    return dict(status="PASS", cases=cases, seed=seed)
