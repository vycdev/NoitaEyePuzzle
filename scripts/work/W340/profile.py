"""Bound ordinary-character violations without fitting any inverse chart."""

import itertools
import json
import random
import subprocess
import time
from collections import Counter, defaultdict

import copies
import replay
import trial

FIELD = 83
WALL_CAP = 900
PUNCT = "\"'(),-.:;!?/"
DIGITS = "0123456789"
PROFILES = {
    "letters_space_30": trial.HEAD,
    "punctuation_42": trial.HEAD + PUNCT,
    "digits_52": trial.HEAD + PUNCT + DIGITS,
}
PROFILE_RANKS = {name: {trial.ALPHABET.index(c) for c in chars} for name, chars in PROFILES.items()}


def forward_events(raw, config):
    bits = config.bits()
    result = {}
    for name, row in raw.items():
        last, tick = [None, None], [0, 0]
        events = []
        for t, glyph in enumerate(row[config.start:]):
            j = int(bits[(t + config.phase) % len(bits)])
            history = 0 if config.shared else j
            if last[history] is not None:
                events.append((last[history], glyph, (1 + 2 * j) * tick[j]))
            last[history] = glyph
            tick[j] += 1
        result[name] = events
    return result


def physical_events(layout, config):
    result = {}
    for name, row in layout.items():
        events = []
        for i in range(config.start, len(row)):
            _, previous, rail, k = copies.reverse_endpoint((name, i - 1), config)
            if previous is not None:
                a = replay.base5(row[previous][3])
                b = replay.base5(row[i][3])
                drift = k if rail == 0 else 3 * k
                events.append((a, b, drift))
        result[name] = events
    return result


def cost_lookup(profile, field):
    return {
        (sign, offset): tuple(int((sign * d - offset) % field not in profile) for d in range(field))
        for sign in (-1, 1) for offset in range(field)
    }


def pair_costs(events, profile, table, field):
    tails = defaultdict(list)
    self_bad = 0
    for previous, current, drift in events:
        if previous == current:
            self_bad += (-drift) % field not in profile
        else:
            if previous < current:
                low, high, sign = previous, current, 1
            else:
                low, high, sign = current, previous, -1
            tails[low, high].append(table[sign, drift % field])
    costs = {
        key: vectors[0] if len(vectors) == 1 else tuple(map(sum, zip(*vectors)))
        for key, vectors in tails.items()
    }
    return self_bad, costs


def group_masks(values):
    masks = defaultdict(int)
    for d, cost in enumerate(values[1:], 1):
        masks[cost] |= 1 << d
    return tuple(sorted(masks.items()))


def intersects_after_add(left, right, wanted, field):
    while left:
        bit = left & -left
        d = bit.bit_length() - 1
        left ^= bit
        if ((right << d) | (right >> (field - d))) & wanted:
            return True
    return False


def triangle_gain(ab, bc, ac, field):
    baseline = ab[0][0] + bc[0][0] + ac[0][0]
    best = ab[-1][0] + bc[-1][0] + ac[-1][0]
    if best == baseline:
        return 0
    for (a, left), (b, right), (c, allowed) in itertools.product(ab, bc, ac):
        total = a + b + c
        if total < best and intersects_after_add(left, right, allowed, field):
            best = total
            if best == baseline:
                return 0
    return best - baseline


def bounds(events, profile, table, field):
    self_bad, costs = pair_costs(events, profile, table, field)
    masks = {key: group_masks(values) for key, values in costs.items()}
    outgoing = defaultdict(set)
    for a, b in costs:
        outgoing[a].add(b)
    raw_bound = self_bad + sum(values[0][0] for values in masks.values())
    gainers = []
    for a, neighbors in outgoing.items():
        for b in neighbors:
            for c in neighbors.intersection(outgoing.get(b, ())):
                gain = triangle_gain(masks[a, b], masks[b, c], masks[a, c], field)
                if gain:
                    gainers.append((-gain, a, b, c))
    chosen = []
    used = set()
    for minus, a, b, c in sorted(gainers):
        edges = ((a, b), (b, c), (a, c))
        if all(edge not in used for edge in edges):
            used.update(edges)
            chosen.append((a, b, c, -minus))
    extra = sum(t[3] for t in chosen)
    return {
        "scored_cells": len(events), "equal_glyph_charges": self_bad, "pair_bound": raw_bound,
        "triangle_gain": extra, "total_bound": raw_bound + extra, "different_pairs": len(costs),
        "triangles": chosen,
    }


def write_reference(out, expected, events, profile, field, result):
    triangles = result["triangles"]
    print(field, len(events), len(profile), len(triangles), file=out)
    print(*sorted(profile), file=out)
    for a, b, k in events:
        print(a, b, k, file=out)
    for a, b, c, _ in triangles:
        print(a, b, c, file=out)
    expected.append(tuple(result[key] for key in ("equal_glyph_charges", "pair_bound",
                    "triangle_gain", "different_pairs")))


def finite_controls(out, expected):
    stats = Counter()
    for field in (5, 7):
        permutations = list(itertools.permutations(range(field)))
        for case in range(120):
            rng = random.Random(f"W340/profile/tiny/{field}/{case}")
            allowed = rng.sample(list(range(field)), rng.randrange(2, field))
            profile = set(allowed)
            inverse = rng.sample(list(range(field)), field)
            chart = {v: label for label, v in enumerate(inverse)}
            events = []
            lawful = case % 2 == 0
            for _ in range(rng.randrange(12, 24)):
                a, drift = rng.randrange(field), rng.randrange(field)
                p = rng.choice(allowed) if lawful else rng.randrange(field)
                b = chart[(p + inverse[a] + drift) % field]
                events.append((a, b, drift))
            candidates = (
                sum((inv[b] - inv[a] - k) % field not in profile for a, b, k in events)
                for inv in permutations
            )
            exact = min(candidates)
            result = bounds(events, profile, cost_lookup(profile, field), field)
            assert result["total_bound"] <= exact and (not lawful or exact == 0)
            stats["cases"] += 1
            stats["gains"] += result["triangle_gain"] > 0
            stats["exact"] += result["total_bound"] == exact
            stats["lawful_zero"] += lawful
            write_reference(out, expected, events, profile, field, result)
    return dict(stats)


def packet_controls(out, expected, lengths, rank_tables):
    passed = []
    for case in range(24):
        rng = random.Random(f"W340/profile/positive/{case}")
        route = ("printed", "reversed", "alternating")[case % 3]
        cfg = copies.Routing(route, rng.randrange(2 if route == "alternating" else 30),
                             1 + (case // 3) % 2, route != "alternating" and bool((case // 6) % 2))
        name = tuple(PROFILES)[case // 8]
        profile = PROFILE_RANKS[name]
        inverse = rng.sample(list(range(FIELD)), FIELD)
        i_space = inverse.index(29)
        inverse[66], inverse[i_space] = inverse[i_space], inverse[66]
        text = {}
        headers = {}
        for i, body in enumerate(trial.NAMES):
            prose = (trial.PLANT_TEXT[i] + (" 1907." if name == "digits_52" else "") + " ")
            allowed = [trial.ALPHABET.index(c) for c in prose if c in PROFILES[name]]
            ranks = list(itertools.islice(itertools.cycle(allowed), lengths[body] - cfg.start))
            headers[body] = [i] if cfg.start == 1 else [i, 66]
            if cfg.start == 1:
                ranks[0] = 29
            assert set(ranks) <= profile
            text[body] = ranks
        raw = copies.encode_source(text, inverse, cfg, (1, 3), dict.fromkeys(trial.NAMES, (0, 0)),
                                   FIELD, headers)
        assert all(seq[1] == 66 for seq in raw.values())
        rng_bad = random.Random(f"W340/profile/negative/{case}")
        changed = {}
        for body in trial.NAMES:
            tail = raw[body][2:]
            rng_bad.shuffle(tail)
            changed[body] = raw[body][:2] + tail
            assert Counter(changed[body]) == Counter(raw[body])
        assert raw != changed
        row = {"case": case, "route": cfg, "profile": name}
        for arm, packet in (("positive", raw), ("reordered", changed)):
            layout = trial.synthetic_rows(packet)
            main_events = forward_events(packet, cfg)
            reference = physical_events(layout, cfg)
            assert main_events == reference
            flat = tuple(itertools.chain.from_iterable(main_events.values()))
            ref_flat = tuple(itertools.chain.from_iterable(reference.values()))
            result = bounds(flat, profile, rank_tables[name], FIELD)
            if arm == "positive":
                assert result["total_bound"] == 0
            write_reference(out, expected, ref_flat, profile, FIELD, result)
            row[arm] = result["total_bound"]
        passed.append(row)
    return passed


def check_reference(path, expected, remaining):
    with path.open(encoding="ascii") as file:
        output = subprocess.run([trial.BULK / "profile_ref"], stdin=file, capture_output=True,
                                text=True, timeout=max(remaining, 1), check=True).stdout.splitlines()
    received = [tuple(map(int, row.split())) for row in output]
    assert received == expected, next(((i, a, b) for i, (a, b) in enumerate(zip(received, expected)) if a != b),
                                      (len(received), len(expected)))


def run():
    began = time.perf_counter()
    started_utc = trial.utc()
    deadline = began + WALL_CAP
    assert all(len(chars) == int(name.split("_")[-1]) for name, chars in PROFILES.items())
    tables = {name: cost_lookup(profile, FIELD) for name, profile in PROFILE_RANKS.items()}
    controls_path = trial.BULK / "profile_controls_matrix.txt"
    expected = []
    lengths = json.loads((trial.RESULTS / "trial.json").read_text(encoding="utf-8"))["raw_lengths"]
    with controls_path.open("w", encoding="ascii") as out:
        tiny = finite_controls(out, expected)
        packets = packet_controls(out, expected, lengths, tables)
    check_reference(controls_path, expected, deadline - time.perf_counter())
    controls = trial.save(trial.RESULTS / "profile_controls.json",
                          {"tiny": tiny, "packets": packets, "replayed": len(expected),
                           "wall_seconds": time.perf_counter() - began})
    print(json.dumps({"controls": controls, "tiny": tiny,
                     "adverse_positive_bounds": sum(p["reordered"] > 0 for p in packets)}), flush=True)
    raw, physical, _ = trial.read_eye()
    expected = []
    target_path = trial.BULK / "profile_eye_matrix.txt"
    records = []
    with target_path.open("w", encoding="ascii") as out:
        for cfg in copies.CONFIGS:
            if time.perf_counter() > deadline - 40:
                break
            main_events = forward_events(raw, cfg)
            independent = physical_events(physical, cfg)
            assert main_events == independent
            main_events["all"] = list(itertools.chain.from_iterable(main_events.values()))
            independent["all"] = list(itertools.chain.from_iterable(independent.values()))
            report = {"config": cfg._asdict(), "profiles": {}}
            for name, profile in PROFILE_RANKS.items():
                results = {}
                for scope, events in main_events.items():
                    outcome = bounds(events, profile, tables[name], FIELD)
                    write_reference(out, expected, independent[scope], profile, FIELD, outcome)
                    results[scope] = outcome
                report["profiles"][name] = results
            records.append(report)
    try:
        check_reference(target_path, expected, deadline - time.perf_counter())
        verified = len(expected)
    except subprocess.TimeoutExpired:
        verified = 0
    groups = defaultdict(list)
    for row in records:
        cfg = row["config"]
        groups[cfg["route"], cfg["start"], cfg["shared"]].append(row["profiles"])
    recaps = []
    for (route, start, shared), group in groups.items():
        if len(group) < (2 if route == "alternating" else 30):
            continue
        for name in PROFILES:
            common = [case[name]["all"]["total_bound"] for case in group]
            body_mins = {n: min(case[name][n]["total_bound"] for case in group) for n in trial.NAMES}
            recaps.append({"route": route, "start": start, "shared": shared, "profile": name,
                           "common_range": [min(common), max(common)], "body_minima": body_mins,
                           "sum_independent_minima": sum(body_mins.values())})
    detail_path = trial.BULK / "profile_bounds.json"
    pin = trial.save(detail_path, records)
    report = {"started_utc": started_utc, "finished_utc": trial.utc(),
              "wall_seconds": time.perf_counter() - began, "controls": controls, "profiles": PROFILES,
              "declarations": len(copies.CONFIGS), "computed": len(records), "replayed": verified,
              "detailed_bounds": pin, "summary": recaps,
              "code": [trial.pin(trial.ROOT / "scripts/work/W340" / filename)
                       for filename in ("profile.py", "profile_ref.cpp", "copies.py")]}
    trial.save(trial.RESULTS / "profile.json", report)
    print(json.dumps({k: report[k] for k in ("wall_seconds", "declarations", "computed", "replayed")}))


if __name__ == "__main__":
    run()
