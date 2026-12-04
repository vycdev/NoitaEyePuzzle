"""Qualify W1 branch restrictions on W236's repeated-sign projection."""

import argparse
from collections import Counter
import itertools
from random import Random
from time import perf_counter, process_time

import cut_controls as controls
import nonroot_proof as fixture
import split_reset as split
from sign import assemble_sign

prior, w252 = split.prior, split.w252
SEEDS = range(274700, 274828)
NO_CUT_CAP = 120


def branch_rules(formula, branch):
    selected, = (panel for panel in formula.panels[split.W1] if panel.phase == branch.phase)
    length = len(selected.tape)
    if not branch.cuts(length):
        return [()]
    rules = [(selected.gate,)] if selected.gate is not None else []
    midpoint = length // 2
    # W236 stores the right-hand triplet's incompatible-link marker in cuts.
    for i, marker in enumerate(selected.cuts, 1):
        if branch.kind == "none" or (branch.kind == "late" and i <= midpoint):
            rules.append((-marker,))
        elif branch.kind == "early" and i > midpoint:
            for triple in selected.tape[midpoint:i]:
                members = tuple(formula.glyphs[g][0] for g in triple)
                rules.extend((-marker, *clause) for clause in prior.exact_signed(members, 1))
    return rules


def allowed_cuts(tape, chart):
    counts = tuple(sum(chart[g] == 0 for g in triple) for triple in tape)
    return controls.direct_options(counts, 1)


def replay(formula, model, tapes, branch, labels, anchor):
    witness = formula.witness(model)
    chart = dict(witness["chart"])
    for i, (options, phase) in enumerate(zip(tapes, witness["phases"], strict=True)):
        tape = dict(options)[phase]
        allowed = allowed_cuts(tape, chart)
        if i == split.W1:
            allowed = [cut for cut in allowed if cut in branch.cuts(len(tape))]
        if not allowed:
            raise ValueError("a repeated-sign model could not produce a legal physical cut")
        witness["cuts"][i] = allowed[0]
    split.require_branch(witness, branch, tapes)
    prior.replay_witness(tapes, witness, 1, labels, anchor=anchor)
    return witness


def tiny_case(bodies, totals):
    tapes = [tuple((phase, [body[i:i + 3] for i in range(phase, len(body) - 2, 3)])
                   for phase in options)
             for body, options in zip(bodies, fixture.PHASE_MENU, strict=True)]
    labels = fixture.LABELS
    formula = assemble_sign(tapes, labels, anchor=0)
    charts = [(chart, [[(p, allowed_cuts(tape, chart)) for p, tape in options] for options in tapes])
              for chart in fixture.CHARTS]
    for branch in split.BRANCHES:
        w1 = dict(tapes[split.W1])[branch.phase]
        clauses = [*formula.clauses, *branch_rules(formula, branch)]
        with w252.Glucose42(bootstrap_with=clauses) as kernel:
            fits = False
            for chart, options in charts:
                accepted = (all(any(cuts for _, cuts in options[i]) for i in (0, 2)) and
                            any(cut in branch.cuts(len(w1)) for cut in dict(options[split.W1])[branch.phase]))
                if kernel.solve(assumptions=formula.assumptions(chart)) != accepted:
                    raise ValueError("canonical sign encoding differs from literal anchored charts")
                if accepted:
                    replay(formula, kernel.get_model(), tapes, branch, labels, 0)
                    totals["supplied_chart_witnesses"] += 1
                totals["supplied_chart_branch_queries"] += 1
                fits |= accepted
            if kernel.solve() != fits:
                raise ValueError("canonical sign encoding differs from literal free-chart exhaustion")
            if fits:
                replay(formula, kernel.get_model(), tapes, branch, labels, 0)
                totals["free_chart_witnesses"] += 1
            totals["free_chart_branch_queries"] += 1


def full_size():
    generator = prior.w049()
    rows = []
    for seed in controls.SEARCH_SEEDS:
        chart, phases, _, arms = controls.qualification.fixture(seed, generator, seed - controls.SEEDS.start)
        projected = {g: 0 if c == 0 else -1 for g, c in chart.items()}
        for arm in ("zero", "reset"):
            tapes = controls.independent_tapes(arms[arm])
            formula = assemble_sign(tapes, split.LABELS, anchor=split.ANCHOR)
            carry = prior.assemble(tapes, split.LABELS, anchor=split.ANCHOR)
            for branch in split.BRANCHES:
                selected = (phases[0], branch.phase, *phases[2:])
                w1_options = dict(tapes[split.W1])
                admissible = branch.cuts(len(w1_options[branch.phase]))
                literal = bool(set(allowed_cuts(w1_options[branch.phase], projected)).intersection(admissible))
                rules = branch_rules(formula, branch)
                with w252.Glucose42(bootstrap_with=[*formula.clauses, *rules]) as kernel:
                    sat = kernel.solve(assumptions=formula.assumptions(projected, selected))
                    if sat != literal:
                        raise ValueError("full-size branch disagrees with W1's literal cut eligibility")
                    if sat:
                        replay(formula, kernel.get_model(), tapes, branch, split.LABELS, split.ANCHOR)
                rows.append({"seed": seed, "arm": arm, "branch": branch.name, "compatible": sat,
                             "sign_variables": formula.size, "sign_clauses": len(formula.clauses) + len(rules),
                             "carry_variables": carry.size, "carry_clauses": len(carry.clauses) +
                             len(split.branch_clauses(carry.panels[split.W1], branch))})
    return rows


def qualify():
    start = process_time()
    counts = Counter()
    for seed in SEEDS:
        rng = Random(seed)
        tiny_case([fixture.body(rng) for _ in fixture.PHASE_MENU], counts)
    tiny_case(((0, 1, 2), (0, 1, 2), (0, 3, 4)), counts)
    gap = (0, 1, 2, 0, 1, 0, 2, 0, 1, 0, 2, 1, 0, 1, 2, 0, 1, 0, 2, 0, 1)
    known = fixture.CHARTS[-1]
    if allowed_cuts(list(itertools.batched(gap, 3)), known) != (2, 3, 4, 5):
        raise ValueError("the explicit neutral gap missed the two W1 cut halves")
    tiny_case(((0, 1, 2), gap, (0, 3, 4)), counts)
    rows = full_size()
    split.write_json("sign_branches.json", {"status": "PASS", "tiny": counts, "full_size": rows,
                     "cpu_seconds": process_time() - start})
    print("qualified repeated-sign branches", counts, "full-size decisions", len(rows), flush=True)


def transfer(formula, carry, records, branch, independent=False):
    """Translate only checked implications whose consequences are chart conflicts."""
    variables = {g: bits[0] for g, bits in carry.glyphs.items()}
    if formula.glyphs != carry.glyphs:
        raise ValueError("membership variables differ across encodings")
    membership = set(variables.values())
    rules = []
    for panel, phase, pair in records:
        selected, = (tape for tape in formula.panels[panel] if tape.phase == phase)
        guard = () if selected.gate is None else (-selected.gate,)
        if independent:
            old, = (tape for tape in carry.panels[panel] if tape.phase == phase)
            physical = w252.Tape(phase, old.tape, old.gate, old.cuts)
            checked = w252.independent_clauses(physical, pair, variables, "carry")
            # A carry clause has only membership variables, a possible phase gate, and cut literals.
            individual = [tuple(lit for lit in clause if abs(lit) in membership) for clause in checked[:-1]]
            joint = tuple(lit for lit in checked[-1] if abs(lit) in membership)
        else:
            individual = [tuple(sorted(-lit for lit in support)) for _, _, _, support in pair]
            joint = tuple(sorted(set(itertools.chain.from_iterable(individual))))
        rules.append(guard + joint)
        if panel == split.W1 and phase == branch.phase:
            rules.extend(guard + support for support in individual)
    return list(dict.fromkeys(rules))


def eye_no_cut():
    if prior.read(split.RESULTS / "sign_branches.json")["status"] != "PASS":
        raise ValueError("repeated-sign qualification must pass before reading Eye inputs")
    primary = prior.read(split.RESULTS / "eye.json")
    alternate = prior.read(split.RESULTS / "endpoint_bands.json")["results"]
    if (len(primary["projection"]) != len(split.BRANCHES) or len(alternate) != len(split.BRANCHES) or
            any(row["status"] != "UNKNOWN" or row.get("proof") or row.get("witness")
                for row in [*primary["projection"], *alternate])):
        print("the two original menus did not leave the full replay reserve unused", flush=True)
        return

    began = perf_counter()
    original, tapes, physical, carry, rebuilt_carry, _, framing = split.load_inputs()
    records = prior.read(split.RESULTS / "w252_intervals.json")["records"]
    formula = assemble_sign(original, split.LABELS, anchor=split.ANCHOR)
    rebuilt_formula = assemble_sign(tapes, split.LABELS, anchor=split.ANCHOR)
    if formula.clauses != rebuilt_formula.clauses or formula.size != rebuilt_formula.size:
        raise ValueError("physical repeated-sign base formula differs")
    remaining = split.REPLAY_CAP
    rows, projected = [], []
    for branch in split.BRANCHES[::3]:
        assumptions = branch_rules(formula, branch)
        independent_assumptions = split.independent_branch_clauses(rebuilt_formula.panels[split.W1], branch)
        added = transfer(formula, carry, records, branch)
        verified = transfer(rebuilt_formula, rebuilt_carry, records, branch, independent=True)
        if added != verified or assumptions != independent_assumptions:
            raise ValueError("physical repeated-sign branch or transfer differs")
        clauses = [*formula.clauses, *assumptions, *added]
        check = [*rebuilt_formula.clauses, *independent_assumptions, *verified]
        print("starting repeated-sign", branch.name, flush=True)
        row, model = split.solve(clauses, NO_CUT_CAP, "sign_" + branch.name)
        row.update(branch=branch.name, formula_sha256=split.formula_hash(check), variables=formula.size,
                   clauses=len(clauses), verified_interval_pairs=framing["verified_records"],
                   transferred_clauses=len(added), restriction_clauses=len(assumptions))
        start = process_time()
        if model is not None and remaining > 0:
            witness = replay(formula, model, tapes, branch, split.LABELS, split.ANCHOR)
            trace = split.band_replay(tapes, physical, witness, classes=1)
            if process_time() - start <= remaining:
                row.update(witness=witness, physical_replay=trace)
                projected.append((branch, witness["phases"]))
            else:
                row["status"] = "UNKNOWN"
        elif row["status"] == "UNSAT_CANDIDATE" and remaining > 0:
            report = split.replay_proof(check, formula.size, row["proof"], remaining)
            row["rup"] = report
            row["status"] = "UNSAT" if report["status"] == "UNSAT" and process_time() - start <= remaining else "UNKNOWN"
        elif row["status"] in ("SAT", "UNSAT_CANDIDATE"):
            row["status"] = "UNKNOWN"
        remaining -= process_time() - start
        rows.append(row)
        split.write_json("sign_eye.json", {"rows": rows, "full": [], "wall_seconds": perf_counter() - began,
                         "remaining_reserve": remaining})
        print("repeated-sign", branch.name, row["status"], round(row["solve_cpu"], 3), flush=True)
    if projected:
        follow = split.full_followups(original, tapes, physical, projected, remaining,
                                      receipt_name="sign_full_partial.json")
        split.write_json("sign_eye.json", {"rows": rows, "full": follow, "wall_seconds": perf_counter() - began,
                         "remaining_reserve_before_full": remaining})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--eye-no-cut", action="store_true", help="run the three registered intact-W1 branches")
    args = parser.parse_args()
    split.prepare()
    if args.eye_no_cut:
        eye_no_cut()
    else:
        qualify()


if __name__ == "__main__":
    main()
