"""Check complete small key sets and the four opened W4 planted keys."""

from itertools import permutations, product
from pathlib import Path
import sys

from br1619_prefix import add_boundaries, independent_positions
from br1619_worker import setup
from cg1426_pool import ProjectedModel
from ck1571_transport import CheckedCadical
from cl1466_engine import LayoutCase, load_case
from fm1577_common import awake, read, write
from fm1577_encoding import assumptions, build, witness
from lg1603_worker import restrict
from sc1409_sat import FixedValues, SEED


def deck_oracle(case, glyphs):
    """Pull each entire deck through every known move for each legal key."""
    universe = list(permutations(range(case.n)))
    legal_rows = [row for row in universe if sum(i != x for i, x in enumerate(row)) <= 4]
    resets = [q for q in universe if all(q[i] == x for i, x in case.names.items())]
    choices = [[tuple(case.moves[x])] if x in case.moves else legal_rows for x in range(case.a)]
    prefix, boundary = set(), set()
    for q, *rows in product(resets, *choices):
        ends = []
        for text, cipher in zip(case.crib, case.ciphertext, strict=True):
            deck = q
            for letter, glyph in zip(text, cipher, strict=True):
                if deck[case.sites[letter]] != glyph:
                    break
                deck = tuple(deck[(old + 1) % case.n] for old in rows[letter])
            else:
                ends.append(deck)
                continue
            break
        else:
            signature = (q, tuple(rows))
            prefix.add(signature)
            if all(glyph is None or glyph in {deck[site] for site in case.sites}
                   for glyph, deck in zip(glyphs, ends, strict=True)):
                boundary.add(signature)
    return prefix, boundary


def enumerate_keys(case, glyphs=None, fixed=None):
    with CheckedCadical() as solver:
        solver.configure({"seed": SEED})
        pool = build(solver, case, "W4")
        details = add_boundaries(pool, glyphs) if glyphs is not None else None
        values = ProjectedModel(FixedValues(solver))
        selected = [] if fixed is None else assumptions(pool, *fixed)
        found = set()
        while solver.solve(assumptions=selected):
            key, pushes = witness(pool, values)
            signature = (tuple(key["q"]), tuple(map(tuple, key["T"])))
            assert signature not in found and (fixed is None or signature == fixed)
            found.add(signature)
            pool.block(key, pushes)
        return found, details


def check_toys():
    four_cycle = (2, 0, 3, 1)
    reset = tuple(range(4))
    fixed = (reset, (four_cycle, reset))
    cases = [
        ("shared_projected_four_cycle", 4, [[0], [0]], [[0], [0]], [3, 3], {}, {}),
        ("fixed_negative_after_update", 4, [[0]], [[0]], [2], {}, {}),
        ("shared_existing_state", 4, [[0], [0, 3]], [[0], [0, 0]], [2, None], {}, {}),
        ("no_suffix", 4, [[0, 3]], [[0, 0]], [None], {}, {}),
        ("empty_prefix_reset", 4, [[], [0]], [[], [0]], [2, None], {2: 2}, {}),
        ("five_cards_with_fixed_row", 5, [[0, 3], [0]], [[0, 0], [0]], [2, 4],
         {0: 0}, {0: [2, 0, 3, 1, 4]}),
    ]
    rows = {}
    for name, n, cipher, text, glyphs, names, moves in cases:
        case = LayoutCase(n, 2, names, moves, cipher, text, "-", "-", [0, n // 2])
        expected_base, expected_boundary = deck_oracle(case, glyphs)
        base, _ = enumerate_keys(case)
        constrained, details = enumerate_keys(case, glyphs)
        assert base == expected_base and constrained == expected_boundary, name
        row = dict(baseline=len(base), boundary=len(constrained), detail=details)
        if name == "shared_projected_four_cycle":
            assert fixed in constrained and 1 == details["unique_observations"] == details["projected_states"]
            assert details["observations"] == 2 and reset.index(3) not in case.sites
        elif name == "fixed_negative_after_update":
            assert fixed in expected_base and fixed not in expected_boundary and reset.index(2) in case.sites
            assert enumerate_keys(case, fixed=fixed)[0] == {fixed}
            assert enumerate_keys(case, glyphs, fixed)[0] == set()
            row["fixed_key_status"] = dict(oracle="prefix-only", baseline="SAT", boundary="UNSAT")
        elif name == "shared_existing_state":
            assert details["existing_states"] == 1 and details["projected_states"] == 0
        elif name == "no_suffix":
            assert constrained == base and details["clauses"] == 0
        rows[name] = row
    return dict(status="PASS", cases=rows)


def check_archive(prefix, glyph_path, full, opened_answer):
    key = read(opened_answer)
    glyphs = read(glyph_path)
    assert independent_positions(read(full), key) == dict(messages=9, letters=1027, readable_boundaries=0)
    packet, case = read(prefix), load_case(prefix)
    crop = key | {"plaintext": packet["crib"]}
    replay = independent_positions(packet, crop, glyphs)
    assert replay == dict(messages=9, letters=770, readable_boundaries=9)
    began = awake()
    with CheckedCadical() as solver:
        solver.configure({"seed": SEED})
        pool = build(solver, case, "W4")
        base = pool.formula.counts()
        selected = assumptions(pool, key["q"], key["T"])
        assert solver.solve(assumptions=selected)
        added = add_boundaries(pool, glyphs)
        after = pool.formula.counts()
        assert solver.solve(assumptions=selected)
        assert witness(pool, ProjectedModel(FixedValues(solver)))[0] == {
            name: crop[name] for name in ("q", "T", "plaintext")}
    return dict(status="PASS", fixed_base="SAT", fixed_boundary="SAT", prefix=replay,
                full=dict(messages=9, letters=1027), baseline_cnf=base, boundary_cnf=after,
                boundary=added, elapsed_seconds=awake()-began)


if __name__ == "__main__":
    setup()
    output, _, *args = sys.argv[1:]
    output, paths = Path(output), list(map(Path, args))
    restrict([output, output.with_suffix(".json.tmp"), *paths])
    write(output, check_archive(*paths) if paths else check_toys())
