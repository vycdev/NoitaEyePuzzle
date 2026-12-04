"""Count periodic mask support without selecting a clock or a plaintext."""

import json
import math
import random
import time
from itertools import combinations, product
from pathlib import Path

import post_route
import replay
import screen
import shared_clock

SIGN_BITS = (0b0101, 0b1010)
POPCOUNT = [bin(mask).count("1") for mask in range(16)]
PAIRS = tuple(combinations(range(len(screen.NAMES)), 2))


def accepted_counts(masks):
    free = math.prod(POPCOUNT[mask] for mask in masks)
    fixed = sum(math.prod(POPCOUNT[mask & sign] for mask in masks) for sign in SIGN_BITS)
    return free, fixed


def intersections(support_series, period):
    residues = [15] * period
    for q, allowed in enumerate(support_series):
        residues[q % period] &= allowed
    return residues


def forbidden_clocks(support_series):
    return [[q for q, allowed in enumerate(support_series) if not allowed & (1 << mask)]
            for mask in range(4)]


def forbidden_residues(blocked_clocks, period):
    blocked = []
    for indices in blocked_clocks:
        bits = 0
        for q in indices:
            bits |= 1 << (q % period)
        blocked.append(bits)
    return blocked


def recovered_masks(blocked, period):
    return [sum(1 << option for option, residues in enumerate(blocked)
                if not residues & (1 << r)) for r in range(period)]


def validate_small():
    rng = random.Random((screen.SEED << 16) + 4)
    tested = 0
    for i in range(64):
        length = 1 + i % 8
        series = [rng.randrange(16) for _ in range(length)]
        for period in range(1, min(length, 4) + 1):
            masks = intersections(series, period)
            assert masks == recovered_masks(forbidden_residues(forbidden_clocks(series), period), period)
            free, fixed = 0, 0
            for choice in product(range(4), repeat=period):
                if all(mask & (1 << choice[q % period]) for q, mask in enumerate(series)):
                    free += 1
                    fixed += len({option % 2 for option in choice}) == 1
            assert accepted_counts(masks) == (free, fixed)
            tested += 1
    return tested


def panel_series(domains, opposed):
    return [[sum(1 << mask for mask in range(4)
                 if entries[mask ^ (2 if opposed and i % 2 else 0)] == 0) for entries in blocks]
            for i, blocks in enumerate(domains)]


def series_by_scope(raw, chart):
    for indicator in (False, True):
        domains = shared_clock.block_domains(raw, chart, indicator)
        for opposed in (False, True):
            label = f"{'opposed' if opposed else 'common'}/{'indicator' if indicator else 'cell0'}"
            yield label, panel_series(domains, opposed)


def scan(series):
    clocks = max(map(len, series))
    forbidden = [forbidden_clocks(row) for row in series]
    periodic = []
    for period in range(1, clocks + 1):
        allowed = [intersections(row, period) for row in series]
        blocked = [forbidden_residues(row, period) for row in forbidden]
        all_masks = [15] * period
        all_bans = [0] * 4
        for panel_masks, bans in zip(allowed, blocked):
            all_masks = [left & right for left, right in zip(all_masks, panel_masks)]
            all_bans = [left | right for left, right in zip(all_bans, bans)]
        assert all_masks == recovered_masks(all_bans, period)
        free, fixed = accepted_counts(all_masks)
        pairs = [0, 0]
        for i, j in PAIRS:
            a, b, c, d = (left | right for left, right in zip(blocked[i], blocked[j]))
            dual_free = (a & b & c & d) == 0
            dual_fixed = (a & c) == 0 or (b & d) == 0
            both = [left & right for left, right in zip(allowed[i], allowed[j])]
            primal_free = all(both)
            primal_fixed = any(all(mask & sign for mask in both) for sign in SIGN_BITS)
            assert (primal_free, primal_fixed) == (dual_free, dual_fixed)
            pairs[0] += primal_free
            pairs[1] += primal_fixed
        periodic.append({"period": period, "all_schedules": [free, fixed], "compatible_pairs": pairs})
    return periodic


def qualify_plants():
    plants = []
    chart = list(range(83))
    for j, setting in enumerate(screen.PRIMARY):
        raw = {}
        for i, name in enumerate(screen.NAMES):
            length = 100 + 10 * (i % 5) + (3 * i + j) % 10
            language = (i + j // 2) % 2
            text = (screen.EN, screen.FI)[language][j % 6][:length]
            raw[name] = replay.encode(text, [117, screen.INDICATOR], name, setting,
                                      chart, screen.ALPHABET, screen.MELODIES)
        label = f"{'opposed' if setting.west_b else 'common'}/{'indicator' if setting.indicator else 'cell0'}"
        counts = scan(dict(series_by_scope(raw, chart))[label])[1]
        assert counts["period"] == 2 and counts["all_schedules"][1] >= 1
        assert counts["compatible_pairs"] == [36, 36]
        plants.append({"cell": setting.label, "period_two": counts})
    return plants


def first(rows, field, arm):
    return next((row["period"] for row in rows if row[field][arm] > 0), None)


def summary(rows):
    return {
        "first_all": [first(rows, "all_schedules", arm) for arm in (0, 1)],
        "first_pair": [first(rows, "compatible_pairs", arm) for arm in (0, 1)],
        "pair_counts_at_two": rows[1]["compatible_pairs"],
    }


def main():
    start = time.perf_counter()
    protocol = post_route.protocol_hash("### Follow-up 4 — Require a repeating shared mask clock",
                                        "### Results of the repeating clock screen")
    toy_checks = validate_small()
    plants = qualify_plants()
    eyes, physical, chart = screen.load_eyes()
    prior = json.loads((screen.RESULTS / "literal.json").read_text(encoding="utf-8"))
    assert dict(series_by_scope(eyes, chart)) == dict(series_by_scope(physical, chart))
    result = {label: scan(series) for label, series in series_by_scope(eyes, chart)}
    null = {}
    for arm, packets in post_route.cohorts(eyes, prior):
        null[arm] = [{label: summary(scan(series)) for label, series in series_by_scope(packet, chart)}
                     for packet in packets]
    receipt = {
        "command": "python3 -B scripts/work/W255/repeating_clock.py",
        "protocol_sha256": protocol, "script": screen.digest(Path(__file__).resolve()),
        "polarity_arms": ["varying", "common"], "toy_arrays": 64, "toy_exhaustive_checks": toy_checks,
        "plants": plants, "eye": result, "null_summaries": null, "seconds": time.perf_counter() - start,
    }
    screen.write_json(screen.RESULTS / "repeating_clock.json", receipt)
    for label, rows in result.items():
        print(label, summary(rows))
    print("Repeating clock runtime seconds", receipt["seconds"])


if __name__ == "__main__":
    main()
