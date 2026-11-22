"""Prefix-only family-F search and exact completion for a candidate layout."""

import ctypes
from pathlib import Path
import sys

from cg1426_pool import MeteredFormula, ProjectedModel
from ck1571_transport import CheckedCadical
from cl1466_engine import load_case
from cp1589_worker import initialize, solve
from fm1577_common import awake, replay
from fm1577_encoding import assumptions, build, opening_root, witness
from fm1577_worker import limit_reads
from hr1604_filter import moves_filter
from hr1604_runtime import read, write
from pysat.solvers import Cadical300
from sc1409_sat import FixedValues, SEED
from wl1585_coordinates import (CoordinatePool, assumptions as coordinate_assumptions,
                                in_original, relabel, reposition)
from cf1583_worker import prefix_packet, transfer


def prefix_root(case, stop):
    root = opening_root(case, "W4")
    if root["status"] == "UNSAT":
        return root, dict(status="UNSAT", layer="opening", rounds=0, decisions=0)
    status, layer, rounds = moves_filter(case, root, lambda: awake() >= stop)
    return root, dict(status=status, layer=layer, rounds=rounds, decisions=0)


def coordinate_formula(solver, case, root):
    moved, advance, mapping = relabel(case)
    masks = root["root_domains"]
    n, a = case.n, case.a

    def remap(mask):
        return sum(1 << new for old, new in enumerate(mapping) if mask & (1 << old))

    domains = [remap(mask) for x in range(a)
               for mask in reposition(masks[x*n:(x+1)*n], mapping)]
    for start in range(a*n, len(masks), n):
        domains.extend(reposition(masks[start:start+n], mapping))
    pool = CoordinatePool(MeteredFormula(solver), moved,
                          {"status": "ROOT_COMPLETE", "root_domains": domains}, advance)
    solver.attach(pool)
    return pool, mapping


def root_result(case, stop):
    started = awake()
    root, detail = prefix_root(case, stop)
    if detail["status"] == "ROOT_COMPLETE":
        with CheckedCadical() as solver:
            solver.configure({"seed": SEED})
            pool = build(solver, case, "W4", root)
            consistent, implied = solver.propagate()
            assert not implied and solver.accum_stats()["decisions"] == 0
            detail.update(status="ROOT_COMPLETE" if consistent else "UNSAT",
                          layer="E+P", formula=pool.formula.counts(),
                          move_domain_entries=sum(x.bit_count() for x in
                                                  root["root_domains"][:case.a * case.n]))
    return detail | {"elapsed_seconds": awake() - started}


def prefix_keys(case, packet, stop=float("inf"), *, retry=False, exhaust=False,
                publish=lambda _: None):
    started = awake()
    root, detail = prefix_root(case, stop)
    if detail["status"] != "ROOT_COMPLETE":
        return detail["status"]
    with CheckedCadical() as solver:
        solver.configure({"seed": SEED + int(retry)})
        pool, mapping = coordinate_formula(solver, case, root)
        initial = pool.formula.counts()
        consistent, implied = solver.propagate()
        assert not implied and solver.accum_stats()["decisions"] == 0
        if not consistent:
            return "UNSAT_ROOT"
        solver.set_phases(pool.formula.phases)
        values = ProjectedModel(FixedValues(solver))
        last = 0.0

        def snapshot():
            nonlocal last
            last = awake()
            publish(dict(status="SEARCHING", initial_cnf=initial,
                         elapsed_seconds=last-started, sat=solver.accum_stats()))

        snapshot()
        while awake() < stop-.4:
            found = solve(solver, pool, [], stop if stop != float("inf") else None)
            if found is False:
                return "UNSAT"
            if found is True:
                local, _ = witness(pool, values)
                key = in_original(local, mapping) | {"readers": case.readers}
                assert replay(packet, key, "W4") == len(packet["crib"])
                yield key
                if not exhaust:
                    return "SAT"
                # Block the complete physical key in the formula's coordinates.
                pool.formula.add(*(-lit for lit in coordinate_assumptions(pool, key, mapping)))
            if awake()-last >= 4:
                snapshot()
    return "TIME_CAP"


def finish_key(packet, prefix_key):
    """Find the unique emitted letter at each step by reading a moving deck."""
    prefix = prefix_packet(packet)
    assert packet["sites"] == prefix_key["readers"]
    assert replay(prefix, prefix_key, "W4") == len(prefix["crib"])
    q, moves, readers = (prefix_key[field] for field in ("q", "T", "readers"))
    route = [[(old+1) % len(q) for old in row] for row in moves]
    text = []
    for cipher in packet["ciphertext"]:
        deck, line = q[:], []
        for glyph in cipher:
            letters = [letter for letter, site in enumerate(readers) if deck[site] == glyph]
            if not letters:
                return None
            letter, = letters
            line.append(letter)
            deck = [deck[old] for old in route[letter]]
        text.append(line)
    key = prefix_key | {"plaintext": text}
    assert replay(packet, key, "W4") == len(text)
    return key


def ending_keys(case, packet, prior=None, stop=float("inf")):
    """Enumerate full keys with no forced assignments from the prefix witness."""
    with Cadical300() as solver:
        pool = initialize(solver, case)
        if pool.names is None:
            return "UNSAT"
        if prior is not None:
            solver.set_phases([lit for lit in transfer(pool, prior) if abs(lit) > 1])
        values = ProjectedModel(FixedValues(solver))
        while awake() < stop-.4:
            found = solve(solver, pool, [], stop if stop != float("inf") else None)
            if found is False:
                return "UNSAT"
            if found is True:
                key = pool.check(values)
                if key is None:
                    continue
                assert replay(packet, key, "W4") == len(packet["crib"])
                yield key | {"readers": case.readers}
                pool.formula.add(*(-lit for lit in assumptions(pool, key["q"], key["T"])))
    return "TIME_CAP"


def main(output, stop, action, packet_path, *args):
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    prior_path = Path(args[0]) if action == "end" else None
    is_shuffle = action == "end" and args[1:] == ("shuffle",)
    limit_reads([packet_path, output, output.with_suffix(".json.tmp"), prior_path])
    case = load_case(packet_path)
    if action == "root":
        write(output, root_result(case, stop))
        return
    packet = read(packet_path)
    if action in ("first", "second"):
        def publish(row):
            write(output, row)

        stream = prefix_keys(case, packet, stop, retry=action == "second", publish=publish)
        try:
            key = next(stream)
        except StopIteration as exit_value:
            write(output, (read(output) if output.exists() else {}) | {"status": exit_value.value})
        else:
            write(output, read(output) | {"status": "SAT", "certificate": key})
            stream.close()
        return

    assert action == "end"
    prior = read(prior_path)["certificate"]
    ending = finish_key(packet, prior)
    if ending is not None:
        write(output, dict(status="DIRECT", certificates=[ending], exact_fallback=False))
        return
    certificates = []
    write(output, dict(status="SEARCHING", certificates=certificates, exact_fallback=True))
    stream = ending_keys(case, packet, prior, stop)
    while True:
        try:
            key = next(stream)
        except StopIteration as done:
            write(output, dict(status=done.value, certificates=certificates, exact_fallback=True))
            return
        certificates.append(key)
        write(output, dict(status="SHUFFLE_SAT" if is_shuffle else "SEARCHING",
                           certificates=certificates, exact_fallback=True))
        if is_shuffle:
            stream.close()
            return


if __name__ == "__main__":
    output, stop, action, packet, *args = sys.argv[1:]
    main(Path(output), float(stop), action, Path(packet), *args)
