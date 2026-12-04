"""Certify a necessary one-class count projection without selecting any deal chart."""

import argparse
import gzip
import hashlib
import itertools
import tempfile
from collections import Counter
from functools import lru_cache
from threading import Timer
from time import perf_counter

from pysat.solvers import Glucose42, Minisat22

from replay import no_adjacent_words, physical_eyes, read
from screen import GENERATED, RESULTS, w049, write_json

PHASES = range(3)
tempfile.tempdir = str(GENERATED)


@lru_cache(maxsize=256)
def normalized_encoding(pattern, target):
    positive = {tuple(dict.fromkeys(subset)) for subset in
                itertools.combinations(pattern, len(pattern) - target + 1)}
    negative = {tuple(dict.fromkeys(-value for value in subset)) for subset in
                itertools.combinations(pattern, target + 1)}
    clauses = tuple(sorted(positive | negative))
    # Independently check all assignments to the underlying (possibly repeated) variables.
    for values in itertools.product((False, True), repeat=max(map(abs, pattern))):
        def holds(literal):
            return values[abs(literal) - 1] == (literal > 0)

        exact = sum(holds(value) for value in pattern) == target
        encoded = all(any(holds(literal) for literal in clause) for clause in clauses)
        if exact != encoded:
            raise ValueError(f"wrong multiplicity encoding: {pattern}/{target}")
    return clauses


def exact_signed(literals, target):
    variables = [*dict.fromkeys(map(abs, literals))]
    index = {abs(value): i for i, value in enumerate(variables, start=1)}
    pattern = tuple(index[abs(value)] if value > 0 else -index[abs(value)] for value in literals)
    clauses = normalized_encoding(pattern, target)
    return [tuple(variables[lit - 1] if lit > 0 else -variables[-lit - 1] for lit in clause)
            for clause in clauses]


def body_tapes(bodies, phase, trim=24):
    return [[body[start:start+3] for start in range(trim + phase, len(body) - 2, 3)]
            for body in bodies]


def choose_anchor(tapes):
    frequencies = Counter(g for tape in tapes for triple in tape for g in triple)
    return min(frequencies, key=lambda g: (-frequencies[g], g))


def encode(tapes, anchored=True):
    glyphs = sorted({g for tape in tapes for triple in tape for g in triple})
    membership = {g: i for i, g in enumerate(glyphs, start=1)}
    nvars = len(glyphs)
    clauses = []
    anchor = choose_anchor(tapes) if anchored else None
    if anchored:
        clauses.append((membership[anchor],))
    states_by_body = []
    for tape in tapes:
        states = range(nvars + 1, nvars + len(tape) + 2)
        states_by_body.append(states)
        nvars += len(states)
        for width in (1, 2):
            for start in range(len(tape) - width + 1):
                members = tuple(membership[g] for triple in tape[start:start+width] for g in triple)
                literals = members + (states[start + width], -states[start])
                clauses.extend(exact_signed(literals, width + 1))
    return list(dict.fromkeys(clauses)), nvars, membership, states_by_body, anchor


def exact_tape(tape, assigned, incoming):
    current = incoming
    for triple in tape:
        current += 1 - sum(g in assigned for g in triple)
        if current not in (0, 1):
            return False
    return True


def prefix_witness(tape, assigned, incoming):
    current_count = 0
    for prefix, triple in enumerate(tape, start=1):
        current_count += sum(g in assigned for g in triple)
        if current_count - prefix not in (incoming - 1, incoming):
            return False
    return True


def audit_sat(tapes, positive, membership, states_by_body, anchor):
    members = {g for g, variable in membership.items() if variable in positive}
    if anchor not in members:
        raise ValueError("projected answer omits anchor")
    for tape, states in zip(tapes, states_by_body):
        for i, triple in enumerate(tape):
            required = 1 + (states[i] in positive) - (states[i + 1] in positive)
            if sum(g in members for g in triple) != required:
                raise ValueError("model violates literal three-cell count")
        if not prefix_witness(tape, members, states[0] in positive):
            raise ValueError("projected model failed prefix replay")
    return len(members)


def proof_verify(clauses, proof, limit):
    start = perf_counter()
    additions, deletions = 0, 0
    with Minisat22(bootstrap_with=clauses) as kernel:
        for line in proof:
            if perf_counter() - start > limit:
                return None
            fields = line.split()
            if not fields:
                continue
            if fields[0] == "d":
                deletions += 1
                continue
            literals = [int(x) for x in fields]
            if literals[-1] != 0 or 0 in literals[:-1]:
                raise ValueError("malformed Glucose proof line")
            clause = literals[:-1]
            permissible, _ = kernel.propagate(assumptions=[-literal for literal in clause])
            if permissible:
                raise ValueError(f"unverified reverse-unit proof addition {additions + 1}")
            additions += 1
            if not clause:
                return {"additions": additions, "deletions_ignored": deletions,
                        "seconds": perf_counter() - start}
            kernel.add_clause(clause)
        permissible, _ = kernel.propagate()
        if not permissible:
            return {"additions": additions, "deletions_ignored": deletions,
                    "root_conflict": True, "seconds": perf_counter() - start}
    raise ValueError("proof lacked a verified empty clause")


def retain_proof(name, proof):
    stream = ("\n".join(proof) + "\n").encode()
    payload = gzip.compress(stream, compresslevel=3, mtime=0)
    path = GENERATED / f"{name}.rup.gz"
    path.write_bytes(payload)
    return {"file": str(path.relative_to(GENERATED.parent.parent)), "bytes": len(payload),
            "sha256": hashlib.sha256(payload).hexdigest(),
            "uncompressed_sha256": hashlib.sha256(stream).hexdigest()}


def certify(clauses, names, name, solve_limit, proof_limit, audit, proof_checker=None):
    start = perf_counter()
    formula_bytes = "".join(" ".join(map(str, clause)) + " 0\n" for clause in clauses).encode()
    row = {"variables": names, "clauses": len(clauses),
           "formula_sha256": hashlib.sha256(formula_bytes).hexdigest()}
    with Glucose42(bootstrap_with=clauses, with_proof=True) as solver:
        solve_start = perf_counter()
        timer = Timer(solve_limit, solver.interrupt)
        timer.start()
        try:
            verdict = solver.solve_limited(expect_interrupt=True)
        finally:
            timer.cancel()
            timer.join()
        row["solver_seconds"] = perf_counter() - solve_start
        row["stats"] = solver.accum_stats()
        if verdict is None:
            row["status"] = "UNKNOWN"
        elif verdict:
            model = solver.get_model()
            row.update(audit({v for v in model if v > 0}))
            row["status"] = "SAT"
        else:
            proof = solver.get_proof()
            row["certificate"] = retain_proof(name, proof)
            if proof_checker is None:
                check = proof_verify(clauses, proof, proof_limit)
                verified = check is not None
            else:
                check = proof_checker(clauses, names, GENERATED / f"{name}.rup.gz", proof_limit)
                verified = check["status"] == "UNSAT"
            row["verification"] = check
            row["status"] = "UNSAT" if verified else "UNKNOWN"
    row["seconds"] = perf_counter() - start
    return row


def model_shadow(tapes, name, solve_limit, proof_limit, plant_chart=None):
    start = perf_counter()
    clauses, names, members, states, anchor = encode(tapes)
    if plant_chart is not None:
        true_members = {g for g in members if plant_chart[g] == plant_chart[anchor]}
        if not all(any(exact_tape(tape, true_members, bit) for bit in (0, 1)) for tape in tapes):
            raise ValueError("legal plant failed its declared anchored projection")

    def audit(positive):
        return {"observed_members": audit_sat(tapes, positive, members, states, anchor)}

    row = certify(clauses, names, name, solve_limit, proof_limit, audit)
    return {**row, "anchor": anchor, "seconds": perf_counter() - start}


def independent_lp(tapes, limit):
    import numpy as np
    from scipy.optimize import Bounds, LinearConstraint, milp
    from scipy.sparse import lil_matrix

    frequencies = Counter(label for body in tapes for triple in body for label in triple)
    labels = sorted(frequencies)
    anchor = sorted(labels, key=lambda g: (-frequencies[g], g))[0]
    index = {label: i for i, label in enumerate(labels)}
    width = len(labels) + len(tapes)
    height = sum(map(len, tapes))
    matrix = lil_matrix((height, width))
    low = np.zeros(height)
    high = np.zeros(height)
    i = 0
    for body_index, body in enumerate(tapes):
        counts = Counter()
        for prefix, triple in enumerate(body, start=1):
            counts.update(triple)
            for g, count in counts.items():
                matrix[i, index[g]] = count
            matrix[i, len(labels) + body_index] = -1
            low[i] = prefix - 1
            high[i] = prefix
            i += 1
    lower = np.zeros(width)
    lower[index[anchor]] = 1
    start = perf_counter()
    result = milp(np.zeros(width), integrality=np.ones(width), bounds=Bounds(lower, np.ones(width)),
                  constraints=LinearConstraint(matrix.tocsc(), low, high), options={"time_limit": limit})
    status = {0: "SAT", 1: "UNKNOWN", 2: "UNSAT"}.get(result.status, "UNKNOWN")
    if result.x is not None:
        bits = [int(round(value)) for value in result.x]
        members = {label for label, i in index.items() if bits[i]}
        if anchor not in members or not all(prefix_witness(tape, members, bits[len(labels) + i])
                                             for i, tape in enumerate(tapes)):
            raise ValueError("MILP candidate fails exact count replay")
        status = "SAT"
    return {"status": status, "optimizer_status": int(result.status), "start_anchor": anchor,
            "seconds": perf_counter() - start}


def tiny():
    start = perf_counter()
    summary = Counter()
    seen = {}

    def pattern_of(word):
        first = {glyph: index for index, glyph in enumerate(dict.fromkeys(word))}
        return tuple(first[glyph] for glyph in word)

    for length in (3, 6, 9):
        for word in no_adjacent_words(length):
            pattern = pattern_of(word)
            tapes = body_tapes([pattern], 0, trim=0)
            for anchor_rule in (False, True):
                key = pattern, anchor_rule
                if key not in seen:
                    clauses, _, member, states, anchor = encode(tapes, anchored=anchor_rule)
                    eligible = False
                    keys = tuple(member)
                    for choice in itertools.product((0, 1), repeat=len(keys)):
                        active = {g for g, selected in zip(keys, choice) if selected}
                        if anchor_rule and anchor not in active:
                            continue
                        for initial in (0, 1):
                            literal = exact_tape(tapes[0], active, initial)
                            if literal != prefix_witness(tapes[0], active, initial):
                                raise ValueError("literal count and prefix witnesses disagree")
                            if literal:
                                eligible = True
                            summary["band_comparisons"] += 1
                    with Glucose42(bootstrap_with=clauses) as solver:
                        got = solver.solve()
                        if got != eligible:
                            raise ValueError("small cases disagree with exhaustive members")
                    if not got and summary["checked_proofs"] < 8:
                        with Glucose42(bootstrap_with=clauses, with_proof=True) as solver:
                            if solver.solve() is not False:
                                raise ValueError("small proof solver differs")
                            check = proof_verify(clauses, solver.get_proof(), 1)
                            if check is None:
                                raise ValueError("small proof verification timed out")
                            summary["checked_proofs"] += 1
                    seen[key] = eligible
                summary.update(queries=1, eligible=int(seen[key]))
    write_json(RESULTS, "shadow_tiny.json", {
        **summary, "unique_formulas": len(seen), "seconds": perf_counter() - start,
        "signed_patterns": normalized_encoding.cache_info().currsize,
    })


def main(mode):
    start = perf_counter()
    if mode == "synthetic":
        generator = w049()
        pairs = [generator.generate_pair(i) for i in range(203200, 203212)]
        tasks = [(f"{packet['index']}_{arm}", p, body_tapes(packet[arm]["bodies"], p),
                  packet["chart"] if arm == "plant" and p == packet["phase"] else None,
                  p == packet["phase"])
                 for packet in pairs for arm in ("plant", "null") for p in PHASES]
    else:
        eyes, _ = physical_eyes()
        tasks = [("eyes", p, body_tapes(eyes, p), None, False) for p in PHASES]
    rows = []
    total = Counter()
    for name, phase, tapes, chart, true_phase in tasks:
        if mode == "eyes_prefix":
            output = independent_lp(tapes, 90)
        else:
            seconds, replay = (18, 90) if mode == "eyes" else (8, 30)
            output = model_shadow(tapes, f"shadow_{name}_phase{phase}", seconds, replay, chart)
        row = {"packet": name, "phase": phase, "generating_phase": true_phase, **output}
        if chart is not None and row["status"] == "UNSAT":
            raise ValueError("generator's legal chart contradicted an exact result")
        total.update([row["status"]])
        rows.append(row)
        print(name, phase, row["status"], round(row["seconds"], 3), flush=True)
        write_json(RESULTS, f"shadow_{mode}.json", {"planned": len(tasks), "results": rows,
                                                   "total": total, "seconds": perf_counter() - start})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=("eyes", "synthetic", "eyes_prefix", "tiny"))
    args = parser.parse_args()
    if args.target == "tiny":
        tiny()
    else:
        main(args.target)
