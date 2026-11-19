"""Brute-force the exact seven-card prefix problem for the family refuter."""
from collections import Counter
from itertools import product
from random import Random

from lf1458_common import WORK
from lf1458_family import family
from lf1458_refute import one_layout, prop_packet, retain
from rv1454_toys import ACTIONS, IDENTITY, N, encode, legal, matching_names
from sc1409_replay_io import Case

SEED = 1458007
A = 5


def row_choices(readers):
    return [(IDENTITY,)] + [tuple(row for row in ACTIONS if legal(row, r, readers))
                            for r in readers[1:]]


def oracle(case, layout):
    """Enumerate every used move, then every reset naming. Complete unused rows."""
    readers = layout["readers"]
    if not legal(IDENTITY, readers[0], readers):
        return 0
    choices = row_choices(readers)
    used = set(x for row in case.crib for x in row[:-1])
    cursors = [rows if x in used else rows[:1] for x, rows in enumerate(choices)]
    completions = 1
    for x, rows in enumerate(choices):
        if x not in used:
            completions *= len(rows)
    count = 0
    for moves in product(*cursors):
        for names in matching_names((-1,)*N, case.ciphertext, case.crib, readers, moves):
            assert encode(case.crib, names, moves, readers) == tuple(map(tuple, case.ciphertext))
            count += completions
    return count


def toys():
    rng = Random(SEED)
    layouts = family(N, A)
    physical = [layout for layout in layouts if layout["row_zero_legal"]]
    all_rows = []
    control = None
    for i in range(28):
        directory = WORK / "toy" / str(i)
        directory.mkdir(exist_ok=True, parents=True)
        planted = rng.choice(physical)
        readers = planted["readers"]
        deck = tuple(rng.sample(IDENTITY, N))
        moves = [rng.choice(choices) for choices in row_choices(readers)]
        a, b = rng.sample(range(1, A), 2)
        crib = [(0, a, 0, b, a, b, 0),
                (0, a, b, 0, a, 0), (a, 0, b, a, a, 0, b)]
        if i % 3 == 0:
            crib = [(0, a, 0, a, 0, a, b), (a, 0, a, a, b), (0, a, a, 0, a, b)]
        cipher = encode(crib, deck, moves, readers)
        if i >= 24:
            cipher = (cipher[0], ((cipher[1][0]+1) % N, *cipher[1][1:]), cipher[2])
        case = Case(N, A, {}, {0: list(IDENTITY)}, list(cipher), list(crib), "", "")
        packet = directory / "prefix.txt"
        prop_packet(case, packet)
        tests = []
        for layout in layouts:
            exact = oracle(case, layout)
            row = one_layout(case, packet, layout, directory / layout["id"], exact_toy=True)
            assert not exact or retain(row["status"]), (i, exact, row)
            if row.get("clause") is not None:
                assert row["clause"]["exact_sat"] == bool(exact), (i, exact, row)
            assert row["status"] != "CAPPED", (i, row)
            if control is None and exact and row["status"] == "ROOT_COMPLETE":
                # A fake timeout must survive. A rule equating it to UNSAT
                # would delete these independently counted legal keys.
                assert retain("CAPPED") and not retain("UNSAT")
                control = dict(toy=i, layout=layout["id"], legal_keys=exact,
                               verdict="CAPPED remains a survivor",
                               mutation="Replace CAPPED with UNSAT", mutant_loses_legal_keys=True)
            tests.append(dict(layout=layout["id"], brute_force_keys=exact,
                              status=row["status"], layer=row["layer"], seconds=row["seconds"],
                              clause_sat=row.get("clause", {}).get("exact_sat")))
        actual = next(r for r in tests if r["layout"] == planted["id"])
        assert bool(actual["brute_force_keys"]) == (i < 24)
        all_rows.append(dict(toy=i, planted=planted["id"], reset_conflict=i >= 24, layouts=tests))
    totals = Counter()
    for record in all_rows:
        for row in record["layouts"]:
            key = "feasible" if row["brute_force_keys"] else "empty"
            totals[key] += 1
            totals[key + ("_survived" if retain(row["status"]) else "_refuted")] += 1
    assert totals["empty_refuted"] and not totals["feasible_refuted"] and control
    return dict(seed=SEED, cases=all_rows, totals=dict(totals), mutation_check=control)
