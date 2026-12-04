"""Compare cumulative rotation while conditioning on signed lag and panels."""

import json
import math
import random
import runpy
import time
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product

import model
import phase
import trial


ATLAS = model.ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
VIEWS = ("full", "masked")
ARMS = ("permutation", "circular")
SEED = trial.SEED + 1_000_000
SIZE = max(model.LENGTHS)


def geometry():
    w129 = runpy.run_path(str(model.ROOT / "scripts/work/W129/phase.py"))
    rows = w129["atlas_rows"]()
    masked_runs = w129["mask_runs"](rows)
    masked_cells = w129["positions"](masked_runs)
    exclusion = [set(range(model.PREFIX)) for _ in model.NAMES]
    for _, endpoints in rows:
        for panel, start, end in endpoints:
            exclusion[panel].update(range(start, end))
    for panel, size in enumerate(model.LENGTHS):
        assert masked_cells[panel] == tuple(t for t in range(size) if t not in exclusion[panel])
    return {
        "full": (phase.CELLS, tuple(((model.PREFIX, size),) for size in model.LENGTHS)),
        "masked": (masked_cells, masked_runs),
    }


def direct_strata(cells, steps, panels, packet=None):
    """Literal nested-loop audit, reconstructing the clock by repeated stepping."""
    shifts = tuple(model.stepped(steps, SIZE))
    strata = {}
    for a, b in phase.pairs_for(panels):
        observed = defaultdict(lambda: [0, 0, 0, 0])
        for t in cells[a]:
            for u in cells[b]:
                lag = u - t
                if lag % len(steps) == 0:
                    continue
                index = int(shifts[t] != shifts[u])
                observed[lag][index] += 1
                if packet is not None and packet[a][t] == packet[b][u]:
                    observed[lag][index + 2] += 1
        strata.update({(a, b, lag): counts for lag, counts in observed.items() if counts[0] and counts[1]})
    return strata


class Contrast:
    def __init__(self, cells, steps, panels):
        clock = model.rotations(steps, SIZE)
        position_sets = tuple(map(set, cells))
        observations = {}
        self.weights = {}
        self.strata = {}
        for a, b in phase.pairs_for(panels):
            by_lag = []
            for lag in range(1 - SIZE, SIZE):
                if lag % len(steps) == 0:
                    continue
                eligible = [t for t in cells[a] if t + lag in position_sets[b]]
                target = [t for t in eligible if clock[t] == clock[t + lag]]
                if 0 < len(target) < len(eligible):
                    by_lag.append((lag, eligible, set(target)))
                    self.strata[a, b, lag] = (len(target), len(eligible) - len(target))
            if by_lag:
                observations[a, b] = by_lag
        self.total = sum(target for target, _ in self.strata.values())
        self.control_total = sum(control for _, control in self.strata.values())
        self.panel_pairs = len(observations)
        self.powered = self.total >= phase.MIN_TARGET_PAIRS and self.panel_pairs >= phase.MIN_PANEL_PAIRS
        self.scale = math.lcm(*(count[1] for count in self.strata.values()))
        assert self.scale > 0
        for (a, b), by_lag in observations.items():
            weights = {}
            for lag, eligible, target in by_lag:
                yes, no = self.strata[a, b, lag]
                multiplier = yes * (self.scale // no)
                for t in eligible:
                    weights[SIZE * t + t + lag] = self.scale if t in target else -multiplier
            self.weights[a, b] = weights

    def counts(self, grouped):
        hit, tally = 0, 0
        for (a, b), weights in self.weights.items():
            left, right = grouped[a], grouped[b]
            weight = weights.get
            for label in left.keys() & right.keys():
                for t in left[label]:
                    for u in right[label]:
                        value = weight(SIZE * t + u, 0)
                        tally += value
                        hit += value > 0
        expected = Fraction(hit * self.scale - tally, self.scale)
        score = Fraction(tally, self.total * self.scale) if self.powered else None
        return hit, expected, score

    def details(self, counted):
        observed, expected, score = counted
        lag_sizes = Counter()
        for (_, _, lag), (target, _) in self.strata.items():
            lag_sizes[lag] += target
        return {
            "targets": self.total,
            "controls": self.control_total,
            "panel_pairs": self.panel_pairs,
            "strata": len(self.strata),
            "lags": sorted(lag_sizes.items()),
            "matched_targets": observed,
            "expected_from_matched_lags": float(expected),
            "expected_exact": str(expected),
            "excess": float(score) if score is not None else None,
            "powered": self.powered,
        }

    def audit(self, independent, counted):
        assert self.strata == {key: tuple(value[:2]) for key, value in independent.items()}
        observed = sum(row[2] for row in independent.values())
        expected = sum((Fraction(a * c, b) for a, b, _, c in independent.values()), start=Fraction(0))
        assert counted == (observed, expected, (observed - expected) / self.total if self.powered else None)


class View:
    def __init__(self, cells, runs):
        self.cells = cells
        self.runs = runs
        self.contrasts = {
            panels: tuple(Contrast(cells, steps, panels) for steps in model.STEPS)
            for panels in (phase.TRAIN, phase.HOLDOUT)
        }
        self.eligible = any(all(self.contrasts[panels][s].powered for panels in self.contrasts)
                            for s in range(len(model.STEPS)))

    def score(self, packet, panels, audit=False):
        grouped = {}
        for i in panels:
            positions = defaultdict(list)
            for t in self.cells[i]:
                positions[packet[i][t]].append(t)
            grouped[i] = positions
        comparisons = self.contrasts[panels]
        counted = tuple(stat.counts(grouped) for stat in comparisons)
        if audit:
            for stat, steps, result in zip(comparisons, model.STEPS, counted):
                stat.audit(direct_strata(self.cells, steps, panels, packet), result)
        return counted

    def test(self, packet, references, audit=False):
        train = self.score(packet, phase.TRAIN, audit)
        holdout = self.score(packet, phase.HOLDOUT, audit)
        report = []
        for i, (pre, post) in enumerate(zip(train, holdout)):
            early, late = pre[-1], post[-1]
            counts = {arm: 1 + sum(value >= late for value in draws)
                      for arm, draws in references.items()} if late is not None else {}
            flag = (
                early is not None and late is not None and early > 0 and late > 0
                and len(counts) == 2 and max(counts.values()) * 40 <= phase.REFERENCES + 1
            )
            report.append({
                "training": self.contrasts[phase.TRAIN][i].details(pre),
                "holdout": self.contrasts[phase.HOLDOUT][i].details(post),
                "tail_numerators": counts,
                "flag": flag,
            })
        return report


def clean(values, left, right):
    return left != values[0] and values[-1] != right and model.non_double(values)


class References:
    def __init__(self, packet, runs):
        self.packet = packet
        self.runs = runs
        self.segments = []
        for body, intervals in zip(packet, runs):
            plan = []
            for lo, hi in intervals:
                values = body[lo:hi]
                left = body[lo - 1] if lo > 0 else None
                right = body[hi] if hi < len(body) else None
                options = tuple(i for i in range(len(values))
                                if clean(values[i:] + values[:i], left, right))
                assert 0 in options
                plan.append((lo, hi, values, left, right, options))
            self.segments.append(plan)

    def draw(self, arm, rng):
        output = []
        max_attempts = 0
        for body, segments in zip(self.packet, self.segments):
            candidate = list(body)
            for lo, hi, values, left, right, options in segments:
                if arm == "circular":
                    index = rng.choice(options)
                    candidate[lo:hi] = values[index:] + values[:index]
                else:
                    for attempt in range(1, 10_001):
                        proposal = list(values)
                        rng.shuffle(proposal)
                        if clean(proposal, left, right):
                            candidate[lo:hi] = proposal
                            max_attempts = max(max_attempts, attempt)
                            break
                    else:
                        raise RuntimeError("Lag-matched segment permutation capped")
            output.append(tuple(candidate))
        return tuple(output), max_attempts

    def audit(self, draw, cells):
        for original, result, segments, live in zip(self.packet, draw, self.segments, cells):
            eligible = set(live)
            assert model.non_double(result)
            assert all(a == b for i, (a, b) in enumerate(zip(original, result)) if i not in eligible)
            assert all(Counter(result[lo:hi]) == Counter(values) for lo, hi, values, *_ in segments)

    def sample(self, view, arm, seed, audit=False):
        rng = random.Random(seed)
        maxima = []
        max_attempts = 0
        for replicate in range(phase.REFERENCES):
            draw, attempts = self.draw(arm, rng)
            max_attempts = max(max_attempts, attempts)
            check = audit and replicate in phase.AUDIT_DRAWS
            if check:
                self.audit(draw, view.cells)
            scored = view.score(draw, phase.HOLDOUT, check)
            maxima.append(max(row[-1] for row in scored if row[-1] is not None))
        return maxima, max_attempts


def compare_to_w129(packet, cells):
    census = {}
    clocks = tuple(tuple(model.stepped(steps, SIZE)) for steps in model.STEPS)
    for a, b in phase.pairs_for(phase.HOLDOUT):
        for t in cells[a]:
            for u in cells[b]:
                lag = abs(t - u)
                if lag % 17:
                    continue
                row = census.setdefault(lag, {"opportunities": 0, "matches": 0,
                                              "rotation_opportunities": [0, 0], "rotation_matches": [0, 0]})
                equal = packet[a][t] == packet[b][u]
                row["opportunities"] += 1
                row["matches"] += equal
                for s, clock in enumerate(clocks):
                    if clock[t] == clock[u]:
                        row["rotation_opportunities"][s] += 1
                        row["rotation_matches"][s] += equal
    assert sum(x["opportunities"] for x in census.values()) == 137
    assert sum(x["matches"] for x in census.values()) == 8
    return census


def case_references(view, packet, seeds, audit):
    observed = References(packet, view.runs)
    paired, attempts = observed.draw("permutation", random.Random(seeds[0]))
    observed.audit(paired, view.cells)
    permutation, p_attempts = observed.sample(view, "permutation", seeds[1], audit)
    circular, _ = observed.sample(view, "circular", seeds[2], audit)
    paired_circular, _ = References(paired, view.runs).sample(view, "circular", seeds[3], audit)
    return {
        "plant": view.test(packet, {"permutation": permutation, "circular": circular}, audit),
        "paired": view.test(paired, {"permutation": permutation, "circular": paired_circular}, audit),
        "max_attempts": max(attempts, p_attempts),
    }


def main():
    start = trial.utc()
    begin = time.perf_counter()
    views = {name: View(*configuration) for name, configuration in geometry().items()}
    sources = {language: model.source(language) for language in model.EDITIONS}
    legality = {}
    rng = random.Random(SEED)
    case_order = product(range(len(model.STEPS)), ("EN", "FI"), model.KEYWORDS,
                         model.SIGNS, range(trial.REPLICATES))
    cases = []
    for (schedule, language, keyword, sign, replicate) in case_order:
        plant_seed, *seeds = (rng.getrandbits(64) for _ in range(9))
        setting = (schedule, keyword, sign)
        legal_key = (schedule, language, keyword, sign)
        if legal_key not in legality:
            legality[legal_key] = model.legal_starts(sources[language], setting)
        packet, spans, attempts = trial.plant_packet(legality[legal_key], sources[language], setting, plant_seed)
        audit = keyword == model.KEYWORDS[0] and sign == model.SIGNS[0] and replicate == 0
        cases.append({
            "schedule": schedule,
            "language": language,
            "keyword": keyword,
            "sign": sign,
            "replicate": replicate,
            "spans_zero_based": spans,
            "plant_draw_attempts": attempts,
            "views": {name: case_references(view, packet, seeds[4 * i:4 * (i + 1)], audit)
                      for i, (name, view) in enumerate(views.items()) if view.eligible},
        })
        if len(cases) % 12 == 0:
            print(f"Lag matching completed {len(cases)}/48 plants", flush=True)
    qualified = {}
    for name in views:
        qualified[name] = []
        if not views[name].eligible:
            continue
        for schedule in range(len(model.STEPS)):
            correct, paired, wrong = 0, 0, 0
            for row in cases:
                results = row["views"][name]
                if row["schedule"] == schedule:
                    correct += results["plant"][schedule]["flag"]
                    paired += results["paired"][schedule]["flag"]
                else:
                    wrong += results["plant"][schedule]["flag"]
            qualified[name].append({
                "steps": model.STEPS[schedule],
                "correct_flags": correct,
                "paired_flags": paired,
                "wrong_flags": wrong,
                "qualified": correct >= 18 and paired <= 2 and wrong <= 2,
            })
    packet, _, _ = model.read_eye()
    eye = {}
    for name, view in views.items():
        refs = {}
        draw_plan = tuple(rng.getrandbits(64) for _ in ARMS)
        if any(q["qualified"] for q in qualified[name]):
            sampler = References(packet, view.runs)
            refs = {arm: sampler.sample(view, arm, seed, True)[0] for arm, seed in zip(ARMS, draw_plan)}
        eye[name] = {"seeds": draw_plan, "counts": view.test(packet, refs, True),
                     "reference_sizes": {arm: len(values) for arm, values in refs.items()}}
    for start_index in (0, 24):
        assert cases[start_index]["schedule"] == start_index // 24
    receipt = {
        "utc_start": start,
        "utc_end": trial.utc(),
        "elapsed_seconds": time.perf_counter() - begin,
        "source_pins": list(map(model.pin, model.EDITIONS.values())),
        "atlas_pin": model.pin(ATLAS),
        "seed": SEED,
        "geometry_cells": {name: tuple(map(len, view.cells)) for name, view in views.items()},
        "qualification": qualified,
        "eye": eye,
        "w129_period_17": compare_to_w129(packet, views["masked"].cells),
        "calibration_reference_packets": len(cases) * sum(v.eligible for v in views.values()) * 3 * phase.REFERENCES,
    }
    compact_cases = []
    for row in cases:
        for view in row["views"].values():
            for arm in ("plant", "paired"):
                for result in view[arm]:
                    for split in ("training", "holdout"):
                        del result[split]["lags"]
        compact_cases.append(row)
    # Keep case/reference-level evidence bulk-only and publish the compact summary.
    receipt["case_archive"] = model.write_json(model.GENERATED / "lag_cases.json", compact_cases)
    print(json.dumps(model.write_json(model.RESULTS / "lag_matched.json", receipt)))
    print(json.dumps(qualified))
    print(json.dumps({name: [(r["holdout"]["matched_targets"], r["holdout"]["targets"],
                             r["holdout"]["expected_from_matched_lags"], r["tail_numerators"])
                             for r in row["counts"]] for name, row in eye.items()}))


if __name__ == "__main__":
    main()
