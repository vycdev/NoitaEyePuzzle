"""Build frozen E+P and prove transferable key facts in its group relaxations."""

from collections import deque
from contextlib import nullcontext
from pathlib import Path
from sys import argv
from time import process_time
from unittest.mock import patch

from dc1573_runtime import WORK, awake, setup

setup()

import ct1544_worker as frozen
from dt1568_paths import add_prefix_paths
import kn25_1493_eager as eager
import w4r1482_paths as prefix_paths
from cl1466_engine import load_case
from pysat.solvers import Cadical300
from sc1409_replay_io import read, write
from sc1409_replay_sat import FALSE, TRUE
from sc1409_sat import CountOnly, FixedValues, SEED

BASE_BUILD = eager.build

def local_case(path):
    case = load_case(path)
    case.lm, case.source_model = (str(WORK / "assets" / Path(p).name)
                                  for p in (case.lm, case.source_model))
    return case

def build(solver, case, root, arm=frozen.ARM):
    width = (patch.object(prefix_paths, "add_prefix_paths", add_prefix_paths)
             if case.n > 64 else nullcontext())
    with width:
        return BASE_BUILD(solver, case, root, arm)

def count(packet, root_path, output):
    case, root = local_case(packet), read(root_path)
    start = awake()
    model = build(CountOnly(), case, root)
    write(output, dict(cnf=model.formula.counts(), families=model.formula.family_counts(),
                       topology=dict(model.topology), build_seconds=awake() - start,
                       build_rss_bytes=eager.peak_rss()))

def facts(key, structural_rows):
    for slot, glyph in enumerate(key["q"]):
        yield ("name", slot, glyph)
    for letter, row in enumerate(key["T"]):
        if letter not in structural_rows:
            for new, old in enumerate(row):
                yield ("move", letter, new, old)

def lookup(model, fact):
    if fact[0] == "name":
        _, slot, glyph = fact
        return model.names.forward[slot].get(glyph, FALSE)
    _, letter, new, old = fact
    return model.moves[letter].inverse[new].get((old + 1) % model.n, FALSE)

def add_units(model, units):
    applied = 0
    if model.names is None:
        assert not units, "Full root has no key to receive the units"
        return applied
    with model.formula.section("group_backbone"):
        for fact in units:
            lit = lookup(model, fact)
            assert lit != FALSE, f"Proven fact outside full formula: {fact}"
            if lit != TRUE:
                model.formula.add(lit)
                applied += 1
    return applied

def prove(solver, model, key, deadline, save):
    """Alternatives remove candidates; only UNSAT of an opposite query adds facts."""
    start = awake()
    cpu_start = process_time()
    current = {fact: lookup(model, fact) for fact in facts(key, model.case.moves)}
    assert FALSE not in current.values()
    total = len(current)
    native = FixedValues(solver)
    proven, trace = {}, []
    epoch = model.formula.variables
    name_batches, move_batches = deque(), deque()
    deferred = []
    names = tuple(fact for fact in current if fact[0] == "name")
    name_batches.append(names)

    def snapshot(status):
        save(dict(status=status, proved=list(proven), trace=trace, candidate_count=total,
                  refuted=total - len(current) - len(proven), unresolved=len(current),
                  seconds=awake() - start, cpu_seconds=process_time() - cpu_start))

    def query(batch, probe_seconds, conflicts, known_fixed=False):
        nonlocal epoch
        literals = sorted({current[fact] for fact in batch})
        if len(literals) == 1:
            assumptions = [-literals[0]]
            guard = None
        else:
            epoch += 1
            guard = epoch
            solver.add_clause([-guard, *(-lit for lit in literals)])
            assumptions = [guard]
        limit = min(deadline, awake() + probe_seconds)
        result = None
        while result is None and awake() < limit - .1:
            solver.conf_budget(conflicts)
            solver.dec_budget(max(12000, 2 * model.formula.variables))
            result = solver.solve_limited(assumptions=assumptions)
        if awake() >= deadline:
            result = None
        if result is True:
            values = set(solver.get_model())
            eliminated = [fact for fact, lit in current.items() if lit != TRUE and lit not in values]
            assert any(fact in batch for fact in eliminated)
            for fact in eliminated:
                del current[fact]
        elif result is False:
            for fact in batch:
                proven[fact] = current.pop(fact)
        if guard is not None:
            solver.add_clause([-guard])
        if result is False:
            for lit in literals:
                if lit != TRUE:
                    solver.add_clause([lit])
        assert not known_fixed or result is not True
        trace.append([len(batch), "SAT" if result is True else "UNSAT" if result is False else "LIMIT",
                      len(current), round(awake() - start, 3)])
        if result is False:
            snapshot("RUNNING")
        return result

    snapshot("RUNNING")
    fixed = tuple(fact for fact, lit in current.items() if native(lit) > 0)
    if fixed:
        query(fixed, 4, 240, known_fixed=True)
    rows = [tuple(fact for fact in current if fact[:2] == ("move", letter))
            for letter in range(model.a) if letter not in model.case.moves]
    move_batches.extend(sorted(rows, key=len))
    name_deadline = start + .6 * (deadline - start)
    while (name_batches or move_batches) and current and awake() < deadline - .4:
        batches = (name_batches if name_batches and (not move_batches or awake() < name_deadline)
                   else move_batches)
        batch = tuple(fact for fact in batches.popleft() if fact in current)
        if not batch:
            continue
        result = query(batch, 3, 240)
        if result is True:
            retry = tuple(fact for fact in batch if fact in current)
            if retry:
                batches.appendleft(retry)
        elif result is None and len(batch) > 1:
            split = len(batch) // 2
            target = batches.appendleft if batches is name_batches else batches.append
            target(batch[split:])
            target(batch[:split])
        elif result is None:
            deferred.extend(batch)
    while deferred and current and awake() < deadline - .4:
        batch = tuple(fact for fact in deferred if fact in current)
        deferred.clear()
        if not batch:
            break
        result = query(batch, deadline - awake(), 240)
        if result is True:
            deferred.extend(fact for fact in batch if fact in current)
    snapshot("EXACT" if not current else "PARTIAL")

def search(packet, root_path, output, unit_path, launched, stop, cert_cap, backbone_cap, limit):
    case, root = local_case(packet), read(root_path)
    output = Path(output)
    launched, stop = float(launched), float(stop)
    cert_cap, backbone_cap, limit = float(cert_cap), float(backbone_cap), int(limit)
    units = read(unit_path) if unit_path != "-" else []
    starts = awake()
    context = {}
    first_cpu = None
    original_write = eager.write

    def build_with_units(solver, case, root, arm):
        model = build(solver, case, root, arm)
        base = model.formula.counts()
        applied = add_units(model, units)
        context.update(solver=solver, model=model, base=base, applied=applied)
        return model

    def metered_snapshot(path, snapshot):
        nonlocal first_cpu
        first = snapshot["certificates"] and first_cpu is None
        if first:
            first_cpu = process_time()
        snapshot.update(first_certificate_cpu_seconds=first_cpu, base_cnf=context["base"],
                        applied_units=context["applied"])
        original_write(path, snapshot)
        if (first and backbone_cap
                and snapshot["certificates"][0]["seconds"] + snapshot["solver_startup_seconds"] <= cert_cap):
            witness = snapshot["certificates"][0]["witness"]
            target = output.with_suffix(".backbone.json")
            backbone_stop = min(stop + .23, awake() + backbone_cap)
            write(output.with_suffix(".phase.json"), dict(backbone_stop=backbone_stop))
            prove(context["solver"], context["model"], witness, backbone_stop - .23,
                  lambda receipt: write(target, receipt))

    # Search slices, phases, seed and certificate production stay in the frozen code.
    with patch.object(eager, "build", build_with_units), patch.object(eager, "write", metered_snapshot):
        eager.solve(case, root, output, min(launched + cert_cap, stop), limit,
                    starts, launched, frozen.ARM)

def validate(packet, root_path, planted, output, stop):
    from kn25_1493_checks import assumptions

    case, root, truth = local_case(packet), read(root_path), read(planted)
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = build(solver, case, root)
        solver.set_phases(model.formula.phases)
        given = assumptions(model, truth)
        assert FALSE not in given
        assert solver.solve(assumptions=given)
        assert eager.decode(model, set(solver.get_model()))[0] == truth
        prove(solver, model, truth, min(float(stop), awake() + 14),
              lambda receipt: write(output, receipt))

if __name__ == "__main__":
    action, *args = argv[1:]
    if action == "toys":
        from dc1573_toys import run
    else:
        run = {"count": count, "search": search, "validate": validate}[action]
    run(*args)
