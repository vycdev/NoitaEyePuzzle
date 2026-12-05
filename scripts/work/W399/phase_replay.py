"""Independent phase and physical-position checks for W399."""

from __future__ import annotations

import json
import random
from collections import Counter, defaultdict
from itertools import combinations
from time import perf_counter
from typing import NamedTuple

from scripts.work.W263 import replay as published
from scripts.work.W399 import screen as run
from scripts.work.W399.homophone_replay import orders, physical_windows
from scripts.work.W399.replay import canonical


class Plan(NamedTuple):
    p: int
    q: int
    law: str
    maximum: tuple
    same_phase: tuple
    cross_phase: tuple
    sources: tuple


def expected_plan(words, p, q, law, phase_tracks=None):
    if phase_tracks is None:
        phase_tracks = tuple(tuple((origin + i) % p for i in range(39)) for origin in (0, q))
    forecasts = []
    for side, word in enumerate(words):
        opportunities = []
        for i in range(18, 39):
            possible = [(teacher_side, j) for teacher_side in range(2) for j in range(18)
                        if (law != "independent" or teacher_side == side)
                        and phase_tracks[teacher_side][j] == phase_tracks[side][i]
                        and words[teacher_side][j] == word[i]]
            opportunities.append(possible)
        forecasts.append(opportunities)
    maximum = tuple(sum(bool(choices) for choices in opportunity) for opportunity in forecasts)
    if min(maximum) < 5:
        return maximum, None
    intra = tuple(tuple((i, j, word[i] == word[j]) for i, j in combinations(range(39), 2) if track[i] == track[j])
                  for word, track in zip(words, phase_tracks))
    cross = tuple((i, j, words[0][i] == words[1][j]) for i in range(39) for j in range(39)
                  if phase_tracks[0][i] == phase_tracks[1][j]) if law != "independent" else ()
    return maximum, Plan(p, q, law, maximum, intra, cross, tuple(forecasts))


def independent_sieve(quotes):
    sets = {}
    counts = {}
    for order, (heads, tails) in orders(quotes).items():
        words = tuple(a + b for a, b in zip(heads, tails))
        settings = []
        histogram = Counter()
        for p in range(1, 69):
            for q in range(p):
                maximum, plan = expected_plan(words, p, q, "common")
                for law in ("common", "shift"):
                    histogram[(law, p, *maximum)] += 1
                    if plan is not None:
                        settings.append(plan._replace(law=law))
                if q == 0 and p < 35:
                    own, separate = expected_plan(words, p, 0, "independent")
                    histogram[("independent", p, *own)] += 1
                    if separate is not None:
                        settings.append(separate)
        sets[order] = settings
        counts[order] = [[*k, n] for k, n in sorted(histogram.items())]
    return sets, counts


def phase_conflict(plan, tapes, head_only=False):
    return any(same != (tape[i] == tape[j]) for tape, intra in zip(tapes, plan.same_phase) for i, j, same in intra
               if not head_only or j < 18)


def limit_d(shifts, plan, tapes, head_only=False):
    allowed = set(shifts)
    a, b = tapes
    for i, j, same in plan.cross_phase:
        if head_only and (i >= 18 or j >= 18):
            continue
        delta = (b[j] + 83 - a[i]) % 83
        if same:
            allowed.intersection_update((delta,))
        else:
            allowed.discard(delta)
        if not allowed:
            break
    return allowed


def phase_grade(plan, tapes):
    if phase_conflict(plan, tapes, head_only=True):
        return "teacher", None
    possible = limit_d(range(83) if plan.law == "shift" else (0,), plan, tapes, head_only=True)
    if not possible:
        return "teacher_shift", None
    estimates = []
    for side, forecast in enumerate(plan.sources):
        predicted = {}
        for i, candidates in enumerate(forecast, 18):
            same = [tapes[teacher][j] for teacher, j in candidates if teacher == side]
            if same:
                predicted[i] = same[0]
            elif len(possible) == 1 and candidates:
                teacher, j = candidates[0]
                delta, = possible
                predicted[i] = (tapes[teacher][j] + (delta if side else -delta)) % 83
        estimates.append(predicted)
    if min(map(len, estimates)) < 5:
        return "forecast_unforced", None
    if any(tape[i] != rank for tape, predicted in zip(tapes, estimates) for i, rank in predicted.items()):
        return "forecast_conflict", None
    if phase_conflict(plan, tapes):
        return "continuation", None
    good_shifts = limit_d(possible, plan, tapes)
    if not good_shifts:
        return "continuation_shift", None
    return "hit", {"predictions": estimates,
                   "allowed_shifts": sorted(good_shifts) if plan.law != "independent" else None}


def direct_phase_cutoff():
    checked = 0
    for p in range(35, 161):
        teacher = set(range(18))
        left_tail = {i % p for i in range(18, 39)}
        if len(teacher & left_tail) >= 5:
            raise ValueError("An independent phase cutoff has a counterexample")
        if p >= 69:
            for q in range(p):
                right_teacher = {i % p for i in range(q, q + 18)}
                right_tail = {i % p for i in range(q + 18, q + 39)}
                if min(len(teacher & right_tail), len(right_teacher & left_tail)) >= 5:
                    raise ValueError("A shared phase cutoff has a counterexample")
                checked += 1
    return checked


def score_by_phases(witnesses, coordinates):
    groups = defaultdict(set)
    active = {(witness["key"][2], witness["law"]) for witness in witnesses}
    for witness in witnesses:
        key = witness["key"]
        groups[(key[2], witness["law"], witness["p"])].add(key)
    locs = {key: set().union(*legs) for key, legs in coordinates.items()}
    replicated = {(order, law) for (order, law, _), seen in groups.items()
                  if any(locs[a].isdisjoint(locs[b]) for a, b in combinations(seen, 2))}
    return {f"{order}/{law}": int((order, law) in active) + int((order, law) in replicated)
            for order in ("matched", "crossed") for law in ("common", "shift", "independent")}


def replay_controls(path, configs, coordinates, source_words):
    plans = {(order, plan.law, plan.p, plan.q): plan for order, entries in configs.items() for plan in entries}
    tested = Counter()
    for packet in json.loads(path.read_text(encoding="utf-8")):
        order, law, p, q = (packet[key] for key in ("order", "law", "p", "q"))
        plan = plans[(order, law, p, q)]
        body = packet["bodies"]
        if any(a == b for leg in body.values() for a, b in zip(leg, leg[1:])):
            raise ValueError("Synthesized phase bodies contain adjacent repeats")
        reached = []
        for example in packet["examples"]:
            key = tuple(example["site"])
            tracks = coordinates[key]
            tapes = [[body[panel][i] for panel, i in targets] for targets in tracks]
            for side, (tape, word) in enumerate(zip(tapes, source_words[order])):
                labels = example["tables"][side]
                if any(set(table) != set(run.ALPHABET) or len(set(table.values())) != len(run.ALPHABET) for table in labels):
                    raise ValueError("A synthetic phase chart is not injective")
                origin = q if side else 0
                delta = example["delta"] if side else 0
                for i, (plain, glyph) in enumerate(zip(word, tape)):
                    if (labels[(origin + i) % p][plain] + delta) % 83 != glyph:
                        raise ValueError("Synthetic phase encoding disagrees")
            outcome, record = phase_grade(plan, tapes)
            if (outcome != "hit" or list(map(len, record["predictions"])) != example["prediction_counts"]
                    or (law != "independent" and example["delta"] not in record["allowed_shifts"])):
                raise ValueError("Synthetic forecast replay disagrees")
            reached.append(set().union(*tracks))
        if len(reached) != 2 or not reached[0].isdisjoint(reached[1]) or packet["score"][f"{order}/{law}"]["score"] != 2:
            raise ValueError("Synthetic phase replication is not disjoint")
        tested[(order, law, p)] += 1
    for order in ("matched", "crossed"):
        for law in ("shift", "common", "independent"):
            if sum(num for (a, b, _), num in tested.items() if (a, b) == (order, law)) != 12:
                raise ValueError("Synthetic phase cohort incomplete")
    return [[*key, value] for key, value in sorted(tested.items())]


def main():
    start = perf_counter()
    atlas, (bodies, trigrams) = published.load_atlas(), published.physical_bodies()
    coords, _ = physical_windows(atlas, bodies)
    receipt = json.loads((run.OUT / "PHASES.json").read_text(encoding="utf-8"))
    primary = json.loads((run.OUT / "PRIMARY.json").read_text(encoding="utf-8"))
    quotes = primary["quotes"]
    word_sets = {order: tuple(a + b for a, b in zip(heads, tails)) for order, (heads, tails) in orders(quotes).items()}
    plans, exposures = independent_sieve(quotes)
    if exposures != receipt["source_phase_exposures"]:
        raise ValueError("Source forecast opportunity partitions differ")
    vectors = {key: tuple([bodies[p][i] for p, i in cells] for cells in legs) for key, legs in coords.items()}
    grades = defaultdict(Counter)
    hits = []
    potential_in_shift_nulls = []
    for key, glyphs in vectors.items():
        for plan in plans[key[2]]:
            stage, witness = phase_grade(plan, glyphs)
            grades[f"{key[2]}/{plan.law}"][stage] += 1
            if stage == "hit":
                hits.append({"key": key, "law": plan.law, "p": plan.p, "q": plan.q, **witness})
            if plan.law == "shift" and not phase_conflict(plan, glyphs):
                # Global relabeling leaves same-leg equality and hence this prerequisite invariant.
                potential_in_shift_nulls.append((key, plan))
    if canonical(grades) != receipt["eye_stages"]:
        raise ValueError("Eye periodic chart classifications disagree")
    if score_by_phases(hits, coords) != {key: value["score"] for key, value in receipt["scores"].items()}:
        raise ValueError("Eye periodic disjoint scores disagree")
    rank_choices = [value for value in range(83) if value != 66]
    rng = random.Random(399225309)
    fixed_hits = [witness for witness in hits if witness["law"] != "shift"]
    for item in receipt["nulls"]:
        permutation = dict(zip(rank_choices, rng.sample(rank_choices, len(rank_choices))))
        permutation[66] = 66
        null_hits = fixed_hits.copy()
        for key, plan in potential_in_shift_nulls:
            glyphs = [[permutation[glyph] for glyph in tape] for tape in vectors[key]]
            stage, witness = phase_grade(plan, glyphs)
            if stage == "hit":
                null_hits.append({"key": key, "law": plan.law, "p": plan.p, "q": plan.q, **witness})
        if max(score_by_phases(null_hits, coords).values()) != item["maximum"]:
            raise ValueError("Independent relabeling null maximum differs")
    path = run.GENERATED / "phase_controls.json"
    if run.digest(path) != receipt["controls_checksum"]:
        raise ValueError("Synthetic phase packet digest disagrees")
    synthetic = replay_controls(path, plans, coords, word_sets)
    result = {"physical_trigrams": trigrams, "eye_phase_cells": sum(sum(arm.values()) for arm in grades.values()),
              "verified_long_period_origins": direct_phase_cutoff(), "replayed_relabeling_menus": len(receipt["nulls"]),
              "shift_null_prequalified_sites_per_menu": len(potential_in_shift_nulls),
              "synthetic_counts": synthetic, "runtime_seconds": perf_counter() - start}
    run.write_json(run.OUT / "PHASE_REPLAY.json", result)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
