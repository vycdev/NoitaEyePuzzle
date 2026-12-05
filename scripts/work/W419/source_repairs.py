"""Measure and certify the no-double cost of fixed affine wheel source packets."""

import random
from collections import Counter
from time import perf_counter

import numpy as np

from trial import pairwise
from wheel import (
    HERE, INDEX, MENU, NOTE, RESULTS, SIZES, Wheel, cursor_schedule, eye_data,
    reference_schedule, sha, source_data, triangles, utc, write_json,
)
from scripts.work.W306.sampling import euler_reorder

SEED = 2026120541904
TILE_START = 16
WIDTH = sum(SIZES)
SPACE = INDEX[" "]
VOWELS = tuple(INDEX[c] for c in "AEIOUYÅÄÖ")
CONSONANTS = tuple(p for p in range(30) if p not in VOWELS and p != SPACE)
ALL = tuple(range(30))
PANELS_START = tuple(sum(SIZES[:i]) for i in range(len(SIZES)))
INF = 20000


def class_shuffle(body, rng):
    altered = list(body)
    for group in (VOWELS, CONSONANTS):
        positions = [i for i, rank in enumerate(body) if rank in group]
        letters = [body[i] for i in positions]
        rng.shuffle(letters)
        for i, letter in zip(positions, letters):
            altered[i] = letter
    assert Counter(body) == Counter(altered)
    return tuple(altered)


def source_packets(text, rng):
    data = {"ordered": [], "class-shuffle": [], "source-euler": []}
    for start in range(TILE_START * WIDTH, len(text) - WIDTH + 1, WIDTH):
        clear = text[start:start + WIDTH]
        control_a, control_b = [], []
        for offset, size in zip(PANELS_START, SIZES):
            body = clear[offset:offset + size]
            a = class_shuffle(body, rng)
            b = euler_reorder(body, rng, protected=0, require_no_doubles=False)
            assert Counter(pairwise(b)) == Counter(pairwise(body))
            assert (b[0], b[-1]) == (body[0], body[-1])
            control_a.extend(a)
            control_b.extend(b)
        for name, trial in zip(data, (clear, control_a, control_b)):
            data[name].append(trial)
    return {name: np.array(rows, dtype=np.int16) for name, rows in data.items()}


def collision_counts(cipher):
    fields = np.empty(cipher.shape, dtype=bool)
    fields[:, 0] = False
    fields[:, 1:] = cipher[:, 1:] == cipher[:, :-1]
    fields[:, PANELS_START] = cipher[:, PANELS_START] == 66
    return fields


def cover_minima(plain, collisions, mode):
    packets = len(plain)
    total = np.zeros(packets, dtype=np.int32)
    infeasible = np.zeros(packets, dtype=bool)
    for start, n in zip(PANELS_START, SIZES):
        keep = np.zeros(packets, dtype=np.int32)
        edit = np.full(packets, INF, dtype=np.int32)
        for i in range(start, start + n):
            can_edit = ((mode == "free") | (plain[:, i] != SPACE)) & (
                (mode != "spaces-openings") | (i - start >= 23)
            )
            previous_best = np.minimum(keep, edit)
            without = np.minimum(edit, np.where(collisions[:, i], INF, keep))
            with_edit = np.where(can_edit, previous_best + 1, INF)
            keep, edit = without, with_edit
        cost = np.minimum(keep, edit)
        infeasible |= cost >= INF
        total += cost
    return np.where(infeasible, -1, total)


def legal_ranks(original, position, mode):
    if mode == "free":
        return ALL
    if original == SPACE or (mode == "spaces-openings" and position < 23):
        return (original,)
    return VOWELS if original in VOWELS else CONSONANTS


def rank_dp(plain, maps, mode):
    """Literal DP, retaining the best prefix for each reachable ciphertext rank."""
    costs = {66: 0}
    history = []
    for i, (reference, table) in enumerate(zip(plain, maps)):
        previous = sorted((cost, rank) for rank, cost in costs.items())[:2]
        new_costs, predecessors = {}, {}
        for p in legal_ranks(reference, i, mode):
            c = table[p]
            feasible = next(((cost, before) for cost, before in previous if before != c), None)
            if feasible is not None:
                cost, before = feasible
                new_costs[c] = cost + (p != reference)
                predecessors[c] = (before, p)
        if not new_costs:
            return -1, (), ()
        history.append(predecessors)
        costs = new_costs
    cost, rank = min((value, key) for key, value in costs.items())
    decoded, cipher = [], []
    for row in reversed(history):
        cipher.append(rank)
        rank, p = row[rank]
        decoded.append(p)
    assert rank == 66
    return cost, tuple(reversed(decoded)), tuple(reversed(cipher))


def independent_check(plain, collision_row, cases, reference_layout, setting, native, expected):
    wheel = Wheel(setting)
    modes = expected.keys()
    total_by = {mode: 0 for mode in modes}
    supports = {mode: set() for mode in modes}
    for (panel, layout), start, n in zip(reference_layout.items(), PANELS_START, SIZES):
        text = tuple(int(p) for p in plain[start:start + n])
        schedule = tuple(reference_schedule(layout, setting))
        transformed = wheel.reference_encode(text, schedule)
        assert tuple(collision_row[start:start + n]) == tuple(a == b for a, b in pairwise((66, *transformed)))
        maps = [wheel.reference[v.coefficients] for v in schedule]
        for mode in modes:
            cost, altered, encrypted = rank_dp(text, maps, mode)
            if cost < 0:
                total_by[mode] = -1
                continue
            if total_by[mode] != -1:
                total_by[mode] += cost
            assert sum(p != q for p, q in zip(text, altered)) == cost
            assert all(p in legal_ranks(old, i, mode) for i, (old, p) in enumerate(zip(text, altered)))
            assert all(a != b for a, b in pairwise((66, *encrypted)))
            assert wheel.reference_encode(altered, schedule) == encrypted
            assert wheel.reference_decode(encrypted, schedule) == altered
            raw = (int(native[panel].digits[0], 5), 66, *encrypted)
            assert tuple(t["value"] for t in triangles(native[panel].paint(raw))) == raw
            supports[mode].update(encrypted)
            cases[mode + "-witness-panels"] += 1
    assert total_by == expected
    for mode in modes:
        cases[mode + "-packet-checks"] += 1
        cases[mode + "-checked-infeasible"] += total_by[mode] < 0
        cases[mode + "-full-support-witnesses"] += total_by[mode] >= 0 and len(supports[mode]) == 83


def stats(values):
    counts = Counter(map(int, values))
    return dict(min=min(counts), median=float(np.median(values)),
                max=max(counts), histogram=dict(sorted(counts.items())))


def support_and_doubles(cipher, collisions):
    payload = collisions.copy()
    payload[:, PANELS_START] = False
    payload_n = payload.sum(axis=1)
    joined_n = collisions.sum(axis=1)
    payload_support = np.array([len(set(map(int, row))) for row in cipher])
    joined_support = np.array([len(set(map(int, row)) | {66}) for row in cipher])
    return dict(
        payload_doubles=stats(payload_n), including_indicator=stats(joined_n),
        payload_support=stats(payload_support), including_indicator_support=stats(joined_support),
        payload_no_doubles=int(np.count_nonzero(payload_n == 0)),
        joined_no_doubles=int(np.count_nonzero(joined_n == 0)),
        payload_full_support=int(np.count_nonzero(payload_support == 83)),
        joined_full_support=int(np.count_nonzero(joined_support == 83)),
        payload_joint_success=int(np.count_nonzero((payload_support == 83) & (payload_n == 0))),
        joined_joint_success=int(np.count_nonzero((joined_support == 83) & (joined_n == 0))),
    )


def transition_masks(schedule, layout):
    masks = {f"{physical}-{table}": np.zeros(WIDTH, dtype=bool)
             for physical in ("within", "join") for table in ("same", "changed")}
    tables = Counter()
    for (panel, row), start in zip(schedule.items(), PANELS_START):
        for i in range(1, len(row)):
            a, b = row[i - 1].coefficients, row[i].coefficients
            category = "within" if layout[panel][i - 1][0] == layout[panel][i][0] else "join"
            masks[category + ("-same" if a == b else "-changed")][start + i] = True
            tables[a, b] += 1
    patterns = {}
    for ((a, b), (c, d)), occurrences in tables.items():
        literal = sum((a * x + b) % 83 == (c * y + d) % 83 for x in ALL for y in ALL)
        intersection = ({(a * x + b) % 83 for x in ALL} & {(c * y + d) % 83 for y in ALL})
        assert literal == len(intersection)
        patterns[f"{a},{b}:{c},{d}"] = dict(occurrences=occurrences, collision_pairs=literal)
    return masks, patterns


def run_setting(sources, nuc, settings, physical, reference):
    output, audit = {}, Counter()
    for setting in MENU:
        name, schedule = setting.name, settings[setting.name]
        visits = [v for panel in schedule.values() for v in panel]
        a, b = (np.array(vector, dtype=np.int16) for vector in zip(*(v.coefficients for v in visits)))
        masks, patterns = transition_masks(schedule, reference)
        output[name] = dict(patterns=patterns, languages={})
        for language, collections in sources.items():
            output[name]["languages"][language] = {}
            for arm, plain in collections.items():
                cipher = (plain * a + b) % 83
                collisions = collision_counts(cipher)
                categories = {key: dict(edges_per_packet=int(mask.sum()),
                                        doubles_total=int(collisions[:, mask].sum()))
                              for key, mask in masks.items()}
                modes = {}
                for mode in ("free", "spaces", "spaces-openings"):
                    cost = cover_minima(plain, collisions, mode)
                    modes[mode] = cost
                for index in range(nuc):
                    independent_check(
                        plain[index], collisions[index], audit, reference, setting, physical,
                        {key: int(row[index]) for key, row in modes.items()},
                    )
                repairs = {mode: dict(
                    feasible=int(np.count_nonzero(cost >= 0)),
                    infeasible=int(np.count_nonzero(cost < 0)),
                    cost=stats(cost[cost >= 0]) if np.any(cost >= 0) else None,
                ) for mode, cost in modes.items()}
                output[name]["languages"][language][arm] = dict(
                    packets=len(plain), measures=support_and_doubles(cipher, collisions),
                    collisions_by_edge=categories, repairs=repairs,
                )
    return output, dict(audit)


def main():
    before, clock = utc(), perf_counter()
    note = NOTE.read_text().split("### Follow-up 4", 1)[1].split("## What was run", 1)[0].strip()
    freeze = dict(utc=before, protocol_sha256=sha(note.encode()), seed=SEED, first_tile=TILE_START,
                  scripts={s.name: sha(s.read_bytes()) for s in (
                      HERE / "wheel.py", HERE / "trial.py", HERE / "source_repairs.py"
                  )})
    sources, hashes = source_data()
    cvs, physical, reference, _, chart, _, carrier_hash = eye_data()
    assert chart == tuple(range(83))
    hashes.update(carrier_hash)
    settings = {s.name: {p: tuple(cursor_schedule(panel[2:], s)) for p, panel in cvs.items()}
                for s in MENU}
    rng = random.Random(SEED)
    prepared = {language: source_packets(data, rng) for language, data in sources.items()}
    results, independent = run_setting(prepared, 2, settings, physical, reference)
    receipt = dict(
        freeze=freeze, seconds=perf_counter() - clock, end_utc=utc(), hashes=hashes,
        independent=independent, settings=results,
    )
    print(write_json(RESULTS / "source_repairs.json", receipt))
    print(independent)
    for setting, data in results.items():
        for language, bank in data["languages"].items():
            print(setting, language, {
                arm: (trial["packets"], trial["measures"]["payload_no_doubles"],
                      trial["measures"]["joined_no_doubles"], trial["measures"]["joined_full_support"],
                      trial["measures"]["joined_joint_success"],
                      {k: (v["infeasible"], v["cost"] and v["cost"]["median"])
                       for k, v in trial["repairs"].items()})
                for arm, trial in bank.items()
            })


if __name__ == "__main__":
    main()
