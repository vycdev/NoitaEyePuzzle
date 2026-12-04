"""Small exhaustive encodings and paired full-size reset controls."""

from collections import Counter
import itertools
from random import Random
from time import process_time

from interval_branch import (ANCHOR, BRANCH, LABELS, PHASES, RESULTS, Glucose42, build,
                             derive_clauses, independent_clauses, lazy, literal_cut_options,
                             pair_reasons, prepare_paths, prior, scan, short_supports)
from full_prefix import entering_one_hot

SEEDS = range(252000, 252012)


def windows_audit():
    rows = 0
    for width in (2, 3):
        partitions = {profile for k in range(1, 3 * width + 1)
                      for profile in itertools.combinations_with_replacement(range(1, 3 * width + 1), k)
                      if sum(profile) == 3 * width}
        for profile in sorted(partitions):
            variables = dict(enumerate(range(1, len(profile) + 1)))
            triples = list(itertools.batched(
                [g for g, weight in enumerate(profile) for _ in range(weight)], 3))
            for sign in (-1, 1):
                supports = [set(literals) for literals in short_supports(triples, variables, sign)]
                for bits in itertools.product((0, 1), repeat=len(profile)):
                    mass = sum(weight * bit for weight, bit in zip(profile, bits, strict=True))
                    literals = {v if bits[g] else -v for g, v in variables.items()}
                    represented = any(support <= literals for support in supports)
                    expected = mass >= width + 2 if sign == 1 else mass <= width - 2
                    if represented != expected:
                        raise ValueError("short-window support enumeration disagreed with raw counts")
                    rows += 1
    return rows


def projected_tiny(counts):
    for length in (0, 3, 6, 9):
        for cells in itertools.product((0, 1), repeat=length):
            triples = tuple(itertools.batched(cells, 3))
            for members in ({0}, {0, 1}):
                chart = {g: 0 if g in members else -1 for g in range(2)}
                cuts, windows = scan(triples, members)
                if cuts != literal_cut_options(triples, chart, 1):
                    raise ValueError("nonzero steps disagree with direct binary state")
                counts["exhaustive_binary_tapes_charts"] += 1
                tape = build([((0, triples),)], (0, 1), 0).panels[0][0]
                variables = {0: 1, 1: 2}
                if not cuts and len(windows) >= 2:
                    for pair in pair_reasons(tape, windows, members, variables):
                        clauses = derive_clauses(tape, pair, "interval")
                        if clauses != independent_clauses(tape, pair, variables, "interval"):
                            raise ValueError("physical reconstruction disagreed on a tiny clause")
                        for bits in ({0}, {0, 1}, set(), {1}):
                            support = set(pair[0][3]) | set(pair[1][3])
                            if all((lit > 0) == ((abs(lit) - 1) in bits) for lit in support):
                                if literal_cut_options(triples,
                                                       {g: 0 if g in bits else -1 for g in range(2)}, 1):
                                    raise ValueError("certified clause blocks a viable tiny chart")
                        counts["exhaustive_disjoint_pair_replays"] += 1


def tiny_panel_words(counts):
    rng = Random(252301)
    short_words = tuple(itertools.product(range(3), repeat=3))
    pairs = list(itertools.product(short_words, repeat=2))
    pairs.extend((tuple(rng.choices(range(3), k=width)),
                  tuple(rng.choices(range(3), k=width + 2)))
                 for width in range(6, 21) for _ in range(8))
    # A distant repeated sign needs lazy clauses beyond the static short windows.
    p, zero = (0, 0, 1), (0, 1, 1)
    pairs.append((p + zero * 3 + p + zero * 3 + p, (0, 1, 2, 0, 1, 2)))
    for a, b in pairs:
        choices = [(0,), PHASES]
        tapes = prior.make_tapes([a, b], choices, trim=0)
        encoding = build(tapes, (0, 1, 2), 0)
        reference = prior.assemble(tapes, (0, 1, 2), classes=3, anchor=0)
        found = False
        for others in itertools.product((False, True), repeat=2):
            members = {0} | {g for g, bit in enumerate(others, 1) if bit}
            chart = {g: 0 if g in members else -1 for g in range(3)}
            for phase in PHASES:
                phases = (0, phase)
                legal = all(literal_cut_options(dict(panel)[p], chart, 1)
                            for panel, p in zip(tapes, phases, strict=True))
                row, records = lazy(encoding, 2, members, phases)
                if row["status"] != ("SAT" if legal else "UNSAT_CANDIDATE"):
                    raise ValueError("lazy decision disagreed with direct states")
                for i, p, pair in records:
                    tape = next(t for t in encoding.panels[i] if t.phase == p)
                    if derive_clauses(tape, pair, "interval") != independent_clauses(
                            tape, pair, encoding.variables, "interval"):
                        raise ValueError("learned cut implication failed replay")
                counts["tiny_chart_phase_vectors"] += 1
                counts["tiny_learned_clause_records"] += len(records)
                found |= legal
        row, _ = lazy(encoding, 2)
        if row["status"] != ("SAT" if found else "UNSAT_CANDIDATE"):
            raise ValueError("lazy joint decision disagreed with exhaustive anchored charts")
        counts["tiny_joint_queries"] += 1
        with Glucose42(bootstrap_with=reference.clauses) as kernel:
            for tail in ((1, 2), (2, 1)):
                chart = dict(enumerate((0, *tail)))
                for phase in PHASES:
                    phases = (0, phase)
                    legal = all(literal_cut_options(dict(panel)[p], chart, 3)
                                for panel, p in zip(tapes, phases, strict=True))
                    actual = kernel.solve(assumptions=reference.assumptions(chart, phases))
                    if actual != legal:
                        raise ValueError("full tiny state encoding disagreed with direct states")
                    counts["tiny_full_chart_phase_vectors"] += 1


def profile_audit(counts):
    profiles = [p for p in itertools.product(range(4), repeat=3) if sum(p) == 3]
    for size in range(5):
        for events in itertools.product(profiles, repeat=size):
            for cut in (None, *range(1, size)):
                for segment in prior.split_at(events, cut):
                    literal, _ = prior.literal_segment(segment)
                    if literal != entering_one_hot(segment):
                        raise ValueError("one-hot band theorem disagreed with named recurrence")
                counts["tiny_full_profile_split_options"] += 1


def packet(seed, generator):
    rng = Random(seed)
    inventory = list(LABELS)
    rng.shuffle(inventory)
    groups = [inventory[:28], inventory[28:56], inventory[56:]]
    anchored = next(i for i, group in enumerate(groups) if ANCHOR in group)
    groups[0], groups[anchored] = groups[anchored], groups[0]
    chart = {g: c for c, group in enumerate(groups) for g in group}
    if seed < SEEDS.start + 6:
        phases = (0,) * len(BRANCH)
    else:
        phases = (0, *(rng.randrange(3) for _ in BRANCH[1:]))
        if len(set(phases)) == 1:
            phases = (0, 1, *phases[2:])

    zero, reset, cuts = [], [], []
    for phase, length in zip(phases, generator.LENGTHS, strict=True):
        prefix_length = prior.TRIM + phase
        count, tail_length = divmod(length - prefix_length, 3)
        cut = rng.randint((count + 2) // 3, 2 * count // 3)
        cuts.append(cut)
        prefix = rng.choices(PHASES, k=prefix_length)
        tail = rng.choices(PHASES, k=tail_length)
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
            raise ValueError("reset conditioning failed after 1,000 draws")
        permutation = list(PHASES)
        permutation[missing], permutation[doubled] = doubled, missing
        label_seed = rng.randrange(2**63)
        reset.append(generator.draw_labels(prefix + left + right + tail, groups, Random(label_seed)))
        zero.append(generator.draw_labels(prefix + left + [permutation[c] for c in right] + tail,
                                          groups, Random(label_seed)))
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


def full_size():
    generator = prior.w049()
    rows = []
    for seed in SEEDS:
        chart, phases, cuts, arms = packet(seed, generator)
        members = {g for g in chart if chart[g] == 0}
        projected_chart = {g: 0 if g in members else -1 for g in chart}
        for arm, bodies in arms.items():
            if any(a == b for body in bodies for a, b in itertools.pairwise(body)):
                raise ValueError("synthetic labels have an adjacent repeat")
            tapes = prior.make_tapes(bodies, BRANCH)
            expected = arm in ("zero", "reset")
            panels = []
            for i, (options, phase) in enumerate(zip(tapes, phases, strict=True)):
                triples = dict(options)[phase]
                one = literal_cut_options(triples, projected_chart, 1)
                three = literal_cut_options(triples, chart, 3)
                for cut in (None, *range(1, len(triples))):
                    states = prior.class_events(triples, chart)
                    compatible = all(entering_one_hot(segment) for segment in prior.split_at(states, cut))
                    if compatible != (cut in three):
                        raise ValueError("supplied full states disagree with prefix-band tests")
                if scan(triples, members)[0] != one:
                    raise ValueError("supplied projection disagrees with integer states")
                target = expected or i != 0
                if bool(one) != target or bool(three) != target:
                    raise ValueError("supplied-chart control has unexpected viability")
                if arm == "reset" and (cuts[i] not in one or cuts[i] not in three or None in three):
                    raise ValueError("paired reset control fails at its genuine cut")
                if arm == "zero" and (None not in one or None not in three):
                    raise ValueError("zero-reset control unexpectedly requires a cut")
                panels.append({"projected_cuts": one, "full_cuts": three, "triplets": len(triples)})
            # A focused test keeps all phase selectors present, then fixes the generating vector.
            encoding = build(tapes)
            lazy_row, records = lazy(encoding, 8, members, phases)
            if lazy_row["status"] != ("SAT" if expected else "UNSAT_CANDIDATE"):
                raise ValueError("interval solver missed a supplied-chart control")
            for i, p, pair in records:
                tape = next(t for t in encoding.panels[i] if t.phase == p)
                if derive_clauses(tape, pair, "interval") != independent_clauses(
                        tape, pair, encoding.variables, "interval"):
                    raise ValueError("supplied-chart learned clause failed replay")
            full = prior.assemble(tapes, LABELS, classes=3, anchor=ANCHOR)
            with Glucose42(bootstrap_with=full.clauses) as solver:
                if solver.solve(assumptions=full.assumptions(chart, phases)) != expected:
                    raise ValueError("full state solver missed a supplied-chart control")
                if expected:
                    prior.replay_witness(tapes, full.witness(solver.get_model()), 3, LABELS)
            rows.append({"seed": seed, "arm": arm, "phases": phases, "generated_cuts": cuts,
                         "viable_by_supplied_chart": expected, "panels": panels,
                         "interval_candidate_charts": lazy_row["charts"],
                         "interval_learned_clauses": lazy_row["learned_clauses"]})
        print("qualification seed", seed, "complete", flush=True)
    return rows


def main():
    prepare_paths()
    began = process_time()
    counts = Counter(short_window_truth_checks=windows_audit())
    projected_tiny(counts)
    tiny_panel_words(counts)
    profile_audit(counts)
    rows = full_size()
    qualification = {"status": "PASS", "tiny": dict(counts), "packets": rows,
                     "cpu_seconds": process_time() - began}
    prior.write_json(RESULTS, "qualification.json", qualification)
    print(qualification["tiny"], qualification["cpu_seconds"], flush=True)


if __name__ == "__main__":
    main()
