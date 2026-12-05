"""W399 phase-specific inverse charts, constant shifts and source-only bounds."""

from __future__ import annotations

import json
import random
from collections import Counter, defaultdict
from itertools import combinations
from time import perf_counter

from scripts.work.W399 import homophones, phases, screen as run


def inverse_by_phase(keys, tape):
    groups = defaultdict(dict)
    for (phase, letter), rank in zip(keys, tape):
        if groups[phase].setdefault(rank, letter) != letter:
            return None
    return groups


def shift_mask(left, right, allowed, modulus=83):
    forbidden = set()
    for phase in left.keys() & right.keys():
        for a, first in left[phase].items():
            forbidden.update((b - a) % modulus for b, second in right[phase].items() if first != second)
    return allowed - forbidden


def own_source_opportunities(plan):
    return tuple(sum(key in set(keys[:18]) for key in keys[18:]) for keys in plan.keys)


def source_sift(plans):
    return {order: [plan for plan in settings if plan.law != "shift" or plan.p < 5
                    or min(own_source_opportunities(plan)) >= 5] for order, settings in plans.items()}


def forced_letter(own, other, glyph, shifts, sign, modulus=83):
    if glyph in own:
        return own[glyph]
    if shifts is None or len(shifts) > len(other):
        return None
    values = {other.get((glyph + sign * shift) % modulus) for shift in shifts}
    return next(iter(values)) if len(values) == 1 else None


def transfer(plan, teacher, glyphs, shifts):
    estimates = []
    for side, (keys, tape) in enumerate(zip(plan.keys, glyphs)):
        own, other = teacher[side], teacher[1 - side]
        inferred = {}
        for i, ((phase, _), glyph) in enumerate(zip(keys[18:], tape[18:]), 18):
            sign = 1 if side == 0 else -1
            known = forced_letter(own.get(phase, {}), other.get(phase, {}), glyph, shifts, sign)
            if known is not None:
                inferred[i] = known
        estimates.append(inferred)
    return estimates


def grades(plan, glyphs):
    teacher = [inverse_by_phase(keys[:18], tape[:18]) for keys, tape in zip(plan.keys, glyphs)]
    if None in teacher:
        return "teacher", None
    shifts = None if plan.law == "independent" else shift_mask(*teacher, {0} if plan.law == "common" else phases.RANKS)
    if shifts == set():
        return "teacher_shift", None
    estimates = transfer(plan, teacher, glyphs, shifts)
    if min(map(len, estimates)) < 5:
        return "too_few_forecasts", None
    if any(plan.keys[side][i][1] != letter for side, leg in enumerate(estimates) for i, letter in leg.items()):
        return "forecast_conflict", None
    full = [inverse_by_phase(keys, tape) for keys, tape in zip(plan.keys, glyphs)]
    if None in full:
        return "continuation", None
    if shifts is not None:
        shifts = shift_mask(*full, shifts)
        if not shifts:
            return "continuation_shift", None
    return "hit", {"letters": estimates, "shifts": None if shifts is None else sorted(shifts)}


def null_potential(plan, glyphs):
    full = [inverse_by_phase(keys, tape) for keys, tape in zip(plan.keys, glyphs)]
    if None in full:
        return False
    for side, (keys, tape) in enumerate(zip(plan.keys, glyphs)):
        own_teacher = {(phase, rank) for (phase, _), rank in zip(keys[:18], tape[:18])}
        other_teacher = set(plan.keys[1 - side][:18])
        possible = sum((phase, rank) in own_teacher or (plan.p < 5 and (phase, letter) in other_teacher)
                       for (phase, letter), rank in zip(keys[18:], tape[18:]))
        if possible < 5:
            return False
    return True


def score(witnesses, windows):
    groups = defaultdict(list)
    for key, plan in witnesses:
        if key not in groups[(key[2], plan.law, plan.p)]:
            groups[(key[2], plan.law, plan.p)].append(key)
    scores = {}
    for order in run.ORDERS:
        for law in phases.LAWS:
            periods = [(p, keys) for (a, b, p), keys in groups.items() if (a, b) == (order, law)]
            pair = next(([p, a, b] for p, keys in periods for a, b in combinations(keys, 2)
                         if run.disjoint(windows[a].spans, windows[b].spans)), None)
            scores[f"{order}/{law}"] = {"score": int(bool(periods)) + int(bool(pair)), "pairs": pair}
    return scores


def eye_census(plans, windows, carrier):
    states = defaultdict(Counter)
    hits = []
    shifted_null_work = []
    full_local = Counter()
    for key, window in windows.items():
        glyphs = homophones.tapes(window, carrier)
        for plan in plans[key[2]]:
            state, witness = grades(plan, glyphs)
            states[f"{key[2]}/{plan.law}"][state] += 1
            if state == "hit":
                hits.append((key, plan))
            if all(inverse_by_phase(keys, tape) is not None for keys, tape in zip(plan.keys, glyphs)):
                full_local[f"{key[2]}/{plan.law}"] += 1
            if plan.law == "shift" and null_potential(plan, glyphs):
                shifted_null_work.append((key, plan, glyphs))
    return states, hits, full_local, shifted_null_work


def generate(plan, delta, rng, shared_cross):
    for _ in range(600):
        phase_tables = []
        for _ in range(2 if plan.law == "independent" else 1):
            phases_for_side = []
            for _ in range(plan.p):
                labels = rng.sample(range(83), 2 * len(run.ALPHABET))
                phases_for_side.append({letter: tuple(labels[2 * i:2 * i + 2]) for i, letter in enumerate(run.ALPHABET)})
            phase_tables.append(phases_for_side)
        if len(phase_tables) == 1:
            phase_tables *= 2
        raw = [[], []]
        taught = [defaultdict(set), defaultdict(set)]
        for lo, hi in ((0, 18), (18, 39)):
            for side, keys in enumerate(plan.keys):
                for i in range(lo, hi):
                    phase, letter = keys[i]
                    key = phase, letter
                    available = [name for name in phase_tables[side][phase][letter] if not raw[side] or raw[side][-1] != name]
                    if lo == 0:
                        name = available[-1] if rng.randrange(8) == 0 else available[0]
                        taught[side][key].add(name)
                    else:
                        known = set(taught[side][key])
                        if plan.law == "common":
                            known.update(taught[1 - side][key])
                        found = [name for name in available if name in known]
                        name = found[0] if found else available[0]
                    raw[side].append(name)
        actively_homophonic = any(len({rank for phase_key, rank in zip(keys, tape) if phase_key == key}) > 1
                                 for keys, tape in zip(plan.keys, raw) for key in set(keys))
        if not actively_homophonic:
            continue
        tapes = (raw[0], [(rank + delta) % 83 for rank in raw[1]])
        status, witness = grades(plan, tapes)
        if status != "hit":
            continue
        if shared_cross:
            origins = [(phase, rank) for (phase, _), rank in zip(plan.keys[0][:18], tapes[0][:18])], [
                (phase, rank) for (phase, _), rank in zip(plan.keys[1][:18], tapes[1][:18])]
            if not any((plan.keys[side][i][0], tapes[side][i]) not in origins[side]
                       for side, estimates in enumerate(witness["letters"]) for i in estimates):
                continue
        return phase_tables, tapes, witness
    raise ValueError(f"Homophone phase control not drawn at period {plan.p}, offset {plan.q}, law {plan.law}")


def mutation(plan, glyphs, witness):
    for side, (keys, tape, learned) in enumerate(zip(plan.keys, glyphs, witness["letters"])):
        for index, forecast in learned.items():
            predicted_phase = keys[index][0]
            banned = {tape[index], tape[index - 1]}
            if index < 38:
                banned.add(tape[index + 1])
            for j, (phase, letter) in enumerate(keys[:18]):
                if phase == predicted_phase and letter != forecast and tape[j] not in banned:
                    damaged = [leg.copy() for leg in glyphs]
                    damaged[side][index] = tape[j]
                    state, _ = grades(plan, damaged)
                    if state != "forecast_conflict":
                        raise ValueError("An altered phase-homophone forecast was not rejected")
                    return [side, index, tape[j]]
    return None


def controls(plans, windows, lengths):
    rng = random.Random(39920261211)
    for order, settings in plans.items():
        locations = [window for key, window in windows.items() if key[2] == order]
        disjoint = {a: [b for b in locations if run.disjoint(a.spans, b.spans)] for a in locations}
        for law in phases.LAWS:
            own = [plan for plan in settings if plan.law == law and min(own_source_opportunities(plan)) >= 5]
            cross = [plan for plan in settings if plan.law == law and 2 <= plan.p <= 8
                     and min(own_source_opportunities(plan)) < 5 and min(plan.opportunities) >= 6]
            for ordinal in range(8):
                shared_cross = law == "common" and ordinal % 2 == 1
                bank = cross if shared_cross else own
                plan = bank[ordinal % len(bank)]
                first = rng.choice([a for a in locations if a.key[1] == ordinal % 2 and disjoint[a]])
                second = rng.choice(disjoint[first])
                body = {name: [None] * width for name, width in lengths.items()}
                true = []
                for window in (first, second):
                    d = rng.randrange(1, 83) if law == "shift" else 0
                    chart, glyphs, witness = generate(plan, d, rng, shared_cross)
                    for (panel, start, stop), tape in zip(window.spans, glyphs):
                        body[panel][start:stop] = tape
                    damaged = mutation(plan, glyphs, witness) if ordinal < 2 else None
                    true.append({"key": window.key, "chart": chart, "shift": d, "forecast": witness,
                                 "mutation": damaged})
                homophones.fill_unplanted(body, rng)
                yield {"order": order, "law": law, "p": plan.p, "q": plan.q,
                       "cross_only_required": shared_cross, "truth": true, "bodies": body}


def main():
    start = perf_counter()
    quotes, atlas, bodies = run.read_quotes(), run.read_atlas(), run.read_csv()
    lengths = {panel: len(body) for panel, body in bodies.items()}
    windows = {window.key: window for window in homophones.geometry(atlas, lengths)}
    prior, _ = phases.build_plans(quotes)
    plans = source_sift(prior)
    examples_path = run.GENERATED / "phase_homophone_controls.json"
    calibration = list(controls(plans, windows, lengths))
    run.write_json(examples_path, calibration)
    stages, hits, local, null_work = eye_census(plans, windows, bodies)
    report = score(hits, windows)
    rng = random.Random(399225310)
    glyphs = sorted(phases.RANKS - {66})
    invariant = [(key, plan) for key, plan in hits if plan.law != "shift"]
    maxima = []
    for _ in range(399):
        renaming = dict(zip(glyphs, rng.sample(glyphs, len(glyphs))))
        renaming[66] = 66
        null_hits = invariant.copy()
        for key, plan, carrier in null_work:
            shifted = [[renaming[value] for value in tape] for tape in carrier]
            stage, _ = grades(plan, shifted)
            if stage == "hit":
                null_hits.append((key, plan))
        maxima.append(run.menu_score(score(null_hits, windows)))
    matched = max(report[f"matched/{law}"]["score"] for law in phases.LAWS)
    result = {"eye_stages": stages, "scores": report, "full_local": local, "null_shift_cells_per_menu": len(null_work),
              "matched_tail_numerator": 1 + sum(value >= matched for value in maxima), "null_scores": maxima,
              "control_packets": len(calibration), "controls_checksum": run.digest(examples_path),
              "eligible_source_settings": {order: [[h.p, h.q, h.law] for h in choices] for order, choices in plans.items()},
              "runtime_seconds": perf_counter() - start}
    run.write_json(run.OUT / "PHASE_HOMOPHONES.json", result)
    print(json.dumps({key: value for key, value in result.items() if key not in ("null_scores", "eligible_source_settings")}))


if __name__ == "__main__":
    main()
