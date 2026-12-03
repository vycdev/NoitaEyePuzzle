"""Measure what the matched edits can change inside the selected triplets."""

import argparse
import itertools
from collections import Counter
from fractions import Fraction
from time import perf_counter

import run
import common as c
import opaque
from generate import swap_neighborhood
from grade import W049

import audit
import replay


WIDTHS = (12, 24, None)
ZERO_SCORE = (0, 0, 0, False)


def width_key(width):
    return "all" if width is None else str(width)


def windows(body, phase, width):
    starts = [p for p in range(phase, len(body) - 2, 3) if p >= opaque.PROTECT]
    return [(p, tuple(body[p:p + 3])) for p in starts[:width]]


def shape_mask(values):
    a, b, d = values
    if a == b == d:
        return -1
    if a == b:
        return 3
    if a == d:
        return 5
    if b == d:
        return 6
    return 0


def literal_swaps(bodies, chart, phase):
    all_counts, feasible = Counter(), []
    tested = 0
    for bi, body in enumerate(bodies):
        cls = [chart[glyph] for glyph in body]
        legal_starts = range(phase, len(body) - 2, 3)
        masks = {p: shape_mask(cls[p:p + 3]) for p in legal_starts}
        location = {p + step: p for p in legal_starts for step in range(3)}
        for left, right in itertools.combinations(range(opaque.PROTECT, len(body)), 2):
            tested += 1
            if cls[left] == cls[right]:
                continue
            changed = {left: cls[right], right: cls[left]}
            starts = {location[p] for p in changed if p in location}
            if any(shape_mask([changed.get(p, cls[p]) for p in range(start, start + 3)]) != masks[start]
                   for start in starts):
                continue
            edited = list(body)
            edited[left], edited[right] = edited[right], edited[left]
            if any(a == b for a, b in zip(edited, edited[1:])):
                continue
            edited_classes = [chart[glyph] for glyph in edited]
            result = W049.score_split([edited_classes], phase)
            assert result["class_violations"] == 0
            broken = result["recurrence_violations"]
            if broken:
                all_counts[broken] += 1
                feasible.append((broken, bi, left, right))
    best = min(all_counts)
    return best, [row[1:] for row in feasible if row[0] == best], dict(all_counts), tested


def rotation_support(body):
    for start in range(opaque.PROTECT, len(body) - 1):
        suffix = body[start:]
        if body[-1] == body[start]:
            continue
        options = []
        for offset in range(1, len(suffix)):
            if offset % 3 == 0 or body[start - 1] == suffix[offset]:
                continue
            changed = suffix[offset:] + suffix[:offset]
            if changed != suffix:
                edited = body[:start] + changed
                assert all(a != b for a, b in zip(edited, edited[1:]))
                options.append((offset, edited))
        if options:
            return start, options
    raise AssertionError("No admissible rotation")


def body_stats(rows, charts):
    all_profiles = [
        [[p, *audit.literal_counts(t, chart)] for p, t in rows] for chart in charts
    ]
    shared = [list(row) for row in sorted(set.intersection(*(set(map(tuple, values)) for values in all_profiles)))]
    marginal = audit.link_score([shared])
    joint = set.intersection(*(audit.score_again([values])[0] for values in all_profiles))
    assert set(marginal["verified"]) <= joint
    return (len(shared), len(marginal["verified"]), len(joint),
            bool(marginal["broken"] or marginal["bad"]))


def combine(first, second):
    return (min(18, first[0] + second[0]), min(4, first[1] + second[1]),
            min(4, first[2] + second[2]), first[3] or second[3])


def distributed(body_counts):
    total = Counter({ZERO_SCORE: 1})
    for distribution in body_counts:
        result = Counter()
        for a, na in total.items():
            for b, nb in distribution.items():
                result[combine(a, b)] += na * nb
        total = result
    return total


def qualified(row):
    cover, marginal, joint, veto = row
    return {
        "marginal": cover >= 18 and marginal >= 4,
        "marginal_veto": cover >= 18 and marginal >= 4 and not veto,
        "joint": cover >= 18 and joint >= 4,
        "joint_veto": cover >= 18 and joint >= 4 and not veto,
    }


def accepted(distribution):
    out = Counter()
    for row, occurrences in distribution.items():
        for name, result in qualified(row).items():
            out[name] += occurrences * result
    return dict(out)


def product(values):
    result = 1
    for n in values:
        result *= n
    return result


def mode_results(bodies, selected, swaps, rotations, charts, phase, width):
    plants = [windows(body, phase, width) for body in bodies]
    baseline = [body_stats(rows, charts) for rows in plants]
    planted_result = accepted(distributed([Counter({row: 1}) for row in baseline]))
    identity_swaps = 0
    control_swap = Counter()
    for index, left, right in swaps:
        changed = list(bodies[index])
        changed[left], changed[right] = changed[right], changed[left]
        queried = windows(changed, phase, width)
        identity_swaps += queried == plants[index]
        per_body = baseline.copy()
        per_body[index] = body_stats(queried, charts)
        control_swap.update(distributed([Counter({row: 1}) for row in per_body]))
    assert sum(control_swap.values()) == len(swaps)

    rotation_counts, rotation_equals = [], []
    for bi, (_, options) in enumerate(rotations):
        body_counts, equal = Counter(), 0
        for _, edited in options:
            queried = windows(edited, phase, width)
            equal += queried == plants[bi]
            body_counts[body_stats(queried, charts)] += 1
        rotation_counts.append(body_counts)
        rotation_equals.append(equal)
    control_rotation = distributed(rotation_counts)
    denominator = product(map(len, rotation_counts))  # Verify against the uncapped menu below.
    volume = product(len(options) for _, options in rotations)
    assert sum(control_rotation.values()) == volume
    assert volume >= denominator
    sampled = {}
    for arm, test in selected.items():
        if arm == "plant":
            continue
        observed = [body_stats(windows(body, phase, width), charts) for body in test]
        sampled[arm] = accepted(distributed([Counter({row: 1}) for row in observed]))

    return {
        "plant": planted_result,
        "plant_per_body": baseline,
        "sampled": sampled,
        "swap": {"eligible": len(swaps), "accepts": accepted(control_swap), "identical": identity_swaps},
        "rotation": {"eligible": volume, "accepts": accepted(control_rotation),
                     "identical": product(rotation_equals)},
    }


def row_eval(key, training, arms, truth, chartbank):
    phase, original_chart = truth["phase"], truth["chart"]
    chart = c.prior.canonical(original_chart)
    opaque.audit_tree(training, arms, truth)
    plant = arms["plant"]
    least, swaps, counts, tested = literal_swaps(plant, chart, phase)
    prior_least, prior_swaps, prior_counts = swap_neighborhood(plant, original_chart, phase, opaque.PROTECT)
    assert (least, swaps, counts) == (prior_least, prior_swaps, prior_counts)
    recorded = truth["swap"]
    assert {str(n): k for n, k in counts.items()} == {str(n): k for n, k in recorded["menu"].items()}
    assert tuple(recorded["edit"]) in swaps and least == recorded["violations"]
    rotated = [rotation_support(body) for body in plant]
    for bi, (start, opts) in enumerate(rotated):
        logged = truth["rotation"]
        assert start == logged["starts"][bi] and len(opts) == logged["eligible_per_body"][bi]
        assert dict(opts)[logged["offsets"][bi]] == arms["rotation"][bi]
        assert all(Counter(test) == Counter(plant[bi]) and test[:start] == plant[bi][:start]
                   for _, test in opts)

    scores = {}
    modes = {"true_chart": [chart]}
    if chartbank is not None:
        assert chart in chartbank
        modes["exact"] = chartbank
    for mode, charts in modes.items():
        scores[mode] = {width_key(width): mode_results(plant, arms, swaps, rotated, charts, phase, width)
                        for width in WIDTHS}
    print(f"locality {key} {len(swaps)} minimal swaps, {sum(len(opts) for _, opts in rotated)} body rotations",
          flush=True)
    return {"phase": phase, "transpositions_checked": tested, "break_histogram": counts,
            "smallest_positive_breaks": least, "rotation_counts": [len(opts) for _, opts in rotated],
            "scores": scores}


def summarize(rows, mode, width):
    plants, samples, rates, menu, identical = Counter(), {}, {}, Counter(), Counter()
    count = 0
    for packet in rows.values():
        if mode not in packet["scores"]:
            continue
        count += 1
        group = packet["scores"][mode][width]
        plants.update(group["plant"])
        for arm in ("swap", "rotation"):
            samples.setdefault(arm, Counter()).update(group["sampled"][arm])
            null = group[arm]
            menu[arm] += null["eligible"]
            identical[arm] += Fraction(null["identical"], null["eligible"])
            values = rates.setdefault(arm, Counter())
            for rule, accepted_count in null["accepts"].items():
                values[rule] += Fraction(accepted_count, null["eligible"])
    return {
        "packets": count,
        "plants": dict(plants),
        "sampled_nulls": samples,
        "summed_conditional_menus": menu,
        "mean_identical_rate": {arm: float(n / count) for arm, n in identical.items()},
        "mean_acceptance": {arm: {k: float(n / count) for k, n in values.items()}
                            for arm, values in rates.items()},
    }


def compare(resume):
    started, wall = c.utc(), perf_counter()
    files = run.inputs()
    protocol = run.GENERATED / "locality_protocol.md"
    fresh_path = run.GENERATED / "locality_cases.json"
    if resume:
        correction = c.load(run.RESULTS / "locality_correction2.json")
        for path, key in ((run.RESULTS / "locality_correction.json", "prior_correction"),
                          (run.SCRIPTS / "locality.py", "source"),
                          (fresh_path, "fresh_inputs")):
            c.verify(path, correction[key])
    else:
        with protocol.open("xb") as f:
            f.write(run.NOTE.read_bytes())
        sources = {"protocol": c.record(protocol), "source": c.record(run.SCRIPTS / "locality.py"),
                   "replay_seal": c.record(run.RESULTS / "replay_seal.json"), "source_inputs": files}
        c.save(run.RESULTS / "locality_freeze.json", {"utc": c.utc(), **sources})
        c.save(fresh_path, {f"l{i:02d}": opaque.make_packet(run.seeds(i, "locality")) for i in range(48)})
    fresh = c.load(fresh_path)

    old_training = run.load_input("training", files)
    old_answers = run.load_input("answers", files)
    census = replay.read_census()["packets"]
    chartbanks = {
        key: [tuple(map(int, keytext)) for keytext in row["charts"]]
        for key, packet in census.items()
        for row in packet["phases"] if row.get("census") == "complete"
    }
    old = {key: row_eval(key, body, old_answers[key]["arms"], old_answers[key]["truth"], chartbanks.get(key))
           for key, body in old_training.items()}
    new = {key: row_eval(key, train, arms, truth, None) for key, (train, arms, truth) in fresh.items()}
    # Pre-registered finite probabilities weight packets equally within each cohort.
    aggregates = {
        name: {mode: {width_key(width): summarize(rows, mode, width_key(width)) for width in WIDTHS}
               for mode in modes}
        for name, rows, modes in (("primary", old, ("true_chart", "exact")),
                                  ("fresh", new, ("true_chart",)))
    }
    detailed = run.GENERATED / "locality_support.json"
    c.save(detailed, {"primary": old, "fresh": new})
    receipt = {"started_utc": started, "ended_utc": c.utc(), "wall_seconds": perf_counter() - wall,
               "primary_transpositions": sum(row["transpositions_checked"] for row in old.values()),
               "fresh_transpositions": sum(row["transpositions_checked"] for row in new.values()),
               "detailed": c.record(detailed), "fresh_inputs": c.record(fresh_path),
               "aggregates": aggregates}
    c.save(run.RESULTS / "locality.json", receipt)
    print(aggregates, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resume", action="store_true")
    compare(parser.parse_args().resume)
