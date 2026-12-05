"""Follow-up 2: exhaustive donor capacity and chart-aware grouping checks."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import groupby
import math
import time

from design import (
    ALPHABET, BULK, CASE_CPU, Cap, DOMAINS, LENGTHS, NOTE, OFFSETS, RESULTS, ROOT, SIZE, WIDTH, WINDOWS,
    catalogue, check, cpu, dump, fingerprint, hidden_names, historical, load, physical, pin, plant, prior_bookings,
    sample, selection_record, sha, sources, utc,
)
from anchor import remaining
from run import emit, frozen

WIDTHS = (24, 32, 48, 64)
BLIND = ("chart", "ordered_counts")


def chart_fingerprint(crop, hidden):
    seen = {}
    return bytes(seen.setdefault(site, 83 + len(seen)) if site in hidden else site for site in crop)


def block_fingerprint(crop, hidden=None):
    locations = {}
    for i, site in enumerate(crop):
        if hidden is None or site in hidden:
            locations[site] = locations.get(site, 0) | 1 << i
    ordered = sorted(locations, key=lambda site: locations[site] & -locations[site])
    first = 0 if hidden is None else 83
    substitute = {site: rank for rank, site in enumerate(ordered, first)}
    return bytes(substitute.get(site, site) for site in crop)


def retention(row):
    size, multiplicity = row["fingerprints"], row["truth_group_size"]
    return Fraction(SIZE, size * multiplicity) if size >= SIZE and multiplicity else Fraction(0)


def windows(width):
    return ((body, offset, origin + offset) for body, (origin, length) in enumerate(zip(OFFSETS, LENGTHS))
            for offset in range(length - width + 1))


def update_oracle(record, groups, multiplicity, loc):
    if groups > record["max_fingerprints"]:
        record.update(max_fingerprints=groups, at=loc)
    if groups >= SIZE:
        record["ten_crops"] += 1
        record["ten_singleton_crops"] += int(multiplicity == 1)
        record["max_retention"] = max(record["max_retention"], Fraction(SIZE, groups * multiplicity))


def capacity(vectors, truth, hidden, genre, draw, deadline, independent=False):
    oracle, blind, menus = {}, {}, {}
    hidden = frozenset(hidden)
    for width in WIDTHS:
        trial = dict(max_fingerprints=0, at=None, ten_crops=0, ten_singleton_crops=0, max_retention=Fraction(0))
        best, selected = {}, {}
        cache = {}
        for body, offset, start in windows(width):
            if not offset:
                check(deadline)
            true_crop = truth[start:start + width]
            crops = defaultdict(list)
            for vector in vectors:
                crops[vector[start:start + width]].append(vector)
            for crop in crops:
                if crop not in cache:
                    counts = Counter(crop) if independent else None
                    ordered_sites = sorted(hidden)
                    profile = (tuple(counts[site] for site in ordered_sites) if independent
                               else tuple(crop.count(site) for site in ordered_sites))
                    pattern = block_fingerprint(crop) if independent else fingerprint(crop)
                    chart = (block_fingerprint(crop, hidden) if independent else chart_fingerprint(crop, hidden)) if width == WIDTH else None
                    cache[crop] = (tuple(sorted(profile)), profile, pattern, chart)
            wanted, _, truth_pattern, _ = cache[true_crop]
            if independent:
                blocks = sorted((cache[c][2], len(v)) for c, v in crops.items() if cache[c][0] == wanted)
                multiplicity = sum(n for pattern, n in blocks if pattern == truth_pattern)
                groups = sum(1 for _ in groupby(pattern for pattern, _ in blocks))
            else:
                counts = Counter()
                for crop, members in crops.items():
                    profile, _, pattern, _ = cache[crop]
                    if profile == wanted:
                        counts[pattern] += len(members)
                groups, multiplicity = len(counts), counts[truth_pattern]
            update_oracle(trial, groups, multiplicity, [body, offset])
            if width != WIDTH:
                continue
            for rule in BLIND:
                if independent:
                    profile_key = 0 if rule == "chart" else 1
                    pattern_key = 3 if rule == "chart" else 2
                    buckets = defaultdict(dict)
                    indexed = sorted((cache[c][profile_key], cache[c][pattern_key], c) for c in crops)
                    for (profile, pattern), values in groupby(indexed, key=lambda row: row[:2]):
                        buckets[profile][pattern] = [v for _, _, c in values for v in crops[c]]
                else:
                    buckets = defaultdict(lambda: defaultdict(list))
                    for crop, members in crops.items():
                        sorted_profile, ordered_profile, raw_pattern, fixed_pattern = cache[crop]
                        profile, pattern = (sorted_profile, fixed_pattern) if rule == "chart" else (ordered_profile, raw_pattern)
                        buckets[profile][pattern].extend(members)
                for profile, groups in buckets.items():
                    rank = (-len(groups), body, offset, profile)
                    if rule not in best or rank < best[rule]:
                        best[rule], selected[rule] = rank, groups
        trial["max_retention"] = [trial["max_retention"].numerator, trial["max_retention"].denominator]
        oracle[width] = trial
        if width == WIDTH:
            for rule in BLIND:
                groups = selected[rule]
                representatives = sample((best[rule], groups), genre, draw, independent=independent)
                if len(representatives) >= SIZE:
                    menus[rule] = representatives[:SIZE]
                # selection_record uses the original all-site fingerprint. For the public chart,
                # use the anchor-independent group membership instead of recomputing that key.
                if rule == "chart":
                    state = "outside-profile"
                    matching = next((members for members in groups.values() if truth in members), ())
                    if matching:
                        state = ("lost-representative" if truth not in representatives else
                                 "retained" if truth in representatives[:SIZE] else "truncated")
                    size, body, offset, profile = best[rule]
                    blind[rule] = dict(body=body, offset=offset, profile=profile, fingerprints=-size,
                                       profile_vectors=sum(map(len, groups.values())), truth_group_size=len(matching),
                                       truth_state=state, menu=sha(b"".join(representatives[:SIZE])))
                else:
                    blind[rule] = selection_record((best[rule], groups), representatives, truth)
    return dict(oracle=oracle, blind=blind), menus


def remaining_sources(parts, occupied):
    by_section = defaultdict(list)
    for section, start, width in occupied:
        by_section[section].append((start, start + width))
    intervals, masks = [], []
    for section, base, text in parts:
        cursor = base
        used = bytearray(len(text) - base)
        for a, b in sorted(by_section[section]):
            assert base <= a < b <= len(text)
            if cursor < a:
                intervals.append(a - cursor)
            cursor = max(cursor, b)
            used[a - base:b - base] = b"\x01" * (b - a)
        if cursor < len(text):
            intervals.append(len(text) - cursor)
        masks.extend(sum(1 for _ in member) for taken, member in groupby(used) if not taken)
    assert intervals == masks
    widths = sorted(LENGTHS)
    bounds = [sum(length // width for length in intervals) // (len(widths) - i)
              for i, width in enumerate(widths)]
    return dict(free_runs=len(intervals), free_characters=sum(intervals), largest_gap=max(intervals, default=0),
                starts={w: sum(max(0, length - w + 1) for length in intervals) for w in widths},
                width_upper=dict(zip(widths, bounds)),
                packets_upper=min(*bounds, sum(intervals) // sum(LENGTHS)))


def poisson(probabilities):
    mass = [Fraction(1)]
    for p in probabilities:
        previous = mass
        mass = [Fraction(0)] * (len(previous) + 1)
        for j, weight in enumerate(previous):
            mass[j] += (1 - p) * weight
            mass[j + 1] += p * weight
    assert sum(mass) == 1
    p_zero = math.prod(1 - p for p in probabilities)
    assert p_zero == mass[0] and sum(j * mass[j] for j in range(len(mass))) == sum(probabilities)
    return dict(expectation=float(sum(probabilities)), zero=float(p_zero), at_least_12=float(sum(mass[12:])))


def run():
    start, begun = cpu(), time.monotonic()
    primary_path = RESULTS / "primary.json"
    anchor_path = RESULTS / "anchor.json"
    primary, anchor = load(primary_path), load(anchor_path)
    original = frozen()
    native = ROOT / original["native"]["absolute"]["path"]
    assert pin(native) == original["native"]["absolute"]
    note = BULK / "coverage_protocol.md"
    note.write_bytes(NOTE.read_bytes())
    freeze = emit("coverage_freeze", dict(protocol=pin(note), script=pin(ROOT / "scripts/work/W358/coverage.py"),
                                           primary=pin(primary_path), previous=pin(anchor_path)))
    earlier = sum(anchor["costs"][k] for k in ("prepare", "score", "replay"))
    deadline = start + remaining(primary, earlier)
    train, books = sources(independent=True)
    names = hidden_names(train, ALPHABET)
    encoder = historical()
    stocks = {g: {s: chars for s, _, chars in v} for g, v in books.items()}
    old_spent = {r["case"]: r["spent"] for r in anchor["rows"]}
    bookings = prior_bookings()
    initial = {g: remaining_sources(books[g], bookings[g]) for g in DOMAINS}
    for old in primary["rows"]:
        bookings[old["genre"]].extend(old["positions"])
        bookings[old["genre"]].extend(old.get("control_positions", []))
    after_main = {g: remaining_sources(books[g], bookings[g]) for g in DOMAINS}
    for old in anchor["rows"]:
        bookings[old["genre"]].extend(old.get("control_positions", []))
    after_anchor = {g: remaining_sources(books[g], bookings[g]) for g in DOMAINS}
    rows = []
    for old in primary["rows"]:
        if "selector" not in old or old["replay"]["status"] != "verified":
            continue
        genre, draw, case = old["genre"], old["draw"], old["case"]
        base = cpu()
        spent = old_spent.get(case, old["replay"]["aggregate_cpu"])
        end = min(deadline, base + CASE_CPU - spent)
        result = dict(case=case, genre=genre, draw=draw, status="verified")
        try:
            check(end)
            text = [stocks[genre][section][offset:offset + width] for section, offset, width in old["positions"]]
            key, ring, truth, cipher, hidden = plant(encoder, text, names, genre, draw)
            stats, catalogue_rows = catalogue(native, key, ring, cipher, truth, hidden, names, encoder, end)
            assert stats == old["catalogue"] and sha(b"".join(sorted(catalogue_rows))) == old["catalogue_sha256"]
            check(end)
            unordered = frozenset(catalogue_rows)
            forecast, menus = capacity(unordered, truth, hidden, genre, draw, end)
            other, audited_menus = capacity(sorted(unordered, reverse=True), truth, hidden, genre, draw, end,
                                            independent=True)
            assert forecast == other and menus == audited_menus
            framed = physical(key, ring, truth, None)
            for menu in menus.values():
                assert all(physical(key, ring, vector, catalogue_rows[vector]) == framed for vector in menu)
            check(end)
            result.update(forecast, primary=old["selector"], vectors=len(unordered),
                          checked_witnesses=sum(map(len, menus.values())))
        except Cap:
            result["status"] = "cpu-cap"
        result["cpu"] = cpu() - base
        result["aggregate_cpu"] = spent + result["cpu"]
        rows.append(result)
        if draw % 16 == 0:
            print("coverage", case, result["status"], "CPU", round(cpu() - start, 2), flush=True)
    groups = {}
    for genre in DOMAINS:
        members = [r for r in rows if r["genre"] == genre]
        complete = [r for r in members if r["status"] == "verified"]
        blind = {}
        for name in ("primary", *BLIND):
            selected = [r["primary"] if name == "primary" else r["blind"][name] for r in complete]
            full = [v for v in selected if v["fingerprints"] >= SIZE]
            blind[name] = dict(ten=len(full), outcomes=Counter(r["truth_state"] for r in full),
                               retention=poisson([retention(r) for r in selected]))
        oracle = {}
        for width in WIDTHS:
            available = [r["oracle"][width] for r in complete]
            oracle[width] = dict(packets_with_ten=sum(v["ten_crops"] > 0 for v in available),
                                 packets_with_singleton=sum(v["ten_singleton_crops"] > 0 for v in available),
                                 ten_crops=sum(v["ten_crops"] for v in available),
                                 singleton_crops=sum(v["ten_singleton_crops"] for v in available),
                                 best_case=max((v["max_fingerprints"] for v in available), default=0),
                                 best_seed_retention=poisson([Fraction(*v["max_retention"]) for v in available]))
        groups[genre] = dict(completed=len(complete), capped=len(members) - len(complete), blind=blind, oracle=oracle)
    costs = dict(cpu=cpu() - start, wall=time.monotonic() - begun)
    dump(RESULTS / "coverage.json", dict(utc=utc(), freeze=freeze, rows=rows, groups=groups, budget=costs,
                                          source=dict(initial=initial, after_primary=after_main, after_anchor=after_anchor)))
    print(groups, costs, flush=True)


if __name__ == "__main__":
    assert sum(1 for _ in windows(WIDTH)) == len(WINDOWS)
    run()
