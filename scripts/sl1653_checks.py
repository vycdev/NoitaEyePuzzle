"""Compare the full-width formula's projected keys to literal card walks."""
import ctypes
from itertools import combinations
from pathlib import Path
import sys

from cf1583_worker import transfer
from cg1426_pool import ProjectedModel
from ck1571_transport import CheckedCadical
from cl1466_engine import LayoutCase
from fm1577_common import awake, write
from fm1577_toys import key_signature
from fm1577_worker import limit_reads
from sc1409_sat import FixedValues, SEED
from sl1653_worker import build_with_clues, clues
from we1647_checks import literal_candidates
from wf1635_checks import oracle, physical_encode
from wf1635_search import move_width
from fm1577_encoding import witness


def fixtures():
    q, readers = [2, 5, 1, 3, 0, 4], [0, 2, 4]
    text = [[1, 1, 0, 2, 1, 2, 0, 1, 0, 2, 1],
            [0, 2, 1, 2, 0, 1, 1, 0, 2, 1, 0],
            [2, 1, 2, 0, 0, 1, 2, 2, 1, 0, 2]]
    identity = [0, 1, 2, 3, 4, 5]
    cycle = [1, 2, 3, 4, 0, 5]
    split = [1, 2, 0, 4, 3, 5]
    wrong = [[0, 2, 1, 3, 4, 5], [0, 1, 3, 4, 5, 2], [0, 1, 2, 3, 5, 4]]
    names = {i: q[i] for i in (1, 3, 4)}
    for label, source, rows in (("five-cycle", text, [split, cycle, identity]),
                                ("three-plus-two", text, [cycle, split, identity]),
                                ("tied-keys", [line[:2] for line in text], [split, cycle, identity]),
                                ("identity", text, [cycle, identity, identity])):
        cipher = physical_encode(source, q, rows, readers)
        case = LayoutCase(6, 3, names, {0: rows[0], 2: rows[2]}, cipher, source, "-", "-", readers)
        yield label, case, q, rows, wrong

    q, readers = [2, 0, 1, 4, 3], [0, 3]
    rows = [[1, 2, 3, 0, 4], [1, 2, 0, 4, 3]]
    wrong = [[0, 2, 3, 4, 1], [0, 1, 2, 4, 3]]
    text = [[0, 1, 0, 0, 1, 1, 0, 0, 1], [1, 1, 0, 1, 0, 0, 1, 0, 0]]
    cipher = physical_encode(text, q, rows, readers)
    yield ("two-free-rows", LayoutCase(5, 2, {i: q[i] for i in (1, 2, 4)}, {},
                                       cipher, text, "-", "-", readers), q, rows, wrong)


def projection(case, hint):
    with CheckedCadical() as solver:
        solver.configure({"seed": SEED})
        pool = build_with_clues(solver, case, hint)
        values = ProjectedModel(FixedValues(solver))
        seen = set()
        while solver.solve():
            key, _ = witness(pool, values)
            signature = key_signature(key)
            assert signature not in seen
            seen.add(signature)
            pool.formula.add(*(-lit for lit in transfer(pool, key)))
        return seen


def literal_filter(keys, rows, letters, ordered):
    if ordered:
        return {key for key in keys if all(key[1][x] == tuple(rows[x]) for x in letters)}
    fixed = {x: {i for i, old in enumerate(rows[x]) if i == old} for x in letters}
    return {key for key in keys if all({i for i, old in enumerate(key[1][x]) if i == old} == sites
                                      for x, sites in fixed.items())}


def checks(deadline):
    records = []
    with move_width(5):
        for label, case, q, rows, wrong in fixtures():
            candidates = literal_candidates(case)
            expected = oracle(case, candidates)
            truth = key_signature(dict(q=q, T=rows, plaintext=case.crib))
            assert truth in expected and projection(case, None) == expected, label
            cells = []
            for size in range(1, case.a + 1):
                for letters in combinations(range(case.a), size):
                    for donor, donor_rows in (("true", rows), ("wrong", wrong)):
                        for ordered in (False, True):
                            assert awake() < deadline
                            filtered = literal_filter(expected, donor_rows, letters, ordered)
                            actual = projection(case, clues(donor_rows, letters, ordered))
                            assert actual == filtered, (label, letters, donor, ordered)
                            assert (truth in actual) == (donor == "true")
                            cells.append(dict(letters=letters, donor=donor, ordered=ordered,
                                              keys=len(actual), contains_truth=truth in actual))
            records.append(dict(packet=label, literal_candidates=len(candidates),
                                stock_keys=len(expected), filtered=cells))
    wrong_supports = [cell for row in records for cell in row["filtered"]
                      if cell["donor"] == "wrong" and not cell["ordered"]]
    assert any(cell["keys"] for cell in wrong_supports)
    return dict(status="PASS", cases=records,
                literal_candidates=sum(row["literal_candidates"] for row in records),
                filtered_projections=sum(len(row["filtered"]) for row in records),
                wrong_supports=len(wrong_supports),
                wrong_supports_empty=sum(not cell["keys"] for cell in wrong_supports))


if __name__ == "__main__":
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    output, stop = sys.argv[1:]
    output = Path(output)
    limit_reads([output, output.with_suffix(".json.tmp")])
    write(output, checks(float(stop)))
