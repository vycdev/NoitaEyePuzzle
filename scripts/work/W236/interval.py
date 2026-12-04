"""Lazy exact projection using disjoint mandatory cut intervals and shared membership."""

import argparse
from collections import Counter
import gzip
import hashlib
import itertools
import json
from time import perf_counter, process_time

from pysat.solvers import Glucose42

from model import (ANCHOR, Formula, GENERATED, NAMES, PHASES, RESULTS, band, check_rup,
                   cut_origin, digest_formula, exact_signed, replay_witness, solve, store_proof,
                   write_json)
from qualify import LABELS, options_for
from run import eye_inputs

CHART_CAP = 24_000
SOLVE_CAP = 120
REPLAY_CAP = 60


def scan(tape, members):
    """Emit the minimal same-sign windows and all cuts that can repair the tape."""
    windows = []
    previous = None
    for i, triple in enumerate(tape):
        step = sum(g in members for g in triple) - 1
        if step == 2:
            return [], [(i, i + 1, 1)]
        if step == 0:
            continue
        if previous is not None and previous[1] == step:
            windows.append((previous[0], i + 1, step))
        previous = i, step
    if not windows:
        return [None, *range(1, len(tape))], windows
    if len(windows) == 1:
        start, stop, _ = windows[0]
        return list(range(start + 1, stop)), windows
    return [], windows


def facts(tape, window, members, variables):
    first, end, sign = window
    counts = Counter(g for triple in tape[first:end] for g in triple)
    return tuple(sorted((variables[g] if sign > 0 else -variables[g])
                        for g in counts if (g in members) == (sign > 0)))


def phase_base(tapes):
    variables = {g: i for i, g in enumerate(LABELS, 1)}
    gates = {}
    top = len(variables)
    clauses = [(variables[ANCHOR],)]
    for panel, choices in enumerate(tapes):
        row = tuple(range(top + 1, top + len(choices) + 1))
        top += len(choices)
        clauses.extend(exact_signed(row, 1))
        for gate, (phase, tape) in zip(row, choices, strict=True):
            gates[panel, phase] = gate
            for triple in tape:
                clauses.append((-gate, *sorted({-variables[g] for g in triple})))
    return list(dict.fromkeys(clauses)), gates, variables, top


def replay_clause(tapes, gates, variables, record):
    """Audit the independent integer count required in each physical window."""
    panel, phase, windows = record
    tape = dict(tapes[panel])[phase]
    support = set()
    for first, end, sign, literals in windows:
        if not (0 <= first < end <= len(tape) and end - first >= 2 and sign in (-1, 1)):
            raise ValueError("invalid physical cut window")
        counts = Counter(g for triple in tape[first:end] for g in triple)
        viable = {sign * variables[g]: weight for g, weight in counts.items()}
        if len(set(literals)) != len(literals) or not set(literals) <= set(viable):
            raise ValueError("invalid count facts")
        required = (end - first + 2) if sign > 0 else (2 * (end - first) + 2)
        if sum(viable[lit] for lit in literals) < required:
            raise ValueError("facts do not force a cut within the window")
        support.update(literals)
    (start1, end1, *_), (start2, end2, *_) = windows
    if max(start1, start2) + 1 <= min(end1, end2) - 1:
        raise ValueError("the forced cut windows share an interior boundary")
    if any(-lit in support for lit in support):
        raise ValueError("the support facts cannot co-occur")
    return (-gates[panel, phase], *sorted(-lit for lit in support))


def learn_at(tapes, gates, variables, panel, phase, members, windows):
    tape = dict(tapes[panel])[phase]
    supporting = [(*window, facts(tape, window, members, variables)) for window in windows]
    pairs = []
    for left, right in itertools.combinations(supporting, 2):
        if left[1] <= right[0] + 1:
            pairs.append(([panel, phase, (left, right)], len(set(left[3]) | set(right[3]))))
    if not pairs:
        raise ValueError("invalid tape lacks disjoint offending windows")
    selected = sorted(pairs, key=lambda pair: (pair[1], pair[0]))[:3]
    for record, _ in selected:
        yield replay_clause(tapes, gates, variables, record), record


def witness(original, feasible, members, physical):
    phases, cuts = zip(*[choices[0] for choices in feasible], strict=True)
    chart = [(g, 0 if g in members else -1) for g in LABELS]
    selected = {"chart": chart, "phases": phases, "cuts": cuts}
    trace = replay_witness(original, selected, 1, LABELS)
    for panel, row in zip(physical, trace, strict=True):
        row["physical_cut"] = cut_origin(panel, row["phase"], row["cut"])
    return selected, trace


def audit():
    began = process_time()
    count = 0
    representatives = ((1, 1, 1), (0, 1, 1), (0, 0, 1), (0, 0, 0))
    chart = {0: 0, 1: -1}
    for size in range(7):
        for profile in itertools.product(range(4), repeat=size):
            tape = [representatives[c] for c in profile]
            cuts, windows = scan(tape, {0})
            assert cuts == options_for(tape, chart, 1)
            if not cuts and len(windows) > 1:
                tapes = [[(0, tape)]]
                for clause, record in learn_at(tapes, {(0, 0): 3}, {0: 1, 1: 2},
                                               0, 0, {0}, windows):
                    for values in itertools.product((False, True), repeat=2):
                        variant = {g for g, member in enumerate(values) if member}
                        if all((lit > 0) != (abs(lit) - 1 in variant) for lit in clause[1:]):
                            for first, end, *_ in record[2]:
                                low, high, _ = band(tape[first:end], variant)
                                assert high - low > 1
                            assert not scan(tape, variant)[0]
                    count += 1
    row = {"count_words": sum(4**size for size in range(7)),
           "support_clauses_audited_exhaustively": count, "cpu_seconds": process_time() - began}
    write_json(RESULTS, "interval_tiny.json", row)
    print(row, flush=True)


def run():
    began = process_time()
    tapes, physical_tapes, physical = eye_inputs([PHASES] * len(NAMES))
    clauses, gates, variables, top = phase_base(tapes)
    learned = {}
    charts = 0
    outcome = {"status": "UNKNOWN"}
    proof_path = None
    start = process_time()
    with Glucose42(bootstrap_with=clauses, with_proof=True) as kernel:
        while charts < CHART_CAP and process_time() - start < SOLVE_CAP:
            remaining = SOLVE_CAP - (process_time() - start)
            result = solve(kernel, remaining)
            if result is None:
                break
            if result is False:
                proof_path, certificate = store_proof(kernel, "eye_interval_mixed")
                outcome["certificate"] = certificate
                break
            charts += 1
            if charts % 4000 == 0:
                print("interval charts", charts, "clauses", len(learned), flush=True)
            model = set(kernel.get_model())
            members = {g for g, var in variables.items() if var in model}
            feasible = []
            exclusions = []
            for panel, choices in enumerate(tapes):
                choices_with_cuts = []
                for phase, tape in choices:
                    cuts, windows = scan(tape, members)
                    if cuts:
                        choices_with_cuts.append((phase, cuts[0]))
                    elif len(windows) > 1:
                        exclusions.extend(learn_at(tapes, gates, variables, panel, phase, members, windows))
                feasible.append(choices_with_cuts)
            if all(feasible):
                selected, trace = witness(physical_tapes, feasible, members, physical)
                outcome.update(status="SAT", witness=selected, physical_replay=trace)
                break
            added = 0
            for clause, record in exclusions:
                if clause not in learned:
                    kernel.add_clause(clause)
                    learned[clause] = record
                    added += 1
            if not added:
                raise ValueError("failed to block invalid candidate")
        outcome["stats"] = kernel.accum_stats()
    outcome.update(charts=charts, derived_clauses=len(learned), solve_cpu=process_time() - start)
    if proof_path is not None:
        checked = perf_counter()
        rebuilt, physical_gates, physical_variables, physical_top = phase_base(physical_tapes)
        if (rebuilt, physical_gates, physical_variables, physical_top) != (clauses, gates, variables, top):
            raise ValueError("physical tape base differs")
        reasons_file = GENERATED / "eye_interval_mixed_reasons.jsonl.gz"
        with reasons_file.open("wb") as target, gzip.GzipFile(
                fileobj=target, mode="wb", filename="", compresslevel=3, mtime=0) as compressed:
            for clause, record in learned.items():
                replayed = replay_clause(physical_tapes, gates, variables, record)
                if replayed != clause:
                    raise ValueError("learned cut clause failed independent replay")
                rebuilt.append(clause)
                compressed.write((json.dumps(record, separators=(",", ":")) + "\n").encode())
        outcome["reason_file"] = str(reasons_file.relative_to(GENERATED.parent.parent))
        with reasons_file.open("rb") as stream:
            outcome["reason_sha256"] = hashlib.file_digest(stream, "sha256").hexdigest()
        formula = Formula(rebuilt, top, {}, [], 1, ANCHOR)
        outcome["formula_sha256"] = digest_formula(formula)
        check = check_rup(rebuilt, top, proof_path, max(0, REPLAY_CAP - (perf_counter() - checked)))
        outcome.update(rup=check, status=check["status"])
    outcome["total_cpu"] = process_time() - began
    write_json(RESULTS, "eye_interval_mixed.json", outcome)
    print("interval", outcome["status"], charts, len(learned), outcome["total_cpu"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("qualify", "mixed"))
    args = parser.parse_args()
    if args.stage == "qualify":
        audit()
    else:
        run()
