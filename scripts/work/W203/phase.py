"""Test phase-sharing assumptions and localize exact single-class contradictions."""

import argparse
import itertools
from collections import Counter
from random import Random
from threading import Timer
from time import perf_counter

from pysat.solvers import Glucose42, Minisat22

from replay import physical_eyes, read
from screen import NAMES, RESULTS, w049, write_json
from shadow import (PHASES, audit_sat, body_tapes, certify, choose_anchor, exact_signed, exact_tape,
                    prefix_witness)

ANCHOR = 64
ALL = tuple(range(9))


def assemble(bodies, labels, anchor, groups, phases, trim=24, known=None, allow_omission=False):
    """Groups contain body indexes. Each group admits one member of phases."""
    glyph_vars = {g: i for i, g in enumerate(labels, start=1)}
    clauses = [(glyph_vars[anchor],)]
    next_var = len(labels) + 1
    gates = {body: {} for body in range(len(bodies))}
    for group in groups:
        if len(phases) == 1:
            for body in group:
                gates[body][phases[0]] = None
            continue
        variables = []
        for phase in phases:
            for body in group:
                gates[body][phase] = next_var
            variables.append(next_var)
            next_var += 1
        clauses.extend(exact_signed(tuple(variables), 1))
    omissions = []
    if allow_omission:
        omissions = list(range(next_var, next_var + len(bodies)))
        next_var += len(bodies)
        clauses.extend(exact_signed(tuple(omissions), 1))
    details = []
    for body, glyphs in enumerate(bodies):
        choices = []
        for phase, gate in sorted(gates[body].items()):
            tape, = body_tapes([glyphs], phase, trim)
            states = range(next_var, next_var + len(tape) + 1)
            next_var = states.stop
            for width in (1, 2):
                for start in range(len(tape) - width + 1):
                    members = tuple(glyph_vars[g] for triple in tape[start:start+width] for g in triple)
                    rules = exact_signed(members + (states[start+width], -states[start]), width + 1)
                    guards = () if gate is None else (-gate,)
                    if omissions:
                        guards += (omissions[body],)
                    clauses.extend(guards + rule for rule in rules)
            choices.append((phase, gate, tape, states))
        details.append(choices)

    def verify(positive):
        chosen = [[(phase, tape, states) for phase, gate, tape, states in options
                   if gate is None or gate in positive] for options in details]
        if any(len(choices) != 1 for choices in chosen):
            raise ValueError("gated model did not select exactly one phase per body")
        phases_used = [choices[0][0] for choices in chosen]
        if any(len({phases_used[i] for i in group}) != 1 for group in groups):
            raise ValueError("model violates phase-sharing group")
        skipped = [i for i, bit in enumerate(omissions) if bit in positive]
        if allow_omission and len(skipped) != 1:
            raise ValueError("the combined phase selector did not omit exactly one body")
        retained = [choices[0] for i, choices in enumerate(chosen) if i not in skipped]
        tapes = [tape for _, tape, _ in retained]
        states = [carry for _, _, carry in retained]
        size = audit_sat(tapes, positive, glyph_vars, states, anchor)
        result = {"phases": phases_used, "observed_members": size}
        if omissions:
            result["omitted"] = skipped
        return result

    if known is not None:
        planted_phases, members = known
        positive = {glyph_vars[g] for g in members}
        for planted_phase, alternatives in zip(planted_phases, details):
            gate, tape, states = next((gate, tape, states) for p, gate, tape, states in alternatives
                                      if p == planted_phase)
            if gate is not None:
                positive.add(gate)
            current = next(initial for initial in (0, 1) if exact_tape(tape, members, initial))
            if current:
                positive.add(states[0])
            for i, triple in enumerate(tape, start=1):
                current += 1 - sum(g in members for g in triple)
                if current:
                    positive.add(states[i])
        verify(positive)
        if not all(any((abs(value) in positive) == (value > 0) for value in clause) for clause in clauses):
            raise ValueError("the supplied mixed-phase planted assignment violates a gated clause")
    return list(dict.fromkeys(clauses)), next_var - 1, verify


def groupings(size, kind):
    if kind == "side":
        return (tuple(range(0, size, 2)), tuple(range(1, size, 2)))
    if kind == "body":
        return tuple((i,) for i in range(size))
    return (tuple(range(size)),)


def tiny_packets():
    rng = Random(2030404)
    for _ in range(384):
        bodies = []
        for _ in range(2):
            length = 3 * rng.randint(1, 4) + rng.randrange(3)
            body = [rng.randrange(4)]
            for _ in range(length - 1):
                body.append(rng.choice([g for g in range(4) if g != body[-1]]))
            bodies.append(body)
        yield bodies


def run_tiny():
    began = perf_counter()
    tallies = Counter()
    for bodies in tiny_packets():
        for groups in (groupings(2, "body"), groupings(2, "common")):
            options = itertools.product(PHASES, repeat=len(groups))
            legal = False
            for phase_choices in options:
                chosen = [None] * 2
                for group, phase in zip(groups, phase_choices):
                    for body in group:
                        chosen[body] = phase
                tapes = [body_tapes([body], phase, trim=0)[0] for body, phase in zip(bodies, chosen)]
                for sequence in itertools.product((0, 1), repeat=3):
                    members = {0, *[g for g, included in enumerate(sequence, start=1) if included]}
                    if all(any(exact_tape(tape, members, initial) for initial in (0, 1)) for tape in tapes):
                        legal = True
                    tallies["explicit_vectors"] += 1
            clause, _, auditor = assemble(bodies, tuple(range(4)), 0, groups, list(PHASES), trim=0)
            with Glucose42(bootstrap_with=clause) as solver:
                outcome = solver.solve()
                if outcome != legal:
                    raise ValueError("gated and explicit phase search disagree")
                if outcome:
                    auditor({v for v in solver.get_model() if v > 0})
            tallies.update(formulas=1, **{"SAT" if legal else "UNSAT": 1})
    write_json(RESULTS, "phase_tiny.json", {**tallies, "seconds": perf_counter() - began})



def joint_omission():
    from rup_replay import check

    began = perf_counter()
    tallies = Counter()
    fixture = [[0, 1] * 7, [1, 0] * 7]
    for bodies in itertools.chain(tiny_packets(), [fixture]):
        legal = False
        for omit, p in itertools.product((0, 1), PHASES):
            kept = bodies[1 - omit]
            tape, = body_tapes([kept], p, trim=0)
            for chosen in itertools.product((0, 1), repeat=3):
                members = {0, *[g for g, included in enumerate(chosen, start=1) if included]}
                legal |= any(exact_tape(tape, members, initial) for initial in (0, 1))
                tallies["explicit_retained_phase_cases"] += 1
        clauses, _, auditor = assemble(bodies, range(4), 0, groupings(len(bodies), "body"),
                                       list(PHASES), trim=0, allow_omission=True)
        with Glucose42(bootstrap_with=clauses) as solver:
            got = solver.solve()
            if got != legal:
                raise ValueError("joint omission gating differs from literal inspection")
            if got:
                auditor({v for v in solver.get_model() if v > 0})
        if bodies is fixture and legal:
            raise ValueError("all-phase alternating fixture survived")
        tallies.update(queries=1, **{"SAT" if legal else "UNSAT": 1})
    write_json(RESULTS, "phase_joint_tiny.json", {**tallies, "seconds": perf_counter() - began})

    bodies, _ = physical_eyes()
    labels = sorted({glyph for body in bodies for glyph in body})
    clauses, names, auditor = assemble(bodies, labels, ANCHOR, groupings(len(bodies), "body"),
                                       list(PHASES), allow_omission=True)
    row = certify(clauses, names, "phase_joint_omission", 240, 360, auditor, proof_checker=check)
    write_json(RESULTS, "phase_joint_omission.json", {"results": [row], "seconds": perf_counter() - began})
    print("joint", row["status"], round(row["seconds"], 3), flush=True)




def joint_witness():
    began = perf_counter()
    bodies, _ = physical_eyes()
    labels = sorted({glyph for body in bodies for glyph in body})
    rows = []
    order = sorted(ALL, key=lambda i: (-len(bodies[i]), i))
    for omitted in order:
        indices = [i for i in ALL if i != omitted]
        retained = [bodies[i] for i in indices]
        clauses, nvars, auditor = assemble(retained, labels, ANCHOR,
                                           groupings(len(retained), "body"), list(PHASES))
        started = perf_counter()
        row = {"omitted": NAMES[omitted], "retained": [NAMES[i] for i in indices],
               "variables": nvars, "clauses": len(clauses)}
        with Minisat22(bootstrap_with=clauses) as solver:
            timer = Timer(60, solver.interrupt)
            timer.start()
            try:
                guess = solver.solve_limited(expect_interrupt=True)
            finally:
                timer.cancel()
                timer.join()
            if guess is True:
                positive = {value for value in solver.get_model() if value > 0}
                if not all(any((abs(value) in positive) == (value > 0) for value in clause)
                           for clause in clauses):
                    raise ValueError("the omission witness violates its fixed signed clauses")
                row.update(status="SAT", **auditor(positive))
            else:
                row["status"] = "CAP" if guess is None else "UNCHECKED_UNSAT"
        row["seconds"] = perf_counter() - started
        rows.append(row)
        write_json(RESULTS, "phase_joint_witness.json", {"results": rows, "seconds": perf_counter() - began})
        print(row["omitted"], row["status"], round(row["seconds"], 3), flush=True)
        if row["status"] == "SAT":
            break



def eye_queries():
    began = perf_counter()
    bodies, _ = physical_eyes()
    labels = sorted({g for body in bodies for g in body})
    rows = []
    for kind in ("side", "body"):
        groups = groupings(len(bodies), kind)
        clauses, nvars, auditor = assemble(bodies, labels, ANCHOR, groups, list(PHASES))
        row = certify(clauses, nvars, f"phase_eyes_{kind}", 120, 180, auditor)
        rows.append({"kind": kind, "phase_vectors": 3 ** len(groups), **row})
        write_json(RESULTS, "phase_eyes.json", {"results": rows, "seconds": perf_counter() - began})
        print(kind, row["status"], round(row["seconds"], 3), flush=True)


def panel_subsets():
    began = perf_counter()
    bodies, _ = physical_eyes()
    labels = sorted({g for body in bodies for g in body})
    results, cores = {}, []
    for phase in PHASES:
        def query(kept):
            indices = tuple(sorted(kept))
            suffix = "".join(str(i + 1) for i in indices)
            name = f"panel_phase{phase}_{suffix}"
            if name in results:
                return results[name]["status"]
            selection = [bodies[i] for i in indices]
            clauses, nvars, auditor = assemble(selection, labels, ANCHOR,
                                                groupings(len(selection), "common"), [phase])
            row = certify(clauses, nvars, name, 8, 30, auditor)
            results[name] = {"phase": phase, "members": [NAMES[i] for i in indices], **row}
            print(name, row["status"], round(row["seconds"], 3), flush=True)
            return row["status"]

        for excluded in ALL:
            query(set(ALL) - {excluded})
        for order in (ALL, tuple(reversed(ALL))):
            selected = set(ALL)
            for excluded in order:
                if query(selected - {excluded}) == "UNSAT":
                    selected.remove(excluded)
            boundary = {NAMES[i]: query(selected - {i}) for i in sorted(selected)}
            cores.append({"phase": phase, "order": "natural" if order == ALL else "reverse",
                          "members": [NAMES[i] for i in sorted(selected)], "boundary": boundary})
        write_json(RESULTS, "phase_subsets.json", {"results": results, "cores": cores,
                                                 "seconds": perf_counter() - began})



def pair_deletions():
    began = perf_counter()
    bodies, _ = physical_eyes()
    labels = sorted({g for body in bodies for g in body})
    earlier = read(RESULTS / "phase_subsets.json")["results"]
    solved = {name: row for name, row in earlier.items() if row["status"] == "UNSAT"}
    new = {}
    sweep = []
    for phase in PHASES:
        for omitted in itertools.combinations(ALL, 2):
            kept = [i for i in ALL if i not in omitted]
            retained = [NAMES[i] for i in kept]
            omitted_names = [NAMES[i] for i in omitted]
            applicable = [(len(row["members"]), name) for name, row in solved.items()
                          if row["phase"] == phase and set(row["members"]) <= set(retained)]
            summary = {"phase": phase, "omitted": omitted_names, "members": retained}
            if applicable:
                _, source = min(applicable)
                summary.update(status="UNSAT", via="containment", source=source)
            else:
                selection = [bodies[i] for i in kept]
                clauses, nvars, auditor = assemble(selection, labels, ANCHOR,
                                                    groupings(len(selection), "common"), [phase])
                name = f"pair_deletion_phase{phase}_" + "".join(str(i + 1) for i in kept)
                row = certify(clauses, nvars, name, 12, 45, auditor)
                new[name] = {**summary, **row}
                if row["status"] == "UNSAT":
                    solved[name] = new[name]
                summary.update(status=row["status"], via="query", source=name)
                print(name, row["status"], round(row["seconds"], 3), flush=True)
            sweep.append(summary)
        write_json(RESULTS, "phase_pair_deletions.json", {
            "new_proofs": new, "sweep": sweep, "seconds": perf_counter() - began,
        })
    for test in sweep:
        if test["via"] == "containment":
            parent = solved[test["source"]]
            parent_indices = {NAMES.index(name) for name in parent["members"]}
            omitted_indices = {NAMES.index(name) for name in test["omitted"]}
            if parent["status"] != "UNSAT" or test["phase"] != parent["phase"] or parent_indices & omitted_indices:
                raise ValueError("the claimed inherited proof uses a deleted body or another phase")




def tail_trims():
    began = perf_counter()
    bodies, _ = physical_eyes()
    labels = sorted({g for body in bodies for g in body})
    results, boundaries = [], []
    for phase in PHASES:
        statuses = {24: "UNSAT"}
        def query(trim):
            if trim in statuses:
                return
            larger_unsat = [t for t, verdict in statuses.items() if verdict == "UNSAT" and t > trim]
            smaller_sat = [t for t, verdict in statuses.items() if verdict == "SAT" and t < trim]
            if larger_unsat:
                row = {"status": "UNSAT", "inferred_from_trim": min(larger_unsat)}
            elif smaller_sat:
                row = {"status": "SAT", "inferred_from_trim": max(smaller_sat)}
            else:
                clauses, nvars, auditor = assemble(bodies, labels, ANCHOR,
                                                    groupings(len(bodies), "common"), [phase], trim)
                row = certify(clauses, nvars, f"trim_phase{phase}_body{trim}", 12, 45, auditor)
            statuses[trim] = row["status"]
            results.append({"phase": phase, "trim": trim, **row})
            print(phase, trim, row["status"], round(row.get("seconds", 0), 3), flush=True)

        for trim in (36, 48, 60, 72):
            query(trim)
        last_bad = max(t for t, status in statuses.items() if status == "UNSAT")
        legal = [t for t, status in statuses.items() if status == "SAT"]
        if legal:
            for trim in range(last_bad + 3, min(legal), 3):
                query(trim)
        last_bad = max(t for t, status in statuses.items() if status == "UNSAT")
        legal = [t for t, status in statuses.items() if status == "SAT"]
        first_legal = min(legal, default=None)
        if first_legal is not None and last_bad >= first_legal:
            raise ValueError("the nested suffix decisions contradict monotonicity")
        boundaries.append({"phase": phase, "latest_UNSAT": last_bad, "earliest_SAT": first_legal,
                           "unknown": [t for t, status in sorted(statuses.items()) if status == "UNKNOWN"]})
        write_json(RESULTS, "phase_trims.json", {"results": results, "boundaries": boundaries,
                                               "seconds": perf_counter() - began})



def independent_lp(bodies, groups, limit):
    import numpy as np
    from scipy.optimize import Bounds, LinearConstraint, milp
    from scipy.sparse import lil_matrix

    labels = sorted({g for body in bodies for g in body})
    glyphs = {g: i for i, g in enumerate(labels)}
    tapes = {(i, p): body_tapes([body], p)[0] for i, body in enumerate(bodies) for p in PHASES}
    selectors = {(i, p): len(labels) + i * 3 + p for i in range(len(groups)) for p in PHASES}
    selector_base = len(labels) + 3 * len(groups)
    nvars = selector_base + len(tapes)
    nrows = len(groups) + 2 * sum(map(len, tapes.values()))
    matrix = lil_matrix((nrows, nvars))
    lower = np.full(nrows, -np.inf)
    upper = np.full(nrows, np.inf)
    rows = 0

    for group_index, group in enumerate(groups):
        for p in PHASES:
            matrix[rows, selectors[group_index, p]] = 1
        lower[rows] = upper[rows] = 1
        rows += 1
        for body_index in group:
            for p in PHASES:
                tape = tapes[body_index, p]
                initial = selector_base + 3 * body_index + p
                selector = selectors[group_index, p]
                counts = Counter()
                for width, triple in enumerate(tape, start=1):
                    counts.update(triple)
                    for g, count in counts.items():
                        matrix[rows, glyphs[g]] = count
                        matrix[rows + 1, glyphs[g]] = count
                    matrix[rows, initial] = matrix[rows + 1, initial] = -1
                    big = 2 * width + 1
                    matrix[rows, selector] = -big
                    matrix[rows + 1, selector] = big
                    lower[rows] = width - 1 - big
                    upper[rows + 1] = width + big
                    rows += 2
    bounds = np.zeros(nvars)
    bounds[glyphs[ANCHOR]] = 1
    began = perf_counter()
    result = milp(np.zeros(nvars), integrality=np.ones(nvars), bounds=Bounds(bounds, np.ones(nvars)),
                  constraints=LinearConstraint(matrix.tocsc(), lower, upper),
                  options={"time_limit": limit})
    status = {0: "SAT", 1: "UNKNOWN", 2: "UNSAT"}.get(result.status, "UNKNOWN")
    if result.x is not None:
        bits = [int(round(value)) for value in result.x]
        members = {g for g, variable in glyphs.items() if bits[variable]}
        if ANCHOR not in members:
            raise ValueError("prefix MILP model failed the anchor")
        for group_index, group in enumerate(groups):
            by_phase = [p for p in PHASES if bits[selectors[group_index, p]]]
            if len(by_phase) != 1:
                raise ValueError("prefix MILP model selected an invalid number of phases")
            p, = by_phase
            for body_index in group:
                initial = selector_base + 3 * body_index + p
                if not prefix_witness(tapes[body_index, p], members, bits[initial]):
                    raise ValueError("prefix MILP model failed literal recount")
        status = "SAT"
    return {"status": status, "optimizer_status": int(result.status),
            "seconds": perf_counter() - began}


def eye_prefix():
    began = perf_counter()
    bodies, _ = physical_eyes()
    rows = {}
    for kind in ("side", "body"):
        rows[kind] = independent_lp(bodies, groupings(len(bodies), kind), 120)
        print(kind, rows[kind], flush=True)
        write_json(RESULTS, "phase_eyes_prefix.json", {"results": rows,
                                                      "seconds": perf_counter() - began})


def synthetic():
    began = perf_counter()
    generator = w049()
    rows = []
    for i in range(6):
        packet = generator.generate_pair(203300 + i)
        rng = Random(203400000 + i)
        shifts = [rng.randrange(3) for _ in ALL]
        planted_phases = [(packet["phase"] - shift) % 3 for shift in shifts]
        for arm in ("plant", "null"):
            bodies = [body[shift:] for body, shift in zip(packet[arm]["bodies"], shifts)]
            labels = sorted({g for body in bodies for g in body})
            anchor = choose_anchor([[body[24:]] for body in bodies])
            if arm == "plant":
                true_members = {g for g in labels if packet["chart"][g] == packet["chart"][anchor]}
                for body, phase in zip(bodies, planted_phases):
                    tape, = body_tapes([body], phase)
                    if not any(exact_tape(tape, true_members, initial) for initial in (0, 1)):
                        raise ValueError("planted mixed-phase witness does not replay")
            clauses, nvars, auditor = assemble(bodies, labels, anchor, groupings(len(bodies), "body"),
                                                list(PHASES))
            row = certify(clauses, nvars, f"phase_{packet['index']}_{arm}", 24, 45, auditor)
            if arm == "plant" and row["status"] == "UNSAT":
                raise ValueError("gated search rejected a legal planted case")
            rows.append({"id": packet["index"], "arm": arm, "planted_phases": planted_phases,
                         "anchor": anchor, **row})
            print(packet["index"], arm, row["status"], round(row["seconds"], 3), flush=True)
            write_json(RESULTS, "phase_synthetic.json", {"results": rows,
                                                        "seconds": perf_counter() - began})


def planted_audit():
    began = perf_counter()
    generator = w049()
    rows = []
    for i in range(6):
        packet = generator.generate_pair(203300 + i)
        rng = Random(203400000 + i)
        shifts = [rng.randrange(3) for _ in ALL]
        bodies = [body[shift:] for body, shift in zip(packet["plant"]["bodies"], shifts)]
        phases = [(packet["phase"] - shift) % 3 for shift in shifts]
        labels = sorted({g for body in bodies for g in body})
        anchor = choose_anchor([[body[24:]] for body in bodies])
        members = {g for g in labels if packet["chart"][g] == packet["chart"][anchor]}
        clauses, nvars, _ = assemble(bodies, labels, anchor, groupings(len(bodies), "body"),
                                     list(PHASES), known=(phases, members))
        rows.append({"id": packet["index"], "clauses_verified": len(clauses), "variables": nvars,
                     "generating_phases": phases})
    write_json(RESULTS, "phase_planted_audit.json", {"results": rows, "seconds": perf_counter() - began})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=("eyes", "prefix", "subsets", "pair_deletions", "trims", "joint", "joint_witness", "synthetic", "planted_audit", "tiny"))
    args = parser.parse_args()
    {"eyes": eye_queries, "prefix": eye_prefix, "subsets": panel_subsets,
     "pair_deletions": pair_deletions, "trims": tail_trims, "joint": joint_omission, "joint_witness": joint_witness, "synthetic": synthetic,
     "planted_audit": planted_audit, "tiny": run_tiny}[args.target]()
