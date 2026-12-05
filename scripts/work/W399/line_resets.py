"""Frozen line-reset phases and independent rank/position replay for W399."""

from __future__ import annotations

import argparse
import csv
import json
import random
from collections import Counter, defaultdict
from itertools import combinations
from time import perf_counter
from typing import NamedTuple

from scripts import corpus
from scripts.work.W263 import replay as published
from scripts.work.W399 import homophones, phase_homophones as inverse, phase_homophone_replay as inverse_check
from scripts.work.W399 import phase_replay, phases, screen as run
from scripts.work.W399.homophone_replay import orders, physical_windows
from scripts.work.W399.replay import canonical

MODELS = ("injective", "homophonic")
RESETS = ("own", "unison")


class Setting(NamedTuple):
    model: str
    reset: str
    plan: tuple

    @property
    def parameter(self):
        return self.model, self.reset, self.plan.law, self.plan.p, self.plan.q


def phase_menu():
    for reset in RESETS:
        for p in range(1, 43):
            for q in range(p):
                yield reset, "common", p, q
                yield reset, "shift", p, q
            if reset == "own" and p <= 21:
                yield reset, "independent", p, 0


def make_settings(quotes, replay=False):
    grids = {}
    counts = {}
    for order, (heads, tails) in orders(quotes).items():
        words = tuple(a + b for a, b in zip(heads, tails))
        current = []
        source_counts = Counter()
        for reset, law, p, q in phase_menu():
            starts = (0, q)
            if replay:
                # Independently assign each printed line a phase origin and a zero-based local index.
                origins = ((0, 0), (q, q if reset == "own" else 0))
                tracks = tuple(tuple((origin + i) % p for line, origin in zip((head, tail), leg)
                                     for i, _ in enumerate(line)) for head, tail, leg in zip(heads, tails, origins))
                opportunity, base = phase_replay.expected_plan(words, p, q, law, tracks)
                own = [sum(any(teacher_side == side for teacher_side, _ in entries) for entries in side_options)
                       for side, side_options in enumerate(base.sources)] if base is not None else ()
            else:
                keys = tuple(phases.phase_keys(head, p, start) + phases.phase_keys(tail, p, start if reset == "own" else 0)
                             for head, tail, start in zip(heads, tails, starts))
                teachers = [set(leg[:18]) for leg in keys]
                shared = teachers[0] | teachers[1]
                own = [sum(key in teacher for key in leg[18:]) for teacher, leg in zip(teachers, keys)]
                opportunity = tuple(own) if law == "independent" else tuple(sum(key in shared for key in leg[18:]) for leg in keys)
                base = phases.Plan(p, q, law, keys, opportunity) if min(opportunity) >= 5 else None
                tracks = None
            for model in MODELS:
                source_counts[(model, reset, law, "declared")] += 1
                if base is None or (model == "homophonic" and law == "shift" and p >= 5 and min(own) < 5):
                    continue
                source_counts[(model, reset, law, "eligible")] += 1
                current.append((Setting(model, reset, base), tracks))
        grids[order] = current
        counts[order] = [[*key, n] for key, n in sorted(source_counts.items())]
    return grids, counts


def evaluate(setting, glyphs, words=None, tracks=None):
    plan = setting.plan
    if tracks is not None:
        if setting.model == "injective":
            return phase_replay.phase_grade(plan, glyphs)
        return inverse_check.inverse_check(plan, words, glyphs, tracks)
    grader = phases.grade if setting.model == "injective" else inverse.grades
    return grader(plan, glyphs)


def possible_for_null(setting, glyphs, words=None, tracks=None):
    plan = setting.plan
    if plan.law != "shift":
        return False
    if tracks is None:
        if setting.model == "injective":
            return all(phases.chart(keys, tape) is not None for keys, tape in zip(plan.keys, glyphs))
        return inverse.null_potential(plan, glyphs)
    if setting.model == "injective":
        return not phase_replay.phase_conflict(plan, glyphs)
    if inverse_check.same_leg_conflict(plan, glyphs):
        return False
    for side, (track, tape) in enumerate(zip(tracks, glyphs)):
        learned = {(phase, rank) for phase, rank in zip(track[:18], tape[:18])}
        eligible = sum((track[i], tape[i]) in learned or (plan.p < 5 and any(a != side for a, _ in choices))
                       for i, choices in enumerate(plan.sources[side], 18))
        if eligible < 5:
            return False
    return True


def score(found, positions):
    groups = defaultdict(set)
    for key, setting in found:
        model, reset, law, p, _ = setting.parameter
        groups[(key[2], model, reset, law, p)].add(key)
    results = {}
    for type_key, keys in groups.items():
        family = "/".join(type_key[:-1])
        repeated = any(positions[a].isdisjoint(positions[b]) for a, b in combinations(keys, 2))
        results[family] = max(results.get(family, 0), 1 + repeated)
    return results


def test_data(grids, vectors, words):
    outcomes = defaultdict(Counter)
    hits = []
    shift_deck = []
    for key, glyphs in vectors.items():
        for setting, tracks in grids[key[2]]:
            status, details = evaluate(setting, glyphs, words[key[2]], tracks)
            arm = "/".join((key[2], *setting.parameter[:3]))
            outcomes[arm][status] += 1
            if status == "hit":
                hits.append((key, setting))
            if possible_for_null(setting, glyphs, words[key[2]], tracks):
                shift_deck.append((key, setting, tracks))
    return outcomes, hits, shift_deck


def null_maxima(vectors, spots, words, hits, shift_deck):
    rng = random.Random(399225311)
    labels = sorted(phases.RANKS - {66})
    invariant = [(key, setting) for key, setting in hits if setting.plan.law != "shift"]
    scores = []
    for _ in range(399):
        substitution = dict(zip(labels, rng.sample(labels, len(labels))))
        substitution[66] = 66
        support = invariant.copy()
        for key, setting, tracks in shift_deck:
            numbers = [[substitution[rank] for rank in tape] for tape in vectors[key]]
            if evaluate(setting, numbers, words[key[2]], tracks)[0] == "hit":
                support.append((key, setting))
        scores.append(max(score(support, spots).values(), default=0))
    return scores


def controls(grids, positions, lengths):
    rng = random.Random(39920261212)
    indices = {key: set().union(*legs) for key, legs in positions.items()}
    for order, settings in grids.items():
        locations = [key for key in positions if key[2] == order]
        disjoint = {a: [b for b in locations if indices[a].isdisjoint(indices[b])] for a in locations}
        for model in MODELS:
            for reset in RESETS:
                for law in phases.LAWS:
                    if reset == "unison" and law == "independent":
                        continue
                    possible = [setting for setting, _ in settings if setting.parameter[:3] == (model, reset, law)
                                and setting.plan.p >= 2 and (law != "shift" or min(inverse.own_source_opportunities(setting.plan)) >= 5)]
                    distinct = [setting for setting in possible if setting.plan.q and setting.plan.p <= 6]
                    bank = distinct or possible
                    if not bank:
                        # Period one can still qualify homophones, but has unavoidable doubles for injective charts.
                        raise ValueError(f"No phase-reset control available for {order}, {model}, {reset}, {law}")
                    for i in range(4):
                        setting = bank[i % len(bank)]
                        picked = rng.choice([k for k in locations if k[1] == (i % 2) and disjoint[k]])
                        pair = picked, rng.choice(disjoint[picked])
                        panels = {name: [None] * width for name, width in lengths.items()}
                        two = []
                        for key in pair:
                            d = rng.randrange(1, 83) if law == "shift" else 0
                            if model == "homophonic":
                                chart, raw, _ = inverse.generate(setting.plan, d, rng, False)
                            else:
                                chart, raw = phases.plant_plan(setting.plan, rng, d)
                            status, forecast = evaluate(setting, raw)
                            if status != "hit":
                                raise ValueError("An exactly encoded reset plant did not pass the forecasting rule")
                            for leg, ranks in zip(positions[key], raw):
                                for (panel, j), rank in zip(leg, ranks):
                                    panels[panel][j] = rank
                            two.append({"key": key, "shift": d, "chart": chart, "forecast": forecast})
                        homophones.fill_unplanted(panels, rng)
                        yield {"order": order, "setting": setting.parameter, "examples": two, "bodies": panels}


def compiled_body_seams():
    rows = {}
    points = defaultdict(set)
    with run.CSV.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            body = run.PANELS[row["message"]]
            pair = int(row["row_pair"])
            if body in rows and pair != rows[body]:
                points[body].add(int(row["index"]) - 1)
            rows[body] = pair
    return points


def physical_body_seams():
    data = corpus.load()
    points = defaultdict(set)
    for name in corpus.NAMES:
        triangles = corpus.triangles(data[name]["rows"])
        for i in range(2, len(triangles)):
            if triangles[i]["row_pair"] != triangles[i - 1]["row_pair"]:
                points[run.PANELS[name]].add(i - 1)
    return points


def cutoff_oracle():
    def signature(track):
        classes = {}
        return tuple(classes.setdefault(phase, len(classes)) for phase in track)

    n = 0
    for p in range(43, 161):
        for q in range(p):
            overlaps = [delta for delta in range(-20, 21) if (delta - q) % p == 0]
            replacement = overlaps[0] % 42 if overlaps else 21
            for reset in RESETS:
                long = tuple((origin + i) % p for origin, width in ((0, 18), (0, 21), (q, 18),
                             (q if reset == "own" else 0, 21)) for i in range(width))
                short = tuple((origin + i) % 42 for origin, width in ((0, 18), (0, 21), (replacement, 18),
                              (replacement if reset == "own" else 0, 21)) for i in range(width))
                if signature(long) != signature(short):
                    raise ValueError("Period cutoff did not preserve the position-equivalence system")
                n += 1
    return n


def replay_controls(cases, grids, positions, words):
    settings = {(order, *setting.parameter): (setting, track) for order, plans in grids.items() for setting, track in plans}
    cohort = Counter()
    for case in cases:
        arm = case["order"], *case["setting"]
        setting, tracks = settings[arm]
        body = case["bodies"]
        if any(a == b for leg in body.values() for a, b in zip(leg, leg[1:])):
            raise ValueError("Reset control changed the no-double property")
        regions = []
        for ex in case["examples"]:
            key = tuple(ex["key"])
            glyphs = [[body[p][i] for p, i in region] for region in positions[key]]
            for side, (track, word, observed) in enumerate(zip(tracks, words[key[2]], glyphs)):
                for phi, letter, rank in zip(track, word, observed):
                    entry = ex["chart"][side][phi][letter]
                    normalized = (rank - (ex["shift"] if side else 0)) % 83
                    if ((isinstance(entry, int) and normalized != entry)
                            or (not isinstance(entry, int) and normalized not in entry)):
                        raise ValueError("Independent line-reset re-encoding disagrees")
            status, witness = evaluate(setting, glyphs, words[key[2]], tracks)
            if status != "hit" or canonical(witness) != ex["forecast"]:
                raise ValueError("Independent line-reset forecast disagrees")
            regions.append(set().union(*positions[key]))
        if len(regions) != 2 or not regions[0].isdisjoint(regions[1]):
            raise ValueError("Reset plants used overlapping body positions")
        cohort[arm[:4]] += 1
    if len(cohort) != 20 or set(cohort.values()) != {4}:
        raise ValueError("Incomplete line-reset control cohort")
    return [[*key, n] for key, n in sorted(cohort.items())]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true")
    replay = parser.parse_args().replay
    start = perf_counter()
    quotes = run.read_quotes()
    words = {order: tuple(a + b for a, b in zip(heads, tails)) for order, (heads, tails) in orders(quotes).items()}
    if replay:
        bodies, trigrams = published.physical_bodies()
        coordinates, _ = physical_windows(published.load_atlas(), bodies)
        seams = physical_body_seams()
    else:
        bodies = run.read_csv()
        windows = homophones.geometry(run.read_atlas(), {p: len(body) for p, body in bodies.items()})
        coordinates = {window.key: tuple(tuple((panel, i) for i in range(begin, stop)) for panel, begin, stop in window.spans)
                       for window in windows}
        seams = compiled_body_seams()
    physical_sets = {key: set().union(*regions) for key, regions in coordinates.items()}
    numbers = {key: [[bodies[p][i] for p, i in leg] for leg in regions] for key, regions in coordinates.items()}
    path = run.GENERATED / "line_reset_controls.json"
    grids, source_counts = make_settings(quotes, replay=replay)
    if not replay:
        cases = list(controls(grids, coordinates, {p: len(body) for p, body in bodies.items()}))
        run.write_json(path, cases)
    outcomes, hits, null_work = test_data(grids, numbers, words)
    scores = score(hits, physical_sets)
    exposure = Counter(sum(leg[18][1] in seams[leg[18][0]] for leg in legs) for legs in coordinates.values())
    maxima = null_maxima(numbers, physical_sets, words, hits, null_work)
    observed = max((value for arm, value in scores.items() if arm.startswith("matched/")), default=0)
    found = {"eye_stages": outcomes, "source_counts": source_counts, "score_by_arm": scores,
             "native_row_seam_counts": dict(exposure), "null_scores": maxima, "shift_null_prequalified_cells": len(null_work),
             "inclusive_tail_numerator": 1 + sum(value >= observed for value in maxima), "tail_denominator": 400,
             "controls_checksum": run.digest(path)}
    if replay:
        prior = json.loads((run.OUT / "LINE_RESETS.json").read_text(encoding="utf-8"))
        if any(canonical(value) != prior[key] for key, value in found.items()):
            raise ValueError("Independent physical reset-phase census disagrees")
        verified = replay_controls(json.loads(path.read_text(encoding="utf-8")), grids, coordinates, words)
        found = {"physical_trigrams": trigrams, "verified_control_cohorts": verified,
                 "verified_long_period_phase_systems": cutoff_oracle(), "verified_nulls": len(maxima),
                 "verified_eye_cells": sum(sum(arm.values()) for arm in outcomes.values())}
    found["runtime_seconds"] = perf_counter() - start
    name = "LINE_RESET_REPLAY.json" if replay else "LINE_RESETS.json"
    run.write_json(run.OUT / name, found)
    keys = ("eye_stages", "source_counts", "null_scores", "verified_control_cohorts")
    print(json.dumps({key: value for key, value in found.items() if key not in keys}))


if __name__ == "__main__":
    main()
