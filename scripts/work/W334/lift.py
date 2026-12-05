"""Compare W316's full lift to the same radius with a checked prefilter."""

from time import perf_counter, process_time

from pysat.solvers import Minisat22

from cohort import GEN
from coupled import build, decode, scope
from audit import full
from full_links import assemble_links, witness as link_witness
from lift_benchmark import solve
from models import branch_rules
from packets316 import ANCHOR, CHOICES, LABELS, NATIVE as PRIOR_BINARY, digest, prior
from proof_audit import root_unit_conflict
import radius316
from run316 import MODE, PAIRS, PACKET_CAP, PROPOSER_CAP, choose_candidates, prove
from split_reset import formula_hash
from verify316 import profiles_for, path as prefix_path
import witness_benchmark as proposer
from witness_benchmark import cpu_now, neighborhood

NATIVE = GEN / PRIOR_BINARY.name
RADIUS = GEN / "radius_search"
PROOFS = GEN / "proofs"
METHODS = ("baseline", "coupled")


def propose(packet, tapes, start):
    proposer.NATIVE = NATIVE
    rows = []
    for slot, _ in enumerate(PAIRS):
        remaining = start + PROPOSER_CAP - cpu_now()
        if remaining <= 0:
            break
        row = proposer.native(tapes, packet["slot_seeds"][slot], remaining)
        if cpu_now() > start + PROPOSER_CAP:
            row.update(status="UNKNOWN", candidate=None)
        rows.append(dict(row, slot=slot, conditioned_pair=None))
    return rows, choose_candidates(rows)


def reference(candidate):
    return {g for g, color in candidate["chart"] if color == 0}


def filter_radius(tapes, pair, origin):
    radius316.BINARY = RADIUS
    framed = scope(tapes, pair)
    ordered = sorted(origin)
    native, = radius316.native(framed, [ordered], len(LABELS), ANCHOR)
    direct = radius316.python_radius(radius316.incidence(framed), ordered, len(LABELS), ANCHOR)
    if native != direct:
        raise ValueError("the two complete radius censuses disagreed")
    return direct


def proof_check(formula, row, deadline):
    proof = row["proof"]
    path = PROOFS / proof["file"]
    if path.name != proof["file"] or path.stat().st_size != proof["bytes"] or digest(path) != proof["sha256"]:
        raise ValueError("the coupled proof bytes changed")
    if row["formula_sha256"] != formula_hash(formula.clauses):
        raise ValueError("the reconstructed coupled proof formula changed")
    remaining = deadline - cpu_now()
    if remaining <= 0:
        return {"status": "UNKNOWN"}
    try:
        checked = prior.check_rup(formula.clauses, formula.size, path, remaining)
    except ValueError:
        checked = {"status": "UNSAT", "verified_additions": 0, "method": "base-unit conflict"} if (
            root_unit_conflict(formula.clauses)) else {"status": "UNKNOWN", "method": "did not verify"}
    return checked if cpu_now() <= deadline else {"status": "UNKNOWN"}


def has_full_trace(tapes, candidate):
    chart = dict(candidate["chart"])
    for panel, phase, cut in zip(tapes, candidate["phases"], candidate["cuts"], strict=True):
        cells = profiles_for(dict(panel)[phase], chart, 3)
        runs = (cells,) if cut is None else (cells[:cut], cells[cut:])
        if any(prefix_path(run, 3) is None for run in runs):
            return False
    return True


def coupled_filter(tapes, row, origin, end, packet_id):
    started = cpu_now()
    pair = row["pair"]
    survivors = filter_radius(tapes, pair, origin)
    if cpu_now() >= end:
        row.update(census="LATE", filter_cpu=cpu_now() - started)
        return None, None, None
    framed = scope(tapes, pair)
    row.update(census="CHECKED", survivors=survivors, queries=[])
    removed = set()
    warm = hint = None
    for i, (flips, _) in enumerate(survivors):
        remaining = (end - cpu_now()) / (len(survivors) - i)
        if remaining <= 0:
            break
        end_query = cpu_now() + remaining
        formula = build(framed, origin ^ set(flips))
        filename = f"{packet_id}_{row['slot']}_{i}.proof.gz"
        proof_end = process_time() + 0.8 * (end_query - cpu_now())
        query, model = prove(formula.clauses, proof_end, PROOFS / filename)
        query["flips"] = flips
        row["queries"].append(query)
        if query["status"] == "UNSAT_CANDIDATE":
            query["formula_sha256"] = formula_hash(formula.clauses)
            query["check"] = proof_check(formula, query, end_query)
            if query["check"]["status"] == "UNSAT":
                removed.add(flips)
        elif model is not None and cpu_now() < end_query:
            candidate = decode(formula, model)
            exact = has_full_trace(framed, candidate)
            if cpu_now() < end_query:
                query.update(model=candidate, exact_trace=exact)
                if hint is None:
                    hint = candidate
                if exact:
                    warm = candidate
                    break
    row.update(removed=sorted(removed), filter_cpu=cpu_now() - started)
    return [(flips, masks) for flips, masks in survivors if flips not in removed], warm, hint


def survivor_rules(formula, clauses, tapes, pair, kept, origin):
    """Retain the disjunction of all certified survivors, including unqueried ones."""
    framed = scope(tapes, pair)
    largest = max(abs(lit) for clause in clauses for lit in clause)
    selectors = tuple(range(largest + 1, largest + 1 + len(kept)))
    rules = [selectors]
    for selector, (flips, masks) in zip(selectors, kept, strict=True):
        members = origin ^ set(flips)
        rules.extend((-selector, bits[0] if g in members else -bits[0]) for g, bits in formula.glyphs.items())
        for panel, options, mask in zip(formula.panels, framed, masks, strict=True):
            allowed = {phase for index, (phase, _) in enumerate(options) if 1 << index & mask}
            rules.extend((-selector, -tape.gate) for tape in panel
                         if tape.gate is not None and tape.phase not in allowed)
    return rules


def lift_with_preference(clauses, hint, deadline):
    """W298's MiniSat22 configuration, with preferred initial literal polarities."""
    began = process_time()
    if began >= deadline:
        return None, 0, "UNKNOWN"
    with Minisat22(bootstrap_with=clauses) as kernel:
        kernel.set_phases(hint)
        verdict = None
        while process_time() < deadline:
            kernel.conf_budget(128)
            kernel.prop_budget(15_000)
            verdict = kernel.solve_limited()
            if verdict is not None:
                break
        model = kernel.get_model() if verdict is True else None
    elapsed = process_time() - began
    if process_time() > deadline:
        return None, elapsed, "UNKNOWN"
    return model, elapsed, {True: "SAT", False: "UNSAT_CANDIDATE", None: "UNKNOWN"}[verdict]


def run_arm(packet, tapes, rows, ranked, proposal_cpu, method):
    start, wall = cpu_now(), perf_counter()
    end = start + min(PROPOSER_CAP, max(0, PACKET_CAP - proposal_cpu))
    lifts, picked = [], None
    if not ranked:
        return {"id": packet["id"], "rows": rows, "lifts": lifts, "full": picked,
                "cpu": proposal_cpu, "lift_cpu": 0.0, "wall": 0.0}
    formula = assemble_links(tapes)
    for i, (slot, pair, candidate) in enumerate(ranked):
        allowance = max(0, end - cpu_now()) / (len(ranked) - i)
        limit = cpu_now() + allowance
        row = {"slot": slot, "pair": pair, "allowance": allowance}
        lifts.append(row)
        clauses = [*formula.clauses, *branch_rules(formula, MODE, pair), *neighborhood(formula, candidate)]
        origin = reference(candidate)
        warm = hint = None
        if method == "coupled":
            kept, warm, hint = coupled_filter(tapes, row, origin, limit - allowance / 2, packet["id"])
            if kept == []:
                row.update(status="RADIUS_PRUNED", cpu=0.0)
                continue
            if kept is not None:
                clauses.extend(survivor_rules(formula, clauses, tapes, pair, kept, origin))
        model = None
        if warm is not None and cpu_now() < limit:
            assumptions = formula.assumptions(dict(warm["chart"]), warm["phases"])
            model, cost, status = solve(clauses, assumptions, process_time() + min(0.25, limit - cpu_now()))
            row.update(warm_status=status, warm_cpu=cost)
        if model is not None:
            row.update(cpu=0.0, status="SAT")
        else:
            deadline = process_time() + max(0, limit - cpu_now())
            if hint is not None:
                polarities = formula.assumptions(dict(hint["chart"]), hint["phases"])
                model, cost, status = lift_with_preference(clauses, polarities, deadline)
            else:
                model, cost, status = solve(clauses, [], deadline)
            row.update(cpu=cost, status=status)
        if model is None:
            continue
        witness = link_witness(formula, model, tapes)
        evidence = full(witness, tapes, MODE, pair)
        changes = sum((dict(witness["chart"])[g] == 0) != (g in origin) for g in LABELS)
        if changes > 2:
            raise ValueError("a full lift left the frozen Hamming radius")
        if cpu_now() <= end:
            picked = {"slot": slot, "pair": pair, "witness": witness, "emission": evidence,
                      "chart_changes": changes}
            break
        row["status"] = "LATE_WITNESS"
        if method == "baseline" and cpu_now() >= end:
            break
    lift_cpu = cpu_now() - start
    return {"id": packet["id"], "rows": rows, "lifts": lifts, "full": picked,
            "cpu": proposal_cpu + lift_cpu, "lift_cpu": lift_cpu, "wall": perf_counter() - wall}


def search(packet, reverse=False):
    start, wall = cpu_now(), perf_counter()
    tapes = prior.make_tapes(packet["bodies"], CHOICES)
    rows, ranked = propose(packet, tapes, start)
    proposal_cpu, proposal_wall = cpu_now() - start, perf_counter() - wall
    order = METHODS[::-1] if reverse else METHODS
    result = {method: run_arm(packet, tapes, rows, ranked, proposal_cpu, method) for method in order}
    # Store the shared proposal transcript once.
    for method in METHODS:
        result[method].pop("rows")
    return {"id": packet["id"], "proposals": rows, "proposal_cpu": proposal_cpu, "proposal_wall": proposal_wall,
            **result}
