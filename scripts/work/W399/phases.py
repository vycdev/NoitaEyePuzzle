"""Finite predictive census for reversible phase-specific W399 charts."""

from __future__ import annotations

import json
import random
from collections import Counter, defaultdict
from itertools import combinations
from time import perf_counter
from typing import NamedTuple

from scripts.work.W399 import homophones, screen as run

LAWS = ("common", "shift", "independent")
RANKS = frozenset(range(83))


class Plan(NamedTuple):
    p: int
    q: int
    law: str
    keys: tuple
    opportunities: tuple


def phase_keys(word, p, q=0):
    return tuple(((q + i) % p, letter) for i, letter in enumerate(word))


def build_plans(quotes):
    grids = {}
    rows = {}
    for order, cuts in homophones.ordered_quotes(quotes).items():
        words = tuple(a + b for a, b in zip(*cuts))
        settings = []
        exposures = Counter()
        for p in range(1, 69):
            left = phase_keys(words[0], p)
            for q in range(p):
                right = phase_keys(words[1], p, q)
                own = [set(keys[:18]) for keys in (left, right)]
                shared = own[0] | own[1]
                overlap = tuple(sum(key in shared for key in keys[18:]) for keys in (left, right))
                for law in ("common", "shift"):
                    exposures[(law, p, *overlap)] += 1
                    if min(overlap) >= 5:
                        settings.append(Plan(p, q, law, (left, right), overlap))
                if q == 0 and p <= 34:
                    independent = tuple(sum(key in keys for key in leg[18:]) for keys, leg in zip(own, (left, right)))
                    exposures[("independent", p, *independent)] += 1
                    if min(independent) >= 5:
                        settings.append(Plan(p, 0, "independent", (left, right), independent))
        grids[order] = settings
        rows[order] = [[*key, count] for key, count in sorted(exposures.items())]
    return grids, rows


def chart(keys, glyphs):
    forward, inverse = {}, {}
    for (phase, letter), rank in zip(keys, glyphs):
        if forward.setdefault((phase, letter), rank) != rank or inverse.setdefault((phase, rank), letter) != letter:
            return None
    return forward


def allowed_shifts(left, right, candidates=RANKS):
    right_by_phase = defaultdict(list)
    for (phase, letter), rank in right.items():
        right_by_phase[phase].append((letter, rank))
    forced = None
    forbidden = set()
    for (phase, letter), a in left.items():
        for c, b in right_by_phase[phase]:
            d = (b - a) % 83
            if letter == c:
                if forced is not None and d != forced:
                    return set()
                forced = d
            else:
                forbidden.add(d)
    return (candidates if forced is None else candidates & {forced}) - forbidden


def grade(plan, glyphs):
    trained = [chart(keys[:18], tape[:18]) for keys, tape in zip(plan.keys, glyphs)]
    if None in trained:
        return "teacher", None
    if plan.law == "independent":
        candidates = None
    else:
        candidates = allowed_shifts(*trained, RANKS if plan.law == "shift" else {0})
        if not candidates:
            return "teacher_shift", None
    predictions = []
    for side, keys in enumerate(plan.keys):
        own, other = trained[side], trained[1 - side]
        expected = {}
        for i, key in enumerate(keys[18:], 18):
            if key in own:
                expected[i] = own[key]
            elif candidates is not None and len(candidates) == 1 and key in other:
                delta, = candidates
                expected[i] = (other[key] + (delta if side else -delta)) % 83
        predictions.append(expected)
    if min(map(len, predictions)) < 5:
        return "forecast_unforced", None
    if any(leg[i] != value for leg, predicted in zip(glyphs, predictions) for i, value in predicted.items()):
        return "forecast_conflict", None
    completed = [chart(keys, ranks) for keys, ranks in zip(plan.keys, glyphs)]
    if None in completed:
        return "continuation", None
    if candidates is not None:
        compatible = allowed_shifts(*completed, candidates)
        if not compatible:
            return "continuation_shift", None
        delta = min(compatible)
        left = completed[0] | {key: (rank - delta) % 83 for key, rank in completed[1].items()}
        enc = ([left[key] for key in plan.keys[0]], [(left[key] + delta) % 83 for key in plan.keys[1]])
    else:
        compatible = None
        enc = tuple([table[key] for key in keys] for table, keys in zip(completed, plan.keys))
    if enc != tuple(glyphs):
        raise ValueError("Phase chart failed to re-encode")
    return "hit", {"predictions": predictions, "allowed_shifts": sorted(compatible) if compatible is not None else None}


def census(grids, windows, bodies):
    support = defaultdict(dict)
    outcomes = defaultdict(Counter)
    witnesses = []
    for key, window in windows.items():
        glyphs = homophones.tapes(window, bodies)
        for plan in grids[key[2]]:
            state, witness = grade(plan, glyphs)
            outcomes[f"{key[2]}/{plan.law}"][state] += 1
            if state == "hit":
                support[(key[2], plan.law, plan.p)].setdefault(window.spans, key)
                if len(witnesses) < 20:
                    witnesses.append({"key": key, "law": plan.law, "p": plan.p, "q": plan.q, **witness})
    scores = {}
    for order in run.ORDERS:
        for law in LAWS:
            fitting = [(p, spans) for (a, b, p), spans in support.items() if (a, b) == (order, law)]
            pair = next(([p, spans[left], spans[right]] for p, spans in fitting for left, right in combinations(spans, 2)
                         if run.disjoint(left, right)), None)
            scores[f"{order}/{law}"] = {"score": int(bool(fitting)) + int(bool(pair)), "pairs": pair}
    return outcomes, scores, witnesses


def plant_plan(plan, rng, delta):
    for _ in range(500):
        tables = [None, None]
        for side in range(2 if plan.law == "independent" else 1):
            names = [rng.sample(range(83), len(run.ALPHABET)) for _ in range(plan.p)]
            tables[side] = [dict(zip(run.ALPHABET, row)) for row in names]
        if tables[1] is None:
            tables[1] = tables[0]
        glyphs = tuple([(tables[side][p][c] + (delta if side else 0)) % 83 for p, c in keys]
                       for side, keys in enumerate(plan.keys))
        if all(all(a != b for a, b in zip(tape, tape[1:])) for tape in glyphs):
            return tables, glyphs
    raise ValueError("Failed to draw a legal no-double phase plant in 500 draws")


def controls(grids, windows, lengths):
    rng = random.Random(39920261210)
    for order, plans in grids.items():
        index = [window for key, window in windows.items() if key[2] == order]
        pairs = {left: [right for right in index if run.disjoint(left.spans, right.spans)] for left in index}
        for law in LAWS:
            eligible = []
            for plan in plans:
                if plan.law != law or plan.p < 2:
                    continue
                left, right = (set(keys[:18]) for keys in plan.keys)
                both_own = all(sum(key in taught for key in keys[18:]) >= 5
                               for keys, taught in zip(plan.keys, (left, right)))
                if law != "shift" or left & right or both_own:
                    eligible.append(plan)
            for ordinal in range(12):
                plan = eligible[ordinal % len(eligible)]
                first = rng.choice([left for left, others in pairs.items() if left.key[1] == ordinal % 2 and others])
                second = rng.choice(pairs[first])
                bodies = {panel: [None] * width for panel, width in lengths.items()}
                examples = []
                for window in (first, second):
                    delta = rng.randrange(1, 83) if law == "shift" else 0
                    tables, glyphs = plant_plan(plan, rng, delta)
                    stage, witness = grade(plan, glyphs)
                    if stage != "hit":
                        raise ValueError(f"Phase plant could not be forecast: {window.key}, {stage}")
                    for (panel, start, stop), tape in zip(window.spans, glyphs):
                        bodies[panel][start:stop] = tape
                    examples.append({"site": window.key, "tables": tables, "delta": delta,
                                     "prediction_counts": list(map(len, witness["predictions"]))})
                homophones.fill_unplanted(bodies, rng)
                _, outcome, _ = census(grids, windows, bodies)
                if outcome[f"{order}/{law}"]["score"] != 2:
                    raise ValueError("Phase plant did not give two disjoint placements")
                yield {"order": order, "law": law, "p": plan.p, "q": plan.q, "bodies": bodies,
                       "examples": examples, "score": outcome}


def main():
    at_start = perf_counter()
    quotes, atlas, bodies = run.read_quotes(), run.read_atlas(), run.read_csv()
    lengths = {panel: len(tape) for panel, tape in bodies.items()}
    windows = {window.key: window for window in homophones.geometry(atlas, lengths)}
    plans, exposures = build_plans(quotes)
    examples_path = run.GENERATED / "phase_controls.json"
    examples = list(controls(plans, windows, lengths))
    run.write_json(examples_path, examples)
    eye_stages, scores, witnesses = census(plans, windows, bodies)
    nulls = []
    rng = random.Random(399225309)
    ranks = sorted(RANKS - {66})
    for _ in range(399):
        transform = dict(zip(ranks, rng.sample(ranks, len(ranks))))
        transform[66] = 66
        changed = {panel: [transform[rank] for rank in tape] for panel, tape in bodies.items()}
        stages, outcome, _ = census(plans, windows, changed)
        nulls.append({"maximum": run.menu_score(outcome), "stages": stages})
    match = max(scores[f"matched/{law}"]["score"] for law in LAWS)
    result = {"logical_phase_settings": {order: sum(row[-1] for row in data) for order, data in exposures.items()},
              "source_phase_exposures": exposures, "opportunity_eligible": {order: [[h.p, h.q, h.law, *h.opportunities]
                                       for h in plan] for order, plan in plans.items()},
              "eye_stages": eye_stages, "scores": scores, "witnesses": witnesses, "nulls": nulls,
              "matched_inclusive_tail_numerator": 1 + sum(menu["maximum"] >= match for menu in nulls),
              "matched_inclusive_tail_denominator": 400, "control_packets": len(examples),
              "controls_checksum": run.digest(examples_path), "runtime_seconds": perf_counter() - at_start}
    run.write_json(run.OUT / "PHASES.json", result)
    print(json.dumps({key: value for key, value in result.items() if key not in ("source_phase_exposures", "nulls")}))


if __name__ == "__main__":
    main()
