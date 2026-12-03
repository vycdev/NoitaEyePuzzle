"""Screen the W200 fixed source tracts and carry out matched controls."""

import argparse
import hashlib
import json
import random
import subprocess
from itertools import groupby, product
from time import perf_counter

from scripts.work.W200 import protocol as p


def utc_now():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def first_occurrences(sequence):
    seen = {}
    return [seen.setdefault(value, i) for i, value in enumerate(sequence)]


def grade(tract, source_roots, ranks):
    """Compare equality classes without binding any held-out letters."""
    roots = first_occurrences(ranks)
    mismatch = next((i for i, (a, b) in enumerate(zip(source_roots, roots)) if a != b),
                    len(source_roots))
    if mismatch < tract.train:
        return [mismatch, min(source_roots[mismatch], roots[mismatch]), None]
    correct = sum(ranks[i] == ranks[source_roots[i]] for i in tract.forecast_offsets)
    witness = min(source_roots[mismatch], roots[mismatch]) if mismatch < len(roots) else None
    return [mismatch, witness, correct]


def corrected(raw, start, rate):
    initial = rate * start
    return [(value - initial - rate * i) % p.MODULUS for i, value in enumerate(raw)]


def score(tract, source_roots, raw, start, rate):
    return grade(tract, source_roots, corrected(raw, start, rate))


def repeat_constraint(source_roots):
    for j, i in enumerate(source_roots):
        if i != j:
            return i, j, pow(j - i, -1, p.MODULUS)
    raise ValueError("The fixed-rate reduction needs a repeated source letter")


def implied_rate(raw, constraint):
    i, j, reciprocal = constraint
    return (raw[j] - raw[i]) * reciprocal % p.MODULUS


def eligible(raw_length, assessment):
    return assessment is not None and assessment[0] == raw_length


def at_leg(leg, offset, tract, body):
    start = leg.start + offset
    end = start + len(tract.text)
    boundary = leg.end if tract.name == "jaw" else len(body)
    return (start, body[start:end]) if end <= boundary else None


def all_leg_scores(tract, legs, bodies, source_roots, constraint):
    result = []
    for leg in legs:
        arm = []
        for offset in p.OFFSETS:
            window = at_leg(leg, offset, tract, bodies[leg.panel])
            if window is None:
                arm.append(None)
                continue
            start, raw = window
            implied = implied_rate(raw, constraint)
            arm.append([score(tract, source_roots, raw, start, rate) for rate in (0, 1)]
                       + [[implied, score(tract, source_roots, raw, start, implied)]])
        result.append(arm)
    return result


def describe_fixed(pair, rate, size, counts):
    if any(leg is None for leg in pair):
        return
    left, right = (leg[rate] for leg in pair)
    counts["eligible"] += 1
    counts["longest_paired_consistent_prefix"] = max(
        counts["longest_paired_consistent_prefix"], min(left[0], right[0]))
    if eligible(size, left) and eligible(size, right):
        counts["full"] += 1
        if min(left[2], right[2]) >= p.MIN_FORECASTS:
            counts["qualified"] += 1


def describe_drift(pair, size, shared, counts):
    if any(leg is None for leg in pair):
        return
    (left_rate, left), (right_rate, right) = (leg[2] for leg in pair)
    counts["eligible_placements"] += 1
    if shared and left_rate != right_rate:
        return
    if eligible(size, left) and eligible(size, right):
        counts["full"] += 1
        if min(left[2], right[2]) >= p.MIN_FORECASTS:
            counts["qualified"] += 1


def screen(tracts, passages, bodies, retain_scores=False):
    summary = {}
    receipts = {}
    for name, tract in tracts.items():
        count_set = {}
        for group in ("all", "common"):
            count_set[group] = {
                "0": dict(eligible=0, full=0, qualified=0, longest_paired_consistent_prefix=0),
                "1": dict(eligible=0, full=0, qualified=0, longest_paired_consistent_prefix=0),
                "shared_rate": dict(eligible_placements=0, full=0, qualified=0),
                "independent_rates": dict(eligible_placements=0, full=0, qualified=0),
            }
        source_roots = first_occurrences(tract.text)
        constraint = repeat_constraint(source_roots)
        size = len(tract.text)
        receipts[name] = {}
        for passage, legs in passages.items():
            windows = all_leg_scores(tract, legs, bodies, source_roots, constraint)
            if retain_scores:
                receipts[name][passage] = windows
            for a, b in product(p.OFFSETS, repeat=2):
                pair = windows[0][a], windows[1][b]
                groups = ("all", "common") if a == b else ("all",)
                for group in groups:
                    counts = count_set[group]
                    for rate in (0, 1):
                        describe_fixed(pair, rate, size, counts[str(rate)])
                    describe_drift(pair, size, True, counts["shared_rate"])
                    describe_drift(pair, size, False, counts["independent_rates"])
        summary[name] = count_set
    return summary, receipts


def histogram_shuffle(rng, bundle):
    return ["".join(rng.sample(line, k=len(line))) for line in bundle]


def adjacent_mask(letters):
    return [a == b for a, b in zip(letters, letters[1:])]


def run_shuffle(rng, bundle):
    mask = adjacent_mask("".join(bundle))
    for attempt in range(1, 10001):
        draw = []
        for line in bundle:
            runs = ["".join(group) for _, group in groupby(line)]
            slots = {}
            for i, run in enumerate(runs):
                slots.setdefault(len(run), []).append(i)
            for group in slots.values():
                permutation = rng.sample([runs[i] for i in group], k=len(group))
                for i, run in zip(group, permutation):
                    runs[i] = run
            draw.append("".join(runs))
        if adjacent_mask("".join(draw)) == mask:
            return draw, attempt
    raise RuntimeError("The predeclared run-shuffle rejection sampler did not finish")


def summarize_null(summary):
    return {tract: {mode: counts["qualified"] for mode, counts in settings["all"].items()}
            for tract, settings in summary.items()}


def whole_menu_score(counts):
    return int(any(count for branch in counts.values() for count in branch.values()))


def null_trials(bundle, passages, bodies):
    results = {}
    for mode, seed in (("histogram", 200399), ("runs", 200400)):
        rng = random.Random(seed)
        draws = []
        for _ in range(399):
            trial, attempts = (histogram_shuffle(rng, bundle), 1) if mode == "histogram" else (
                run_shuffle(rng, bundle))
            summary, _ = screen(p.make_tracts(trial), passages, bodies)
            draws.append({"lines": trial, "draw_attempts": attempts,
                          "qualified": summarize_null(summary)})
        results[mode] = {"seed": seed, "draws": draws}
    return results


def plant_chart(rng, tract, start, rate):
    alphabet = sorted(set(tract.text))
    for attempt in range(1, 10001):
        chart = dict(zip(alphabet, rng.sample(range(p.MODULUS), k=len(alphabet))))
        raw = [(chart[letter] + rate * (start + i)) % p.MODULUS
               for i, letter in enumerate(tract.text)]
        if rate == 0 or not any(adjacent_mask(raw)):
            return chart, raw, attempt
    raise RuntimeError("The predeclared chart rejection sampler did not finish")


def positive_controls(tracts, passages):
    rng = random.Random(200024)
    plants = []
    for tract in tracts.values():
        source_roots = first_occurrences(tract.text)
        constraint = repeat_constraint(source_roots)
        length = len(tract.text)
        if len(tract.forecast_offsets) < p.MIN_FORECASTS:
            raise ValueError(f"Insufficient forecastable positions for plant {tract.name}")
        for _ in range(8):
            passage, legs = rng.choice(list(passages.items()))
            offsets = [rng.randrange(4) for _ in legs]
            starts = [leg.start + offset for leg, offset in zip(legs, offsets)]
            for rates in ((0, 0), (1, 1), (2, 82)):
                raw_pair = []
                chart_pair = []
                attempts = []
                for start, rate in zip(starts, rates):
                    chart, raw, tried = plant_chart(rng, tract, start, rate)
                    raw_pair.append(raw)
                    chart_pair.append(chart)
                    attempts.append(tried)
                    assessment = score(tract, source_roots, raw, start, rate)
                    if assessment != [length, None, len(tract.forecast_offsets)]:
                        raise ValueError("A supplied chart did not pass the crib predicate")
                    if implied_rate(raw, constraint) != rate:
                        raise ValueError("A supplied drift failed exact rate elimination")
                    inverse = {rank: letter for letter, rank in chart.items()}
                    decoded = "".join(inverse[n] for n in corrected(raw, start, rate))
                    if decoded != tract.text:
                        raise ValueError("Positive control did not invert")
                rate = rates[0]
                start = starts[0]
                raw = raw_pair[0]
                chart = chart_pair[0]
                forecast_at = tract.forecast_offsets[0]
                unused = next(n for n in range(p.MODULUS) if n not in chart.values())
                held_mutation = list(raw)
                held_mutation[forecast_at] = (unused + rate * (start + forecast_at)) % p.MODULUS
                forecast_failure = score(tract, source_roots, held_mutation, start, rate)
                if forecast_failure[0] != forecast_at or forecast_failure[2] != len(tract.forecast_offsets) - 1:
                    raise ValueError("Holdout mutation was not detected at the predicted position")
                second = next(i for i in range(1, tract.train) if source_roots[i] == i)
                collision = list(raw)
                collision[second] = (chart[tract.text[0]] + rate * (start + second)) % p.MODULUS
                collision_failure = score(tract, source_roots, collision, start, rate)
                if collision_failure != [second, 0, None]:
                    raise ValueError("Training collision was not detected")
                plants.append({
                    "tract": tract.name, "passage": passage, "offsets": offsets, "starts": starts,
                    "rates": rates, "charted": chart_pair, "raw": raw_pair, "attempts": attempts,
                    "holdout_mutation": [forecast_at, held_mutation[forecast_at]],
                    "collision_mutation": [second, collision[second]],
                })
    return plants


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--controls-only", action="store_true")
    args = parser.parse_args()
    start, clock = utc_now(), perf_counter()
    printed, bundle, runo_bounds = p.source_lines()
    passages = p.passages_from_atlas()
    tracts = p.make_tracts(bundle)
    plants = positive_controls(tracts, passages)
    if args.controls_only:
        print(f"{len(plants)} paired plants and {2 * len(plants)} paired perturbations passed")
        return
    controls_time = perf_counter()
    bodies = p.bodies_from_csv()
    summary, receipts = screen(tracts, passages, bodies, retain_scores=True)
    nulls = null_trials(bundle, passages, bodies)
    observed = whole_menu_score(summarize_null(summary))
    for arm in nulls.values():
        arm["any_qualified"] = sum(whole_menu_score(draw["qualified"]) for draw in arm["draws"])
        arm["inclusive_tail_numerator"] = 1 + sum(
            whole_menu_score(draw["qualified"]) >= observed for draw in arm["draws"])
    result = {
        "started_utc": start, "finished_utc": utc_now(), "seconds": perf_counter() - clock,
        "controls_seconds": controls_time - clock,
        "inputs_sha256": {str(path.relative_to(p.ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                          for path in (p.SOURCE, p.ATLAS, p.CSV)},
        "runo_header_and_next": runo_bounds, "printed": printed, "normalized": bundle,
        "passages": p.serialize_passages(passages), "body_lengths": {k: len(v) for k, v in bodies.items()},
        "stationary_containment": {"max_atlas_length": max(
            leg.end - leg.start for legs in passages.values() for leg in legs),
            "adjacent_equal_cells": sum(sum(adjacent_mask(body)) for body in bodies.values())},
        "plants": plants, "summary": summary, "observed_binary_score": observed,
        "leg_score_schema": ["stationary", "unit_drift", "[implied_rate, implied_rate_score]"],
        "assessment_schema": ["consistent_prefix_length", "earlier_witness_offset", "forecasts_correct"],
        "leg_scores": receipts, "nulls": nulls,
    }
    destination = p.RESULTS / "SCREEN.json"
    with destination.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, ensure_ascii=False, separators=(",", ":"))
        stream.write("\n")
    print(json.dumps({"summary": summary, "seconds": result["seconds"], "receipt": str(destination)}, indent=2))


if __name__ == "__main__":
    main()
