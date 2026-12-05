"""Physical, pairwise and finite-oracle replay of the phase-homophone screen."""

from __future__ import annotations

import json
import random
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from time import perf_counter

from scripts.work.W263 import replay as published
from scripts.work.W399 import phase_homophones as primary, screen as run
from scripts.work.W399.homophone_replay import orders, physical_windows
from scripts.work.W399.phase_replay import independent_sieve
from scripts.work.W399.replay import canonical


def same_leg_conflict(plan, tapes, head_only=False):
    return any(not equal and tape[i] == tape[j] for leg, tape in zip(plan.same_phase, tapes) for i, j, equal in leg
               if not head_only or j < 18)


def teacher_cross_shifts(plan, glyphs, shifts):
    return set(shifts) - {(glyphs[1][j] - glyphs[0][i]) % 83 for i, j, equal in plan.cross_phase
                          if i < 18 and j < 18 and not equal}


def inverse_check(plan, words, glyphs, phase_tracks=None):
    if phase_tracks is None:
        phase_tracks = tuple(tuple((origin + i) % plan.p for i in range(39)) for origin in (0, plan.q))
    if same_leg_conflict(plan, glyphs, head_only=True):
        return "teacher", None
    if plan.law == "independent":
        candidates = None
    else:
        candidates = teacher_cross_shifts(plan, glyphs, range(83) if plan.law == "shift" else (0,))
        if not candidates:
            return "teacher_shift", None
    forecast = []
    for side, (word, tape) in enumerate(zip(words, glyphs)):
        track, opposite = phase_tracks[side], phase_tracks[1 - side]
        predictions = {}
        for i in range(18, 39):
            same = [word[j] for j in range(18) if track[i] == track[j] and tape[i] == tape[j]]
            if same:
                predictions[i] = same[0]
            elif candidates and len(candidates) <= 18:
                other = {glyphs[1 - side][j]: words[1 - side][j] for j in range(18) if opposite[j] == track[i]}
                letters = [other.get((tape[i] + d * (-1 if side else 1)) % 83) for d in candidates]
                if letters and letters[0] is not None and all(letter == letters[0] for letter in letters):
                    predictions[i] = letters[0]
        forecast.append(predictions)
    if min(map(len, forecast)) < 5:
        return "too_few_forecasts", None
    if any(words[side][i] != letter for side, predictions in enumerate(forecast) for i, letter in predictions.items()):
        return "forecast_conflict", None
    if same_leg_conflict(plan, glyphs):
        return "continuation", None
    if candidates is not None:
        candidates -= {(glyphs[1][j] - glyphs[0][i]) % 83 for i, j, equal in plan.cross_phase if not equal}
        if not candidates:
            return "continuation_shift", None
    return "hit", {"letters": forecast, "shifts": None if candidates is None else sorted(candidates)}


def disjoint_score(hits, positions):
    groups = defaultdict(set)
    for key, plan in hits:
        groups[(key[2], plan.law, plan.p)].add(key)
    score = 0
    for entries in groups.values():
        score = max(score, 1)
        position_sets = [set().union(*positions[key]) for key in entries]
        if any(a.isdisjoint(b) for a, b in combinations(position_sets, 2)):
            return 2
    return score


def all_allowed_edge_oracle():
    checked = 0
    for n in range(2, 5):
        options = [tuple(enumerate(p)) for p in permutations(range(n))]
        for bits in range(1 << (n * n)):
            edges = {(a, b) for a in range(n) for b in range(n) if (bits >> (n * a + b)) & 1}
            degree = [sum(a == i for a, _ in edges) for i in range(n)] + [sum(b == i for _, b in edges) for i in range(n)]
            if (min(degree) - 1) * 2 < n - 1:
                continue
            supported = {edge for perfect in options if edges.issuperset(perfect) for edge in perfect}
            if supported != edges:
                raise ValueError("An allowed case failed the small Hall graph oracle")
            checked += 1
    return checked


def true_forcing_oracle():
    tested = 0
    ranks_tested = 0
    for n in (3, 5):
        truth_tables = tuple(product("AB", repeat=n))
        shifts = frozenset(range(n))
        for observed in product(range(n), repeat=4):
            for quotes in product("AB", repeat=4):
                heads = [dict(zip(glyphs, text)) for glyphs, text in zip((observed[:2], observed[2:]), (quotes[:2], quotes[2:]))]
                if any(heads[i // 2][rank] != letter for i, (rank, letter) in enumerate(zip(observed, quotes))):
                    continue
                exact = [(shift, chart) for shift in shifts for chart in truth_tables
                         if all(chart[(rank - (shift if i >= 2 else 0)) % n] == quotes[i]
                                for i, rank in enumerate(observed))]
                computed = primary.shift_mask({0: heads[0]}, {0: heads[1]}, shifts, n)
                if computed != {shift for shift, _ in exact}:
                    raise ValueError("The teacher shifts disagree with complete binary decoding")
                if exact:
                    for side, rank in product(range(2), range(n)):
                        possible = {chart[(rank - (shift if side else 0)) % n] for shift, chart in exact}
                        forced = next(iter(possible)) if len(possible) == 1 else None
                        actual = primary.forced_letter(heads[side], heads[1 - side], rank, computed, 1 if side == 0 else -1, n)
                        if forced != actual:
                            raise ValueError("Universal teacher forecast differs from complete binary chart oracle")
                        ranks_tested += 1
                tested += 1
    return tested, ranks_tested


def round_trip(packet, plan, positions, words):
    body = packet["bodies"]
    if any(a == b for leg in body.values() for a, b in zip(leg, leg[1:])):
        raise ValueError("A phase-homophone plant has an adjacent repeat")
    total_cross = total_alternates = total_mutations = 0
    reached = []
    for item in packet["truth"]:
        key = tuple(item["key"])
        region = positions[key]
        glyphs = [[body[p][i] for p, i in leg] for leg in region]
        outcome, data = inverse_check(plan, words, glyphs)
        if outcome != "hit" or canonical(data) != item["forecast"]:
            raise ValueError("Independent control forecast replay disagrees")
        if data["shifts"] is not None and item["shift"] not in data["shifts"]:
            raise ValueError("Supplied shift not contained in the exact compatibility interval")
        homophones = defaultdict(set)
        for side, (word, tape) in enumerate(zip(words, glyphs)):
            offset = plan.q if side else 0
            legal = item["chart"][side]
            for phase in legal:
                used = [value for ranks in phase.values() for value in ranks]
                if len(set(used)) != len(used):
                    raise ValueError("Synthetic phase chart has overlapping inverse classes")
            for i, (letter, rank) in enumerate(zip(word, tape)):
                normalized = (rank - (item["shift"] if side else 0)) % 83
                phase = (offset + i) % plan.p
                if normalized not in legal[phase][letter]:
                    raise ValueError("Synthetic phase homophone cannot exactly re-encode")
                homophones[(side, phase, letter)].add(normalized)
            own = {(j % plan.p, tape[j]) for j in range(18)}
            total_cross += sum((i % plan.p, tape[i]) not in own for i in data["letters"][side])
        total_alternates += any(len(values) > 1 for values in homophones.values())
        if item["mutation"] is not None:
            side, index, changed = item["mutation"]
            glyphs[side][index] = changed
            if inverse_check(plan, words, glyphs)[0] != "forecast_conflict":
                raise ValueError("The independent phase inverse did not catch a taught-glyph substitution")
            total_mutations += 1
        reached.append(set().union(*region))
    if len(reached) != 2 or not reached[0].isdisjoint(reached[1]) or total_alternates != 2 or (
            packet["cross_only_required"] and total_cross == 0):
        raise ValueError("Incomplete disjoint, genuine homophone, or cross-forecast control")
    return total_cross, total_mutations


def main():
    start = perf_counter()
    atlas, (bodies, trigrams) = published.load_atlas(), published.physical_bodies()
    coordinates, _ = physical_windows(atlas, bodies)
    receipt = json.loads((run.OUT / "PHASE_HOMOPHONES.json").read_text(encoding="utf-8"))
    primary_receipt = json.loads((run.OUT / "PRIMARY.json").read_text(encoding="utf-8"))
    quotes = primary_receipt["quotes"]
    words = {order: tuple(a + b for a, b in zip(heads, tails)) for order, (heads, tails) in orders(quotes).items()}
    phase_menu, _ = independent_sieve(quotes)
    allowed = {}
    for order, settings in phase_menu.items():
        accepted = []
        for plan in settings:
            own = [sum(any(a == side for a, _ in options) for options in forecasts)
                   for side, forecasts in enumerate(plan.sources)]
            if plan.law != "shift" or plan.p < 5 or min(own) >= 5:
                accepted.append(plan)
        allowed[order] = accepted
    if {a: [[r.p, r.q, r.law] for r in b] for a, b in allowed.items()} != receipt["eligible_source_settings"]:
        raise ValueError("Phase inverse source sieves disagree")
    metrics = defaultdict(Counter)
    local = Counter()
    candidates = []
    verified = []
    for key, region in coordinates.items():
        tapes = [[bodies[p][i] for p, i in leg] for leg in region]
        for plan in allowed[key[2]]:
            status, details = inverse_check(plan, words[key[2]], tapes)
            arm = f"{key[2]}/{plan.law}"
            metrics[arm][status] += 1
            if status == "hit":
                verified.append((key, plan))
            if same_leg_conflict(plan, tapes):
                continue
            local[arm] += 1
            if plan.law != "shift":
                continue
            known = [{(i % plan.p, rank) for i, rank in enumerate(tape[:18])} for tape in tapes]
            if all(sum((i % plan.p, tape[i]) in own or (plan.p < 5 and any(a != side for a, _ in comparisons))
                       for i, comparisons in enumerate(options, 18)) >= 5
                   for side, (tape, own, options) in enumerate(zip(tapes, known, plan.sources))):
                candidates.append((key, plan, tapes))
    if canonical(metrics) != receipt["eye_stages"] or local != receipt["full_local"] or len(candidates) != receipt["null_shift_cells_per_menu"]:
        raise ValueError("Phase-homophone charts disagree with the independent Eye census")
    for arm, prior in receipt["scores"].items():
        actual = disjoint_score([(key, plan) for key, plan in verified if f"{key[2]}/{plan.law}" == arm], coordinates)
        if actual != prior["score"]:
            raise ValueError("Phase-homophone disjoint scores disagree")
    rng = random.Random(399225310)
    names = [glyph for glyph in range(83) if glyph != 66]
    fixed_hits = [(key, plan) for key, plan in verified if plan.law != "shift"]
    for expected in receipt["null_scores"]:
        transform = dict(zip(names, rng.sample(names, len(names))))
        transform[66] = 66
        hits = fixed_hits.copy()
        for key, plan, tapes in candidates:
            shifted = [[transform[rank] for rank in tape] for tape in tapes]
            if inverse_check(plan, words[key[2]], shifted)[0] == "hit":
                hits.append((key, plan))
        if expected != disjoint_score(hits, coordinates):
            raise ValueError("A phase-homophone null score disagrees")
    path = run.GENERATED / "phase_homophone_controls.json"
    if receipt["controls_checksum"] != run.digest(path):
        raise ValueError("Phase-homophone control digest changed")
    indexed = {(order, plan.law, plan.p, plan.q): plan for order, settings in allowed.items() for plan in settings}
    cross = damaged = 0
    cohorts = Counter()
    for case in json.loads(path.read_text(encoding="utf-8")):
        name = case["order"], case["law"], case["p"], case["q"]
        gained, changed = round_trip(case, indexed[name], coordinates, words[case["order"]])
        cross += gained
        damaged += changed
        cohorts[name[:2]] += 1
    if len(cohorts) != 6 or set(cohorts.values()) != {8}:
        raise ValueError("Phase-homophone synthetic cohorts are incomplete")
    toy, forced = true_forcing_oracle()
    result = {"physical_trigrams": trigrams, "eye_phase_homophone_cells": sum(sum(c.values()) for c in metrics.values()),
              "drawn_nulls": len(receipt["null_scores"]), "shift_null_prequalified_sites_per_menu": len(candidates),
              "verified_controls": [[*k, n] for k, n in sorted(cohorts.items())], "cross_only_positive_forecasts": cross,
              "mutations_rejected": damaged, "binary_chart_cases": toy, "binary_forecast_cells": forced,
              "exhaustive_hall_graphs": all_allowed_edge_oracle(), "runtime_seconds": perf_counter() - start}
    run.write_json(run.OUT / "PHASE_HOMOPHONE_REPLAY.json", result)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
