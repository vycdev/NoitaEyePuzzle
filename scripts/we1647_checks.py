"""Exhaust the legal practice keys for every tiny row-cap vector."""
from itertools import permutations, product
from pathlib import Path
import sys

from cf1583_worker import transfer
from cg1426_pool import ProjectedModel
from ck1571_transport import CheckedCadical
from cl1466_engine import LayoutCase
from fm1577_common import awake, write
from fm1577_toys import key_signature, packet
from fm1577_worker import limit_reads
from fm1577_encoding import build, witness
from sc1409_sat import FixedValues
from we1647_worker import active_selectors, add_selectors, search
from wf1635_checks import oracle, physical_encode, prefix_projection
from wf1635_search import move_width


def support(row):
    return sum(i != old for i, old in enumerate(row))


def projection(case, caps):
    with CheckedCadical() as solver:
        pool = build(solver, case, "W5")
        active = active_selectors(add_selectors(pool), caps)
        values = ProjectedModel(FixedValues(solver))
        seen = set()
        while solver.solve(assumptions=list(active)):
            key, _ = witness(pool, values)
            signature = key_signature(key)
            assert signature not in seen
            seen.add(signature)
            pool.formula.add(*(-lit for lit in transfer(pool, key)))
        return seen


def literal_candidates(case):
    n = case.n
    free_slots = [i for i in range(n) if i not in case.names]
    free_glyphs = [i for i in range(n) if i not in case.names.values()]
    resets = []
    for tail in permutations(free_glyphs):
        reset = [case.names.get(i) for i in range(n)]
        for i, glyph in zip(free_slots, tail, strict=True):
            reset[i] = glyph
        resets.append(reset)
    bank = [row for row in permutations(range(n)) if support(row) <= 5]
    banks = [[case.moves[x]] if x in case.moves else bank for x in range(case.a)]
    return [(q, rows) for q in resets for rows in product(*banks)]


def fixtures():
    q, readers = [2, 5, 1, 3, 0, 4], [0, 2, 4]
    text = [[1, 1, 0, 2, 1, 2, 0, 1, 0, 2, 1],
            [0, 2, 1, 2, 0, 1, 1, 0, 2, 1, 0],
            [2, 1, 2, 0, 0, 1, 2, 2, 1, 0, 2]]
    identity = [0, 1, 2, 3, 4, 5]
    four = [1, 2, 3, 0, 4, 5]
    five = [1, 2, 3, 4, 0, 5]
    split = [1, 2, 0, 4, 3, 5]
    names = {slot: q[slot] for slot in (1, 3, 4)}
    for tag, row, other in (("five-cycle", five, four), ("three-plus-two", split, five),
                            ("four-cycle", four, identity), ("identity", identity, identity)):
        fixed = {0: other, 2: identity}
        ciphertext = physical_encode(text, q, [other, row, identity], readers)
        yield tag, LayoutCase(6, 3, names, fixed, ciphertext, text, "-", "-", readers)
        if tag == "five-cycle":
            short = [body[:2] for body in text]
            yield "tied-keys", LayoutCase(6, 3, names, fixed, [body[:2] for body in ciphertext],
                                          short, "-", "-", readers)
            line = ciphertext[0]
            at = next(i for i in range(3, len(line)) if line[i] != line[-1])
            line[at], line[-1] = line[-1], line[at]
            yield "shuffle", LayoutCase(6, 3, names, fixed, ciphertext, text, "-", "-", readers)
    six = [1, 2, 3, 4, 5, 0]
    yield "six-site-source", LayoutCase(6, 3, names, {0: four, 2: identity},
                                        physical_encode(text, q, [four, six, identity], readers),
                                        text, "-", "-", readers)
    # Both move rows and two reset positions are free simultaneously.
    q, readers = [2, 0, 1, 4, 3], [0, 3]
    rows = [[1, 2, 3, 0, 4], [1, 2, 0, 4, 3]]
    text = [[0, 1, 0, 0, 1, 1, 0, 0, 1], [1, 1, 0, 1, 0, 0, 1, 0, 0]]
    yield "two-free-rows", LayoutCase(5, 2, {i: q[i] for i in (1, 2, 4)}, {},
                                      physical_encode(text, q, rows, readers),
                                      text, "-", "-", readers)


def checks(deadline):
    records = []
    with move_width(5):
        for tag, case in fixtures():
            assert awake() < deadline
            candidates = literal_candidates(case)
            expected = oracle(case, candidates)
            stock = list(prefix_projection(case))
            assert len(stock) == len(expected) and set(stock) == expected, tag
            histogram = []
            for caps in product((3, 4, 5), repeat=case.a):
                allowed = {key for key in expected if all(
                    support(row) <= cap for row, cap in zip(key[1], caps, strict=True))}
                assert projection(case, caps) == allowed, (tag, caps)
                histogram.append(dict(caps=caps, keys=len(allowed)))
            result = search(packet(case), case)
            assert result["status"] == ("SAT" if expected else "UNSAT"), tag
            if expected:
                assert key_signature(result["certificate"]) in expected
            else:
                assert result["caps"] == [5] * case.a and result["full_width_unsat"]
            records.append(dict(tag=tag, enumerated=len(candidates), full_keys=len(expected),
                                cap_vectors=histogram, status=result["status"],
                                history=result["core_history"], final_caps=result["caps"]))
    assert any(record["full_keys"] > 1 for record in records)
    assert any(record["status"] == "UNSAT" for record in records)
    assert any(record["status"] == "SAT" and not record["history"] for record in records)
    assert any(record["status"] == "SAT" and len(record["history"]) >= 2 for record in records)
    return dict(status="PASS", cases=records, vectors=sum(len(r["cap_vectors"]) for r in records),
                literal_candidates=sum(r["enumerated"] for r in records))


if __name__ == "__main__":
    output, stop = sys.argv[1:]
    output = Path(output)
    limit_reads([output, output.with_suffix(".json.tmp")])
    write(output, checks(float(stop)))
