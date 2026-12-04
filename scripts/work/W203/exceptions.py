"""Measure exact lower bounds on the number of skipped deal transitions."""

import argparse
import itertools
from collections import Counter
from random import Random
from time import perf_counter

from pysat.solvers import Glucose42

from phase import ANCHOR
from replay import physical_eyes
from screen import RESULTS, w049, write_json
from shadow import PHASES, body_tapes, certify, choose_anchor, exact_signed, prefix_witness


def at_most(gates, budget, top):
    if budget >= len(gates):
        return [], top
    if budget == 0:
        return [(-gate,) for gate in gates], top
    previous = []
    clauses = []
    for gate in gates:
        count = min(len(previous) + 1, budget + 1)
        current = list(range(top + 1, top + count + 1))
        top += count
        clauses.append((-gate, current[0]))
        for by, prior in enumerate(previous):
            clauses.append((-prior, current[by]))
            if by + 1 < count:
                clauses.append((-gate, -prior, current[by + 1]))
        previous = current
    clauses.append((-previous[-1],))
    return clauses, top


def segments_fit(tape, members, missing, initial_states=None):
    """Use prefix sums in each retained segment; start each segment independently."""
    start = 0
    for end in (*sorted(missing), len(tape)):
        segment = tape[start:end]
        beginnings = (0, 1) if initial_states is None else (initial_states[start],)
        if not any(prefix_witness(segment, members, initial) for initial in beginnings):
            return False
        start = end + 1
    return True


def assemble(tapes, label_set, anchor, budget):
    glyphs = {g: i for i, g in enumerate(label_set, start=1)}
    clauses = [(glyphs[anchor],)]
    next_var = len(glyphs) + 1
    details = []
    all_gates = []
    for tape in tapes:
        gates = range(next_var, next_var + len(tape))
        next_var = gates.stop
        states = range(next_var, next_var + len(tape) + 1)
        next_var = states.stop
        details.append((gates, states))
        all_gates.extend(gates)
        for width in (1, 2):
            for start in range(len(tape) - width + 1):
                values = tuple(glyphs[g] for triple in tape[start:start+width] for g in triple)
                state_lits = (states[start+width], -states[start])
                omission = tuple(gates[start:start+width])
                for clause in exact_signed(values + state_lits, width + 1):
                    clauses.append(omission + clause)
    bound, nvars = at_most(all_gates, budget, next_var - 1)
    clauses.extend(bound)

    def verify(positive):
        members = {g for g, variable in glyphs.items() if variable in positive}
        if anchor not in members:
            raise ValueError("exception model omitted the anchor")
        omitted = []
        for body_index, (tape, (gates, states)) in enumerate(zip(tapes, details)):
            skipped = {i for i, variable in enumerate(gates) if variable in positive}
            initials = [variable in positive for variable in states]
            for i, triple in enumerate(tape):
                if i not in skipped:
                    required = 1 + initials[i] - initials[i + 1]
                    if sum(g in members for g in triple) != required:
                        raise ValueError("a retained equation fails literal replay")
            if not segments_fit(tape, members, skipped, initials):
                raise ValueError("exception model failed independent segment replay")
            omitted.extend((body_index, i) for i in sorted(skipped))
        if len(omitted) > budget:
            raise ValueError("too many omission bits set")
        return {"omissions": omitted, "observed_members": len(members)}

    return list(dict.fromkeys(clauses)), nvars, verify


def run_tiny():
    began = perf_counter()
    totals = Counter()
    for width in range(1, 9):
        variables = tuple(range(1, width + 1))
        for budget in range(width + 1):
            bound, _ = at_most(variables, budget, width)
            with Glucose42(bootstrap_with=bound) as solver:
                for bits in itertools.product((0, 1), repeat=width):
                    actual = solver.solve(assumptions=[v if bit else -v for v, bit in zip(variables, bits)])
                    if actual != (sum(bits) <= budget):
                        raise ValueError("the omission budget encoder disagrees with literal counts")
                    totals["counter_masks"] += 1
    rng = Random(2030405)
    for _ in range(256):
        length = rng.choice((2, 3)) * 3
        body = [rng.randrange(4)]
        for _ in range(length - 1):
            body.append(rng.choice([g for g in range(4) if g != body[-1]]))
        tape, = body_tapes([body], 0, trim=0)
        for budget in (0, 1, 2):
            clauses, _, auditor = assemble([tape], range(4), 0, budget)
            witness = False
            for bits in itertools.product((0, 1), repeat=3):
                members = {0, *[g for g, bit in enumerate(bits, start=1) if bit]}
                for skips in range(budget + 1):
                    for omitted in itertools.combinations(range(len(tape)), skips):
                        witness |= segments_fit(tape, members, omitted)
                        totals["literal_queries"] += 1
            with Glucose42(bootstrap_with=clauses) as solver:
                actual = solver.solve()
                if actual != witness:
                    raise ValueError("exception formula disagrees with direct enumeration")
                if actual:
                    auditor({v for v in solver.get_model() if v > 0})
            totals.update(queries=1, **{"SAT" if actual else "UNSAT": 1})
    write_json(RESULTS, "exceptions_tiny.json", {**totals, "seconds": perf_counter() - began})


def eyes():
    began = perf_counter()
    bodies, _ = physical_eyes()
    labels = sorted({glyph for body in bodies for glyph in body})
    rows = []
    for budget in (1, 2):
        for phase in PHASES:
            tapes = body_tapes(bodies, phase)
            clauses, nvars, auditor = assemble(tapes, labels, ANCHOR, budget)
            row = certify(clauses, nvars, f"exception_eyes_p{phase}_k{budget}", 150, 180, auditor)
            rows.append({"phase": phase, "budget": budget, **row})
            write_json(RESULTS, "exceptions_eyes.json", {"results": rows, "seconds": perf_counter() - began})
            print(phase, budget, row["status"], round(row["seconds"], 3), flush=True)


def minimum_lp(tapes, labels, anchor, limit):
    import numpy as np
    from scipy.optimize import Bounds, LinearConstraint, milp
    from scipy.sparse import lil_matrix

    membership = {g: i for i, g in enumerate(labels)}
    width = len(labels) + 2 * sum(map(len, tapes)) + len(tapes)
    height = 2 * sum(map(len, tapes))
    matrix = lil_matrix((height, width))
    lower = np.full(height, -np.inf)
    upper = np.full(height, np.inf)
    weights = np.zeros(width)
    rows, next_var = 0, len(labels)
    details = []
    for tape in tapes:
        states = range(next_var, next_var + len(tape) + 1)
        omissions = range(states.stop, states.stop + len(tape))
        next_var = omissions.stop
        details.append((states, omissions))
        for start, triple in enumerate(tape):
            for g, count in Counter(triple).items():
                matrix[rows, membership[g]] = count
                matrix[rows + 1, membership[g]] = count
            matrix[rows, states[start]] = matrix[rows + 1, states[start]] = -1
            matrix[rows, states[start + 1]] = matrix[rows + 1, states[start + 1]] = 1
            matrix[rows, omissions[start]] = 2
            matrix[rows + 1, omissions[start]] = -3
            lower[rows] = upper[rows + 1] = 1
            weights[omissions[start]] = 1
            rows += 2
    bounds = np.zeros(width)
    bounds[membership[anchor]] = 1
    began = perf_counter()
    result = milp(weights, integrality=np.ones(width), bounds=Bounds(bounds, np.ones(width)),
                  constraints=LinearConstraint(matrix.tocsc(), lower, upper),
                  options={"time_limit": limit})
    row = {"optimizer_status": int(result.status), "seconds": perf_counter() - began}
    if result.x is not None:
        bits = [int(round(value)) for value in result.x]
        members = {g for g, variable in membership.items() if bits[variable]}
        if anchor not in members:
            raise ValueError("optimizer witness lost the anchor")
        omitted = []
        for body_index, (tape, (states, gates)) in enumerate(zip(tapes, details)):
            skipped = {i for i, gate in enumerate(gates) if bits[gate]}
            initial = [bits[v] for v in states]
            if not segments_fit(tape, members, skipped, initial):
                raise ValueError("optimizer witness failed the independent prefix check")
            omitted.extend((body_index, i) for i in sorted(skipped))
        row.update(upper_bound=len(omitted), omissions=omitted, observed_members=len(members))
    return row


def eye_prefix():
    began = perf_counter()
    bodies, _ = physical_eyes()
    rows = []
    for phase in PHASES:
        tapes = body_tapes(bodies, phase)
        labels = sorted({g for body in bodies for g in body})
        row = minimum_lp(tapes, labels, ANCHOR, 90)
        rows.append({"phase": phase, **row})
        write_json(RESULTS, "exceptions_eyes_prefix.json",
                   {"results": rows, "seconds": perf_counter() - began})
        print(phase, rows[-1], flush=True)


def synthetic():
    began = perf_counter()
    rows = []
    generator = w049()
    for case in range(203500, 203508):
        packet = generator.generate_pair(case)
        phase, chart = packet["phase"], packet["chart"]
        changed = [list(body) for body in packet["plant"]["bodies"]]
        edits = []
        for budget in (0, 1, 2):
            if budget:
                body = changed[budget - 1]
                for start in range(24 + phase, len(body) - 2, 3):
                    a, b, c = body[start:start+3]
                    replacements = [g for g, cls in enumerate(chart) if cls != chart[b] and g not in (a, c)]
                    if replacements:
                        body[start + 1] = replacements[0]
                        edits.append((budget - 1, (start - 24 - phase) // 3))
                        break
            tapes = body_tapes(changed, phase)
            anchor = choose_anchor(tapes)
            members = {g for g, cls in enumerate(chart) if cls == chart[anchor]}
            for i, tape in enumerate(tapes):
                omitted = [start for body_index, start in edits if body_index == i]
                if not segments_fit(tape, members, omitted):
                    raise ValueError("matched edit has no planted projected witness")
            clauses, nvars, auditor = assemble(tapes, range(len(chart)), anchor, budget)
            row = certify(clauses, nvars, f"exception_{case}_k{budget}", 12, 12, auditor)
            if row["status"] == "UNSAT":
                raise ValueError("impossible rejected synthetic exception case")
            rows.append({"case": case, "budget": budget, "phase": phase, "edits": list(edits), **row})
            write_json(RESULTS, "exceptions_synthetic.json",
                       {"results": rows, "seconds": perf_counter() - began})
            print(case, budget, row["status"], round(row["seconds"], 3), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=("eyes", "prefix", "synthetic", "tiny"))
    args = parser.parse_args()
    {"eyes": eyes, "prefix": eye_prefix, "synthetic": synthetic, "tiny": run_tiny}[args.target]()
