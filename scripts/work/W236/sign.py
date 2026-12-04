"""Equivalent one-class model using repeated signs of nonzero triplet steps."""

import argparse
from collections import Counter
import itertools
from random import Random
from time import process_time

from model import (ANCHOR, Formula, GENERATED, NAMES, PHASES, Panel, RESULTS, TRIM, at_most,
                   exact_signed, make_tapes, read, w049, write_json)
from qualify import LABELS, charts, options_for


def sign_cuts(tape, chart):
    """Return all permitted cuts via the locations of equal consecutive signs."""
    prior = None
    repeated = []
    for i, triple in enumerate(tape):
        step = sum(chart[g] == 0 for g in triple) - 1
        if step == 2:
            return []
        if not step:
            continue
        if prior is not None and prior[1] == step:
            repeated.append((prior[0], i))
            if len(repeated) > 1:
                return []
        prior = (i, step)
    if repeated:
        first, second = repeated[0]
        return list(range(first + 1, second + 1))
    return [None, *range(1, len(tape))]


def assemble_sign(tapes_by_panel, labels, classes=1, anchor=ANCHOR, min_side=1):
    """The only permitted state break occurs immediately before an equal nonzero sign."""
    if classes != 1 or min_side != 1:
        raise ValueError("the sign formulation is for the unrestricted one-class cut")
    top = 0

    def allocate(count):
        nonlocal top
        start = top + 1
        top += count
        return tuple(range(start, top + 1))

    glyphs = {glyph: allocate(1) for glyph in labels}
    clauses = [(glyphs[anchor][0],)]
    panels = []
    for options in tapes_by_panel:
        gates = allocate(len(options)) if len(options) > 1 else (None,)
        if len(gates) > 1:
            clauses.extend(exact_signed(gates, 1))
        panel = []
        for (phase, tape), gate in zip(options, gates, strict=True):
            guards = () if gate is None else (-gate,)
            count = len(tape)
            states = allocate(count + 1)
            bad = allocate(count)
            if bad:
                clauses.append(guards + (-bad[0],))
                budget, top = at_most(bad[1:], 1, top)
                clauses.extend(budget)
            for i, triple in enumerate(tape):
                members = tuple(glyphs[g][0] for g in triple)
                before, after = states[i:i + 2]
                # Without a repeated sign, count = 1 + after - before.
                legal = exact_signed(members + (before, -after), 2)
                clauses.extend(guards + (bad[i],) + rule for rule in legal)
                # With a repeated sign, the state stays at that sign, and count is 0 or 2.
                repeated = guards + (-bad[i],)
                clauses.extend((repeated + (-before, after), repeated + (before, -after)))
                for rule in exact_signed(members + (-before, -before), 2):
                    clauses.append(repeated + rule)
                if i:
                    paired = tuple(glyphs[g][0] for g in tape[i - 1]) + members
                    join = guards + (bad[i - 1], bad[i])
                    for rule in exact_signed(paired + (states[i - 1], -after), 3):
                        clauses.append(join + rule)
            panel.append(Panel(phase, gate, tape, bad[1:]))
        panels.append(panel)
    return Formula(list(dict.fromkeys(clauses)), top, glyphs, panels, classes, anchor)


def qualify_sign():
    """Exhaust small count traces by signs versus direct entering-state replay."""
    start = process_time()
    counts = Counter()
    # Representatives of every count word, including illegal +2 and trailing zeros.
    representatives = ((1, 1, 1), (0, 1, 1), (0, 0, 1), (0, 0, 0))
    chart = {0: 0, 1: -1}
    for size in range(7):
        for profile in itertools.product(range(4), repeat=size):
            tape = [representatives[c] for c in profile]
            assert sign_cuts(tape, chart) == options_for(tape, chart, 1)
            counts["count_words"] += 1
    # Compare phase selection and joint chart constraints, without fixing cut positions.
    from pysat.solvers import Glucose42

    rng = Random(236801)
    for i in range(480):
        labels = tuple(range(4))
        bodies = [[rng.randrange(4) for _ in range(rng.randrange(3, 19))]
                  for _ in range(1 + i % 3)]
        choices = [PHASES] * len(bodies)
        tapes = make_tapes(bodies, choices, trim=0)
        formula = assemble_sign(tapes, labels, anchor=0)
        expected = False
        with Glucose42(bootstrap_with=formula.clauses) as solver:
            for chart in charts(labels, 1, 0):
                for phases in itertools.product(*choices):
                    feasible = all(sign_cuts(dict(options)[phase], chart)
                                   for options, phase in zip(tapes, phases))
                    assert solver.solve(assumptions=formula.assumptions(chart, phases)) == feasible
                    expected |= feasible
                    counts["chart_phase_vectors"] += 1
            assert solver.solve() == expected
            if expected:
                from model import replay_witness
                replay_witness(tapes, formula.witness(solver.get_model()), 1, labels, 0)
        counts["packets"] += 1
    return {**counts, "cpu_seconds": process_time() - start}


def matched_controls():
    began = process_time()
    generator = w049()
    rows = []
    for item in read(GENERATED / "packets.json"):
        seed = item["seed"] + 100
        rng = Random(seed)
        chart = dict(item["chart"])
        phases = item["phases"]
        groups = [[glyph for glyph in LABELS if chart[glyph] == c] for c in PHASES]
        continuous = item["arms"]["zero"]
        null = []
        for phase, body in zip(phases, continuous):
            trace = [chart[glyph] for glyph in body]
            first = TRIM + phase
            shuffled = trace[:first] + generator.null_trace(trace[first:], 0, rng)
            altered = generator.draw_labels(shuffled, groups, rng)
            # Preserve the physical prefix exactly, avoiding a repeat across the join.
            altered[:first] = body[:first]
            if altered[first] == altered[first - 1]:
                altered[first] = next(g for g in groups[shuffled[first]]
                                      if g not in (altered[first - 1], altered[first + 1]))
            assert all(a != b for a, b in itertools.pairwise(altered))
            counts = lambda cells: sorted(cells.count(c) for c in PHASES)
            for i in range(first, len(body) - 2, 3):
                assert counts(trace[i:i + 3]) == counts(shuffled[i:i + 3])
            assert [chart[g] for g in altered] == shuffled
            null.append(altered)
        for arm, bodies in (*item["arms"].items(), ("profile_null", null)):
            tapes = make_tapes(bodies, [PHASES] * len(bodies))
            for classes in (1, 3):
                known = chart if classes == 3 else {g: 0 if c == 0 else -1 for g, c in chart.items()}
                valid = [[options_for(tape, known, classes) for _, tape in choices] for choices in tapes]
                row = {"seed": seed, "arm": arm, "classes": classes,
                       "panels_generating_zero": sum(None in options[p] for options, p in zip(valid, phases)),
                       "panels_generating_reset": sum(bool(options[p]) for options, p in zip(valid, phases)),
                       "panels_any_phase_zero": sum(any(None in v for v in options) for options in valid),
                       "panels_any_phase_reset": sum(any(map(bool, options)) for options in valid),
                       "mixed_phase_vectors_zero": 1,
                       "mixed_phase_vectors_reset": 1}
                for options in valid:
                    row["mixed_phase_vectors_zero"] *= sum(None in v for v in options)
                    row["mixed_phase_vectors_reset"] *= sum(map(bool, options))
                rows.append(row)
    return {"rows": rows, "cpu_seconds": process_time() - began}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("qualify", "common", "mixed"))
    parser.add_argument("--phase", choices=PHASES, type=int)
    parser.add_argument("--solve-cap", type=float)
    parser.add_argument("--replay-cap", type=float)
    args = parser.parse_args()
    if args.stage == "qualify":
        tiny, controls = qualify_sign(), matched_controls()
        write_json(RESULTS, "sign_tiny.json", tiny)
        write_json(RESULTS, "profile_controls.json", controls)
        print(tiny, flush=True)
        for arm in ("reset", "zero", "illegal", "profile_null"):
            for classes in (1, 3):
                rows = [r for r in controls["rows"] if r["arm"] == arm and r["classes"] == classes]
                print(arm, classes, [sum(r[key] == 9 for r in rows) for key in
                      ("panels_generating_zero", "panels_generating_reset",
                       "panels_any_phase_zero", "panels_any_phase_reset")], flush=True)
        print("Profile control CPU", controls["cpu_seconds"], flush=True)
        return
    if args.solve_cap is None or args.replay_cap is None:
        parser.error("Eye runs require explicit solve and replay limits")
    from run import query
    name = "eye_sign_mixed" if args.stage == "mixed" else f"eye_sign_common_{args.phase}"
    phases = PHASES if args.stage == "mixed" else (args.phase,)
    query(name, [phases] * len(NAMES), args.solve_cap, args.replay_cap, builder=assemble_sign)


if __name__ == "__main__":
    main()
