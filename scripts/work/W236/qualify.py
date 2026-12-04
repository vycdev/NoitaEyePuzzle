"""Small exact comparisons and 12 paired full-size reset controls."""

from collections import Counter
import itertools
from random import Random
import sys
from time import process_time

from pysat.solvers import Glucose42

from model import (ANCHOR, GENERATED, PHASES, RESULTS, TRIM, assemble, band, class_events,
                   literal_segment, make_tapes, replay_witness, solve, split_at, w049,
                   write_json)

LABELS = tuple(range(83))
SEEDS = range(236000, 236012)
CONTROL_CAP = 1.5


def oracle_segment(segment, chart, classes):
    """Simulate all legal entering states without reading the SAT encoding."""
    if classes == 1:
        for initial in (0, 1):
            carry = initial
            for triple in segment:
                carry -= sum(chart[g] == 0 for g in triple) - 1
                if carry not in (0, 1):
                    break
            else:
                return True
        return False

    for initial in PHASES:
        carry = initial
        for triple in segment:
            counts = [0, 0, 0]
            for glyph in triple:
                counts[chart[glyph]] += 1
            if counts == [1, 1, 1]:
                continue
            if sorted(counts) != [0, 1, 2] or counts[carry] != 2:
                break
            carry = counts.index(0)
        else:
            return True
    return False


def options_for(tape, chart, classes):
    return [cut for cut in (None, *range(1, len(tape)))
            if all(oracle_segment(segment, chart, classes) for segment in split_at(tape, cut))]


def charts(labels, classes, anchor):
    values = (0, -1) if classes == 1 else PHASES
    for assignment in itertools.product(values, repeat=len(labels)):
        chart = dict(zip(labels, assignment, strict=True))
        if chart[anchor] == 0 and (classes == 1 or set(assignment) == set(PHASES)):
            yield chart


def tiny_instance(bodies, labels, choices, counts):
    tapes = make_tapes(bodies, choices, 0)
    anchor = labels[0]
    for classes in (1, 3):
        model = assemble(tapes, labels, classes, anchor)
        with Glucose42(bootstrap_with=model.clauses) as kernel:
            expected_joint = False
            for chart in charts(labels, classes, anchor):
                valid_phases = []
                for options in tapes:
                    found = {}
                    for phase, tape in options:
                        cuts = options_for(tape, chart, classes)
                        found[phase] = cuts
                        for segment in (tape, *[part for j in range(1, len(tape))
                                                for part in split_at(tape, j)]):
                            if classes == 1:
                                low, high, _ = band(segment, {g for g in chart if chart[g] == 0})
                                direct = high - low <= 1
                            else:
                                direct, _ = literal_segment(class_events(segment, chart))
                            assert direct == oracle_segment(segment, chart, classes)
                            counts[f"c{classes}_segment"] += 1
                    valid_phases.append(found)
                expected_chart = all(any(by_phase.values()) for by_phase in valid_phases)
                assert kernel.solve(assumptions=model.assumptions(chart)) == expected_chart
                counts[f"c{classes}_chart"] += 1
                expected_joint |= expected_chart
                for phases in itertools.product(*choices):
                    possible = [by_phase[phase] for by_phase, phase in zip(valid_phases, phases)]
                    assert kernel.solve(assumptions=model.assumptions(chart, phases)) == all(possible)
                    counts[f"c{classes}_chart_phase"] += 1
                    sizes = [len(dict(options)[phase]) for options, phase in zip(tapes, phases)]
                    for cuts in itertools.product(*[(None, *range(1, size)) for size in sizes]):
                        expected = all(cut in legal for cut, legal in zip(cuts, possible))
                        assert kernel.solve(assumptions=model.assumptions(chart, phases, cuts)) == expected
                        counts[f"c{classes}_chart_phase_cut"] += 1
            verdict = kernel.solve()
            assert verdict == expected_joint
            if verdict:
                replay_witness(tapes, model.witness(kernel.get_model()), classes, labels, anchor)
            counts[f"c{classes}_joint"] += 1
            counts[f"c{classes}_joint_sat"] += int(verdict)


def tiny():
    began = process_time()
    counts = Counter()
    # Full words through seven cells, including all equality patterns and consecutive repeats.
    for width in range(3, 8):
        for word in itertools.product(range(3), repeat=width):
            tiny_instance([word], tuple(range(3)), [PHASES], counts)
    # Exhaust all ordered pairs of triples on a binary palette; allow a third unused glyph.
    words = list(itertools.product(range(2), repeat=3))
    for first, second in itertools.product(words, repeat=2):
        tiny_instance([first + second, second + first], tuple(range(3)),
                      [(0, 1), (0, 2)], counts)
    # One longer reset-required binary case and a full-chart reverse-orientation trap.
    tiny_instance([(0, 1, 2) * 2 + (0, 0, 1) * 2 + (0, 1, 2)],
                  tuple(range(4)), [(0,)], counts)
    tiny_instance([(0, 0, 1, 1, 1, 2, 0, 2, 2)],
                  tuple(range(4)), [(0,)], counts)
    write_json(RESULTS, "tiny.json", {**counts, "cpu_seconds": process_time() - began})
    return dict(counts)


def imperfect(traces):
    triples = itertools.batched(traces, 3)
    profiles = [tuple(triple.count(c) for c in PHASES) for triple in triples]
    return [profile for profile in profiles if profile != (1, 1, 1)]


def packet(seed, generator):
    rng = Random(seed)
    inventory = list(LABELS)
    rng.shuffle(inventory)
    groups = [inventory[:28], inventory[28:56], inventory[56:]]
    anchor_group = next(i for i, group in enumerate(groups) if ANCHOR in group)
    groups[0], groups[anchor_group] = groups[anchor_group], groups[0]
    chart = {g: c for c, group in enumerate(groups) for g in group}
    common = seed - SEEDS.start < 6
    phase_vector = (rng.randrange(3),) * len(generator.LENGTHS) if common else (
        tuple(rng.randrange(3) for _ in generator.LENGTHS))
    if not common and len(set(phase_vector)) == 1:
        phase_vector = (phase_vector[0] + 1 if phase_vector[0] < 2 else 0, *phase_vector[1:])
    reset, zero, reset_cuts = [], [], []
    for length, phase in zip(generator.LENGTHS, phase_vector, strict=True):
        prefix_length = TRIM + phase
        count, tail_length = divmod(length - prefix_length, 3)
        cut = rng.randint((count + 2) // 3, (2 * count) // 3)
        reset_cuts.append(cut)
        prefix = [rng.randrange(3) for _ in range(prefix_length)]
        tail = [rng.randrange(3) for _ in range(tail_length)]
        while True:
            left = generator.plant_trace(3 * cut, 0, rng)
            right = generator.plant_trace(3 * (count - cut), 0, rng)
            left_events, right_events = imperfect(left), imperfect(right)
            if left_events and right_events:
                missing = left_events[-1].index(0)
                doubled = right_events[0].index(2)
                if missing != doubled:
                    break
        correction = list(PHASES)
        correction[missing], correction[doubled] = doubled, missing
        reset_trace = prefix + left + right + tail
        zero_trace = prefix + left + [correction[c] for c in right] + tail
        # Identical draw seeds make the common prefix identical at glyph level.
        label_seed = rng.randrange(2**63)
        reset.append(generator.draw_labels(reset_trace, groups, Random(label_seed)))
        zero.append(generator.draw_labels(zero_trace, groups, Random(label_seed)))
    bad_panel = (seed - SEEDS.start) % len(reset)
    bad_phase = phase_vector[bad_panel]
    bad_triplet = (reset_cuts[bad_panel] + 2) % ((len(reset[bad_panel]) - TRIM - bad_phase) // 3)
    start = TRIM + bad_phase + 3 * bad_triplet
    illegal = [body.copy() for body in reset]
    body = illegal[bad_panel]
    previous = body[start - 1]
    following = body[start + 3] if start + 3 < len(body) else None
    for i in range(start, start + 3):
        previous = rng.choice([glyph for glyph in groups[0] if glyph not in (previous, following)])
        body[i] = previous
    return {"seed": seed, "chart": sorted(chart.items()), "phases": phase_vector,
            "reset_cuts": reset_cuts, "illegal_triplet": (bad_panel, bad_triplet),
            "arms": {"reset": reset, "zero": zero, "illegal": illegal}}


def controls(resume_completed=0):
    began = process_time()
    generator = w049()
    packets = [packet(seed, generator) for seed in SEEDS]
    write_json(GENERATED, "packets.json", packets)
    rows = []
    for item in packets:
        chart = dict(item["chart"])
        phases = item["phases"]
        choices = [(phase,) for phase in phases]
        planted_tapes = make_tapes(item["arms"]["reset"], choices)
        for arm, bodies in item["arms"].items():
            earlier = len(rows) < resume_completed
            row_began = process_time()
            assert all(all(a != b for a, b in itertools.pairwise(body)) for body in bodies)
            tape_choices = make_tapes(bodies, choices)
            if arm == "zero":
                for original, altered in zip(planted_tapes, tape_choices, strict=True):
                    for left, right in zip(original[0][1], altered[0][1], strict=True):
                        assert sorted(class_events([left], chart)[0]) == sorted(class_events([right], chart)[0])
            row = {"seed": item["seed"], "arm": arm, "phases": phases}
            for classes in (1, 3):
                known = chart if classes == 3 else {g: 0 if c == 0 else -1 for g, c in chart.items()}
                valid_cuts = [options_for(options[0][1], known, classes) for options in tape_choices]
                supplied = all(valid_cuts)
                assert supplied == (arm != "illegal")
                if arm == "reset":
                    assert all(cut in options for cut, options in zip(item["reset_cuts"], valid_cuts))
                    if classes == 3:
                        assert all(None not in options for options in valid_cuts)
                elif arm == "zero":
                    assert all(None in options for options in valid_cuts)
                else:
                    bad_panel, bad_triplet = item["illegal_triplet"]
                    assert [i for i, options in enumerate(valid_cuts) if not options] == [bad_panel]
                    assert class_events(tape_choices[bad_panel][0][1], chart)[bad_triplet] == (3, 0, 0)
                result, seconds = None, None
                if not earlier:
                    formula = assemble(tape_choices, LABELS, classes)
                    with Glucose42(bootstrap_with=formula.clauses) as kernel:
                        actual = kernel.solve(assumptions=formula.assumptions(known))
                        assert actual == supplied
                        if actual:
                            replay_witness(tape_choices, formula.witness(kernel.get_model()),
                                           classes, LABELS)
                    with Glucose42(bootstrap_with=formula.clauses) as kernel:
                        started = process_time()
                        result = solve(kernel, CONTROL_CAP)
                        seconds = process_time() - started
                        if result:
                            replay_witness(tape_choices, formula.witness(kernel.get_model()),
                                           classes, LABELS)
                row[f"classes_{classes}"] = {
                    "supplied_feasible": supplied,
                    "panels_pass_at_chart": sum(map(bool, valid_cuts)),
                    "panels_no_cut_at_chart": sum(None in options for options in valid_cuts),
                    "chart_free": {True: "SAT", False: "solver_UNSAT", None: "UNKNOWN"}[result],
                    "chart_free_cpu": seconds,
                }
            row["previous_checkpoint_stdout"] = earlier
            row["finish_cpu_in_this_invocation"] = process_time() - row_began
            rows.append(row)
            write_json(RESULTS, "controls.json",
                       {"rows": rows, "resumed_completed": resume_completed,
                        "cpu_seconds": process_time() - began})
            if not earlier:
                print(item["seed"], arm, row["classes_1"]["chart_free"],
                      row["classes_3"]["chart_free"], row["finish_cpu_in_this_invocation"],
                      flush=True)
    data = {"rows": rows, "resumed_completed": resume_completed,
            "cpu_seconds": process_time() - began}
    write_json(RESULTS, "controls.json", data)
    return data


if __name__ == "__main__":
    arguments = sys.argv[1:]
    resume_completed = int(arguments[1]) if arguments[:1] == ["--resume"] else 0
    if not arguments:
        print(tiny(), flush=True)
    controls_result = controls(resume_completed)
    for arm in ("reset", "zero", "illegal"):
        for layer in ("classes_1", "classes_3"):
            rows = [r[layer] for r in controls_result["rows"] if r["arm"] == arm]
            print(arm, layer, Counter(r["chart_free"] for r in rows),
                  sum(r["panels_no_cut_at_chart"] for r in rows), flush=True)
    print("control CPU", controls_result["cpu_seconds"], flush=True)
