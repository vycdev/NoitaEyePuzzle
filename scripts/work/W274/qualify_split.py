"""Qualify the branch predicates, projected carry, full law, and proof replay."""

from collections import Counter
import itertools
from random import Random
from time import process_time

import split_reset as split

prior, w252 = split.prior, split.w252
LABELS, ANCHOR, PHASES = split.LABELS, split.ANCHOR, split.PHASES
SEEDS = range(274000, 274012)


def literal_options(tape, chart, classes):
    return set(w252.literal_cut_options(tape, chart, classes))


def exact_cut(formula, chart, phases, cut, index=split.W1):
    assumptions = formula.assumptions(chart, phases)
    current, = (panel for panel in formula.panels[index] if panel.phase == phases[index])
    return assumptions + [v if i == cut else -v for i, v in enumerate(current.cuts, 1)]


def tiny():
    counts = Counter()
    for size in range(1, 51):
        sizes = [{0: size}, {p: max(1, size - (p + 1) // 2) for p in PHASES}, {p: size for p in PHASES}]
        split.check_split(sizes)
        counts["tape_size_partition_checks"] += 1
    for length in (1, 2, 3):
        for cells in itertools.product((0, 1), repeat=3 * length):
            triples = list(itertools.batched(cells, 3))
            tapes = [((0, []),), tuple((p, triples) for p in PHASES)]
            formula = prior.assemble(tapes, (0, 1), anchor=0)
            for branch in split.BRANCHES:
                clauses = [*formula.clauses, *split.branch_clauses(formula.panels[split.W1], branch)]
                with w252.Glucose42(bootstrap_with=clauses) as kernel:
                    for chart in ({0: 0, 1: -1}, {0: 0, 1: 0}):
                        expected = literal_options(triples, chart, 1)
                        for cut in (None, *range(1, length)):
                            actual = kernel.solve(assumptions=exact_cut(formula, chart, (0, branch.phase), cut))
                            if actual != (cut in expected and cut in branch.cuts(length)):
                                raise ValueError("branch CNF disagrees with literal cut enumeration")
                            counts["exhaustive_binary_chart_phase_branch_cuts"] += 1
    profiles = [p for p in itertools.product(range(4), repeat=3) if sum(p) == 3]
    for length in range(1, 5):
        for events in itertools.product(profiles, repeat=length):
            for cut in (None, *range(1, length)):
                segments = prior.split_at(events, cut)
                literal = all(prior.literal_segment(segment)[0] for segment in segments)
                band = all(split.entering_one_hot(segment) for segment in segments)
                if literal != band:
                    raise ValueError("full recurrence does not match the independent prefix bands")
                counts["full_profile_cut_checks"] += 1
                counts["two_cut_negatives"] += (length == 3 and cut is None and not literal and
                    all(prior.literal_segment([event])[0] for event in events) and
                    all(not all(prior.literal_segment(s)[0] for s in prior.split_at(events, c))
                        for c in (1, 2)))
    if not counts["two_cut_negatives"]:
        raise ValueError("no exhaustive two-cut negative was exercised")
    return counts


def proof_fixture():
    a, d, b = (0, 1, 0), (0, 2, 0), (1, 0, 2)
    word = a + 3 * b + d + 3 * b + a
    tapes = prior.make_tapes([b, word], [(0,), PHASES], trim=0)
    labels = (0, 1, 2)
    base = prior.assemble(tapes, labels, anchor=0)
    seen = Counter()
    results = []
    for branch in split.BRANCHES:
        physical = [tuple((phase, list(tape)) for phase, tape in options) for options in tapes]
        check = prior.assemble(physical, labels, anchor=0)
        rules = [*base.clauses, *split.branch_clauses(base.panels[split.W1], branch)]
        rebuilt = [*check.clauses, *split.branch_clauses(check.panels[split.W1], branch)]
        if rules != rebuilt:
            raise ValueError("proof fixture failed physical formula reconstruction")
        triplets = dict(tapes[split.W1])[branch.phase]
        expected = any(
            literal_options(dict(tapes[0])[0], chart, 1) and
            literal_options(triplets, chart, 1).intersection(branch.cuts(len(triplets)))
            for tail in itertools.product((0, -1), repeat=2)
            for chart in (dict(enumerate((0, *tail))),)
        )
        row, model = split.solve(rules, 3, "qualify_" + branch.name)
        row.update(branch=branch.name, expected=bool(expected), formula_sha256=split.formula_hash(rebuilt))
        if expected and model is not None:
            witness = base.witness(model)
            split.require_branch(witness, branch, physical)
            prior.replay_witness(physical, witness, 1, labels, anchor=0)
            seen["sat"] += 1
        elif not expected and row["status"] == "UNSAT_CANDIDATE":
            row["rup"] = split.replay_proof(rebuilt, base.size, row["proof"], 3)
            if row["rup"]["status"] != "UNSAT":
                raise ValueError("end-to-end proof fixture failed independent unit propagation")
            seen["unsat"] += 1
        else:
            raise ValueError("tiny phase-and-cut fixture disagrees with literal exhaustion")
        results.append(row)
    if not seen["sat"] or not seen["unsat"]:
        raise ValueError("a negative or its viable neighboring branch was not exercised")
    return results


def paired_panel(rng, generator, groups, phase, length, specified_cut):
    start = prior.TRIM + phase
    count, residue = divmod(length - start, 3)
    cut = rng.randint((count + 2) // 3, 2 * count // 3) if specified_cut is None else specified_cut
    opening, tail = rng.choices(PHASES, k=start), rng.choices(PHASES, k=residue)
    for _ in range(1000):
        left = generator.plant_trace(3 * cut, 0, rng)
        right = generator.plant_trace(3 * (count - cut), 0, rng)
        left_bad = [t for t in itertools.batched(left, 3) if len(set(t)) == 2]
        right_bad = [t for t in itertools.batched(right, 3) if len(set(t)) == 2]
        if left_bad and right_bad:
            missing = next(c for c in PHASES if c not in left_bad[-1])
            doubled = next(c for c in PHASES if right_bad[0].count(c) == 2)
            if missing != doubled:
                break
    else:
        raise ValueError("failed to sample a genuine W252 reset")
    permutation = list(PHASES)
    permutation[missing], permutation[doubled] = doubled, missing
    label_seed = rng.randrange(2**63)
    reset = generator.draw_labels(opening + left + right + tail, groups, Random(label_seed))
    zero = generator.draw_labels(opening + left + [permutation[c] for c in right] + tail,
                                 groups, Random(label_seed))
    return cut, zero, reset


def fixture(seed, generator, offset=None):
    if offset is None:
        offset = seed - SEEDS.start
    rng = Random(seed)
    inventory = list(LABELS)
    rng.shuffle(inventory)
    groups = [inventory[:28], inventory[28:56], inventory[56:]]
    anchored = next(i for i, group in enumerate(groups) if ANCHOR in group)
    groups[0], groups[anchored] = groups[anchored], groups[0]
    chart = {g: c for c, group in enumerate(groups) for g in group}
    phases = (0, offset % 3, *(0 if offset < 6 else rng.randrange(3) for _ in range(7)))
    w1_count = (generator.LENGTHS[split.W1] - prior.TRIM - phases[split.W1]) // 3
    w1_cut = w1_count // 2 + (offset // 3) % 2
    cuts, zero, reset = map(list, zip(*[
        paired_panel(rng, generator, groups, phase, length, w1_cut if i == split.W1 else None)
        for i, (phase, length) in enumerate(zip(phases, generator.LENGTHS, strict=True))
    ], strict=True))
    start = prior.TRIM + 3 * (cuts[0] - 1)

    def corruption(trace):
        altered = [body.copy() for body in reset]
        following = altered[0][start + len(trace)]
        for i, color in enumerate(trace, start):
            previous = altered[0][i - 1]
            altered[0][i] = rng.choice([glyph for glyph in groups[color]
                                        if glyph not in (previous, following)])
        return altered

    arms = {"zero": zero, "reset": reset, "illegal_triplet": corruption((0, 0, 0)),
            "two_cut_conflict": corruption((0, 1, 0, 0, 1, 0, 0, 1, 0))}
    return chart, phases, cuts, arms


def full_packets():
    counts, coverage = Counter(), Counter()
    packets = []
    generator = prior.w049()
    for seed in SEEDS:
        chart, phases, cuts, arms = fixture(seed, generator)
        projection = {g: 0 if c == 0 else -1 for g, c in chart.items()}
        single_phase = [(phase,) for phase in phases]
        before = prior.make_tapes(arms["zero"], single_phase)
        after = prior.make_tapes(arms["reset"], single_phase)
        for i, (((phase, left),), ((_, right),)) in enumerate(zip(before, after, strict=True)):
            if left[:cuts[i]] != right[:cuts[i]]:
                raise ValueError("no-reset and reset traces differ before their cut")
            left_profiles = [sorted(c) for c in prior.class_events(left, chart)]
            right_profiles = [sorted(c) for c in prior.class_events(right, chart)]
            if left_profiles != right_profiles or phase != phases[i]:
                raise ValueError("matched trace altered physical multiplicity profiles")
            counts["matched_triplet_profiles"] += len(left)
        packet = {"seed": seed, "phases": phases, "planted_cuts": cuts, "arms": {}}
        for arm, bodies in arms.items():
            expected = arm in ("zero", "reset")
            selected_cuts = [None] * len(phases) if arm == "zero" else cuts
            if any(a == b for body in bodies for a, b in itertools.pairwise(body)):
                raise ValueError("a synthetic body has an adjacent repeat")
            tapes = prior.make_tapes(bodies, split.CHOICES)
            chosen = [dict(t)[phase] for t, phase in zip(tapes, phases, strict=True)]
            w1_branch = split.choice_branch(phases[split.W1], selected_cuts[split.W1],
                                            len(chosen[split.W1]))
            if expected:
                coverage[w1_branch.name] += 1
            for i, tape in enumerate(chosen):
                legal = literal_options(tape, chart, 3)
                projected_legal = literal_options(tape, projection, 1)
                for cut in (None, *range(1, len(tape))):
                    full_band = all(split.entering_one_hot(segment)
                                    for segment in prior.split_at(prior.class_events(tape, chart), cut))
                    binary = all(prior.band(segment, {g for g in chart if chart[g] == 0})[1] -
                                 prior.band(segment, {g for g in chart if chart[g] == 0})[0] <= 1
                                 for segment in prior.split_at(tape, cut))
                    if full_band != (cut in legal) or binary != (cut in projected_legal):
                        raise ValueError("supplied cut replay mismatch")
                    counts["supplied_cut_replays"] += 1
                should_fit = expected or i != 0
                if bool(legal) != should_fit or bool(projected_legal) != should_fit:
                    raise ValueError("supplied-chart corruption or paired plant misgraded")
                if should_fit and (selected_cuts[i] not in legal or selected_cuts[i] not in projected_legal):
                    raise ValueError("generating cut did not replay")
                if arm == "reset" and None in legal:
                    raise ValueError("planted reset did not require a discontinuity")
            for classes, supplied_chart in ((1, projection), (3, chart)):
                # Both formulas retain the entire phase menu. The control discloses its own chart and origins.
                formula = prior.assemble(tapes, LABELS, classes=classes, anchor=ANCHOR)
                clauses = [*formula.clauses, *split.branch_clauses(formula.panels[split.W1], w1_branch)]
                with w252.Glucose42(bootstrap_with=clauses) as kernel:
                    generating = formula.assumptions(supplied_chart, phases, selected_cuts)
                    sat = kernel.solve(assumptions=generating)
                    if sat != expected:
                        raise ValueError("branch carry failed the supplied-chart generating cut")
                    if sat:
                        witness = formula.witness(kernel.get_model())
                        split.require_branch(witness, w1_branch, tapes)
                        prior.replay_witness(tapes, witness, classes, LABELS)
                        if classes == 3:
                            pseudo_physical = [[{"raw_index": i, "value": v}
                                                for i, v in enumerate((66, *body))] for body in bodies]
                            replay = split.full_reemit(tapes, pseudo_physical, witness)
                            counts["full_plant_reemitted_glyphs"] += sum(
                                row["physical_glyphs_reemitted"] for row in replay)
                    counts["full_size_formula_decisions"] += 1
            packet["arms"][arm] = {"expected": expected, "branch": w1_branch.name}
        packets.append(packet)
        print("qualified pair", seed, flush=True)
    if set(coverage) != {b.name for b in split.BRANCHES}:
        raise ValueError("paired fixtures missed one of the nine branches")
    return {"counts": counts, "positive_coverage": coverage, "packets": packets}


def main():
    split.prepare()
    started = process_time()
    counts = tiny()
    proofs = proof_fixture()
    packets = full_packets()
    split.write_json("qualification.json", {"status": "PASS", "tiny": counts, "proof_fixtures": proofs,
                                            "fixtures": packets, "cpu_seconds": process_time() - started})
    print("qualified", counts, packets["counts"], flush=True)


if __name__ == "__main__":
    main()
