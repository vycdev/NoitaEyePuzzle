"""Check the width-five split against full tiny key sets and separate refutations."""
from collections import Counter
import ctypes
from itertools import permutations, product
from pathlib import Path
import sys

from cf1583_worker import transfer
from cg1426_pool import ProjectedModel
from ck1571_transport import CheckedCadical
from cu1651_checks import PlainGlucose
from cu1651_worker import support
from cw1655_worker import condition, coordinates, lookahead, partition, prepare
from fm1577_common import awake, replay, write
from fm1577_encoding import witness
from fm1577_toys import key_signature, packet
from fm1577_worker import limit_reads
from sc1409_replay_sat import TRUE
from sc1409_sat import FixedValues, SEED
from we1647_checks import fixtures, literal_candidates
from wf1635_checks import oracle, physical_decode, physical_encode
from wf1635_search import move_width


def enumerate_keys(solver, pool, case, data, hints, stop):
    values = ProjectedModel(FixedValues(solver))
    keys = set()
    while solver.solve(assumptions=hints):
        assert awake() < stop
        key, _ = witness(pool, values)
        assert replay(data, key, "W5") == len(case.ciphertext)
        assert physical_encode(key["plaintext"], key["q"], key["T"], case.readers) == case.ciphertext
        assert physical_decode(case, key["q"], key["T"]) == key["plaintext"]
        signature = key_signature(key)
        assert signature not in keys
        keys.add(signature)
        pool.formula.add(*(-lit for lit in transfer(pool, key)))
    return keys


def literal_row_filter(case, opening, letters, plan, leaves):
    if opening["status"] == "UNSAT":
        return set()
    banks = {}
    n = case.n
    for x in letters:
        domains = opening["root_domains"][x*n:(x+1)*n]
        sites = [site for letter, site in coordinates(plan) if letter == x]
        banks[x] = {tuple(row[site] != site for site in sites)
                    for row in permutations(range(n))
                    if sum(site != old for site, old in enumerate(row)) <= 5
                    and all(domains[site] & (1 << ((old + 1) % n))
                            for site, old in enumerate(row))}
    return {bits for bits in leaves if any(
        tuple(bit for (letter, _), bit in zip(coordinates(plan), bits, strict=True) if letter == x)
        not in banks[x] for x in letters)}


def check_case(case, stop, fixed_plan=None):
    candidates = literal_candidates(case)
    expected = oracle(case, candidates)
    data = packet(case)
    with CheckedCadical() as eager:
        eager.configure({"seed": SEED})
        pool, _ = prepare(eager, case)
        assert enumerate_keys(eager, pool, case, data, [], stop) == expected

    with CheckedCadical() as split:
        split.configure({"seed": SEED})
        pool, opening = prepare(split, case)
        frequency = Counter(x for body in case.crib for x in body)
        letters = sorted(frequency, key=lambda x: (-frequency[x], x))[:3]
        settings = dict(letter_26_first=False, per_letter=3, flag_count=8)
        plan = fixed_plan
        if plan is None:
            plan = (lookahead(split, pool, letters, settings)[0]
                    if pool.names is not None and split.propagate()[0] else [])
        flags, survivors, prefixes, row_dropped, stats = partition(split, pool, opening, letters, plan)
        leaves = set(product((0, 1), repeat=len(flags)))
        assert row_dropped == literal_row_filter(case, opening, letters, plan, leaves)
        removed = leaves - set(survivors)
        seen = set()
        nonempty = 0
        for bits in survivors:
            actual = enumerate_keys(split, pool, case, data, condition(flags, bits), stop)
            literal = {key for key in expected if all(
                (key[1][x][site] != site) == bit
                for (x, site), bit in zip(coordinates(plan), bits, strict=True))}
            assert actual == literal and not seen & actual
            seen.update(actual)
            nonempty += bool(actual)
        assert seen == expected

    # Rebuild the unchanged eager formula in a separate SAT implementation.
    # No learned or model-blocking clauses from either CaDiCaL instance enter it.
    with PlainGlucose() as independent:
        pool, _ = prepare(independent, case)
        independent_flags = ([support(pool, x, site) for x, site in coordinates(plan)]
                             if pool.names is not None else [TRUE] * len(plan))
        for bits in sorted(removed):
            assert awake() < stop
            assert independent.solve(assumptions=condition(independent_flags, bits)) is False
        for prefix in prefixes:
            assert independent.solve(assumptions=condition(independent_flags, prefix)) is False

    return dict(literal_candidates=len(candidates), keys=len(expected),
                independently_unsat_leaves=len(removed), independently_unsat_prefixes=len(prefixes),
                nonempty_leaves=nonempty, plan=plan, **stats)


def main(output, stop):
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    limit_reads([output, output.with_suffix(".json.tmp")])
    results = {}
    with move_width(5):
        for tag, case in fixtures():
            assert awake() < stop
            # The matched control keeps the same coordinates even if some
            # moved-site indicators are constant in its separate formula.
            fixed = results["five-cycle"]["plan"] if tag == "shuffle" else None
            results[tag] = check_case(case, stop, fixed)
    assert len(results) >= 4 and sum(r["independently_unsat_leaves"] for r in results.values()) > 0
    write(output, dict(status="PASS", cases=results))


if __name__ == "__main__":
    out, deadline = sys.argv[1:]
    main(Path(out), float(deadline))
