"""Exact fixed-alphabet bounds for independent additive staircase sites."""

import itertools
import json
import random
import time
from bisect import bisect_right

import support
import trial


MOD = trial.MOD
CAP = 600
NAMES = ("EN27", "FI30", "P35", "P40")
PALETTES = (frozenset(range(26)) | {29}, *(frozenset(range(k)) for k in (30, 35, 40)))
INTERVALS = (26, 30, 35, 40)
FI_DIFFERENCES = {(a - b) % MOD for a in PALETTES[1] for b in PALETTES[1]}
PANEL_ENDS = tuple(itertools.accumulate(trial.LENGTHS))
DEFINITIONS = tuple(
    (reset, placement, emission, cut)
    for reset in ("continuous", "native")
    for placement in trial.ORDERS
    for emission in support.EMISSIONS
    for cut in range(1, trial.WIDTH + 1)
)
SITES = tuple((orb, depth) for orb in range(len(trial.ORB_ORDER))
              for depth in range(1, orb + 2))
SITE_INDEX = {site: i for i, site in enumerate(SITES)}


def partitions(row_groups, reset):
    if reset == "continuous":
        return tuple((length,) for length in trial.LENGTHS)
    return tuple(tuple(sum(1 for _ in segment) for _, segment in itertools.groupby(rows))
                 for rows in row_groups)


def block_slices(segments, initial):
    start = 0
    for panel in segments:
        for size in panel:
            first = min(size, initial)
            yield start, first
            for local in range(first, size, trial.WIDTH):
                yield start + local, min(trial.WIDTH, size - local)
            start += size
    assert start == PANEL_ENDS[-1]


def members(setting, row_groups, builder):
    reset, placement, emission, cut = setting
    order = trial.ORDERS[placement]
    segments = partitions(row_groups, reset)
    groups = [[] for _ in SITES]
    for start, width in block_slices(segments, cut):
        for offset, site in enumerate(builder(order, width, emission)):
            groups[SITE_INDEX[site]].append(start + offset)
    return tuple(map(tuple, groups))


def raw_position(index):
    panel = bisect_right(PANEL_ENDS, index)
    panel_start = PANEL_ENDS[panel - 1] if panel else 0
    return trial.LABELS[panel], index - panel_start + 2


def witness(groups, ranks, cache):
    best = None
    for group in groups:
        if group not in cache:
            cache[group] = next(
                ((left, right) for left, right in itertools.combinations(group, 2)
                 if (ranks[left] - ranks[right]) % MOD not in FI_DIFFERENCES),
                None,
            )
        pair = cache[group]
        if pair is not None and (best is None or pair < best):
            best = pair
    if best is None:
        return None
    left, right = best
    assert not any((ranks[left] - shift) % MOD in PALETTES[1]
                   and (ranks[right] - shift) % MOD in PALETTES[1] for shift in range(MOD))
    return {
        "positions": [raw_position(left), raw_position(right)],
        "cipher_ranks": [ranks[left], ranks[right]],
        "rank_difference": (ranks[left] - ranks[right]) % MOD,
    }


def circular_cost(observations):
    counts = [0] * MOD
    for value in observations:
        counts[value] += 1
    counts *= 2
    available = len(observations)
    if available < 2:
        return (0,) * len(PALETTES)
    missing = []
    for palette_index, width in enumerate(INTERVALS):
        captured = sum(counts[:width])
        best = captured
        if palette_index == 0:
            best += counts[29]
        for start in range(1, MOD):
            captured += counts[start + width - 1] - counts[start - 1]
            weight = captured + counts[start + 29] if palette_index == 0 else captured
            best = max(best, weight)
            if best == available:
                break
        missing.append(available - best)
    return tuple(missing)


def direct_cost(observations):
    if len(observations) < 2:
        return (0,) * len(PALETTES)
    return tuple(min(
        sum((rank - shift) % MOD not in palette for rank in observations)
        for shift in range(MOD)
    ) for palette in PALETTES)


def profiles(groups, packet, cache, scorer):
    results = []
    for group in groups:
        group_key = ("positions", group)
        if group_key not in cache:
            observations = tuple(sorted(packet[index] for index in group))
            ranks_key = ("ranks", observations)
            if ranks_key not in cache:
                cache[ranks_key] = scorer(observations)
            cache[group_key] = cache[ranks_key]
        results.append(cache[group_key])
    return tuple(map(sum, zip(*results))) if results else (0,) * len(PALETTES)


def by_panel(groups):
    return tuple(tuple(tuple(index for index in group if start <= index < end) for group in groups)
                 for start, end in zip((0, *PANEL_ENDS), PANEL_ENDS))


def plants(row_groups):
    rng = random.Random(20261205417)
    sources, _ = trial.plant_texts()
    audit = []
    for i in range(12):
        index = (103 * i + 17) % len(DEFINITIONS)
        reset, placement, emission, cut = DEFINITIONS[index]
        order = trial.ORDERS[placement]
        segments = partitions(row_groups, reset)
        plain = [trial.ALPHABET.index(letter) for panel in sources[i % len(sources)] for letter in panel]
        offsets = {site: rng.randrange(MOD) for site in SITES}
        wire = []
        for start, width in block_slices(segments, cut):
            row_fill = support.independent_tape(order, width, "identity")
            source = dict(zip(row_fill, plain[start:start + width]))
            wire.extend((source[site] + offsets[site]) % MOD
                        for site in support.independent_tape(order, width, emission))
        recovered = []
        for start, width in block_slices(segments, cut):
            emitted = {site: (wire[start + offset] - offsets[site]) % MOD
                       for offset, site in enumerate(support.tape(order, width, emission))}
            recovered.extend(emitted[site] for site in support.tape(order, width, "identity"))
        assert recovered == plain
        groups = members(DEFINITIONS[index], row_groups, support.tape)
        costs = profiles(groups, wire, {}, circular_cost)
        assert costs == profiles(groups, wire, {}, direct_cost)
        assert costs[1:] == (0, 0, 0)
        audit.append({"index": index, "setting": DEFINITIONS[index], "costs": costs})
    return audit


def report_full(packet, layouts, deadline, primary=False, audit=False):
    cache, direct_cache, witness_cache = {}, {}, {}
    rows = []
    for setting, groups in layouts.items():
        if time.perf_counter() > deadline:
            raise TimeoutError("Site palette bound elapsed cap")
        total = profiles(groups, packet, cache, circular_cost)
        audit_cut = setting[-1] in (1, 23, 66)
        if primary or (audit and audit_cut):
            assert total == profiles(groups, packet, direct_cache, direct_cost)
        result = {"setting": setting, "costs": total}
        if primary:
            members_by_panel = by_panel(groups)
            panels = [profiles(body, packet, cache, circular_cost) for body in members_by_panel]
            if audit_cut:
                assert panels == [profiles(body, packet, direct_cache, direct_cost)
                                  for body in members_by_panel]
            assert all(sum(body[k] for body in panels) <= total[k] for k in range(len(PALETTES)))
            result["panel_costs"] = panels
            pair = witness(groups, packet, witness_cache)
            if pair is not None:
                assert total[1] > 0
                result["fi_pair"] = pair
        rows.append(result)
    return rows


def minimum(rows):
    return dict(zip(NAMES, map(min, zip(*(row["costs"] for row in rows)))))


def main():
    start = time.perf_counter()
    eyes, chart, messages, panels, _ = trial.load_eyes()
    chart_ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    row_groups = tuple(tuple(trigram["row_pair"] for trigram in message["trigrams"][2:])
                       for message in messages)
    physical_groups = tuple(tuple(triangle[0][0] // 2 for triangle in panel.sites[2:])
                            for panel in panels)
    assert row_groups == physical_groups
    assert tuple(map(len, row_groups)) == trial.LENGTHS
    assert tuple(sum(group) for group in partitions(row_groups, "native")) == trial.LENGTHS
    plant_checks = plants(physical_groups)
    layouts = {}
    for setting in DEFINITIONS:
        groups = members(setting, row_groups, support.tape)
        independent = members(setting, physical_groups, support.independent_tape)
        assert groups == independent
        assert sorted(itertools.chain.from_iterable(groups)) == list(range(PANEL_ENDS[-1]))
        layouts[setting] = groups
    # Distinct site memberships, ignoring the names of independently shifted sites.
    classes = {tuple(sorted(groups)) for groups in layouts.values()}
    eye = report_full(support.flatten(eyes, chart_ranks), layouts, start + CAP, primary=True)
    print(f"Finished Eye audits in {time.perf_counter() - start:.2f}s", flush=True)
    controls, _ = trial.sample_controls(eyes)
    nulls = {}
    for arm, packets in controls.items():
        nulls[arm] = [
            minimum(report_full(support.flatten(packet, chart_ranks), layouts, start + CAP,
                                audit=(replicate == 1)))
            for replicate, packet in enumerate(packets[:8], 1)
        ]
        print(f"Finished {arm}: {time.perf_counter() - start:.2f}s", flush=True)

    receipt = {
        "palette_names": NAMES,
        "nominal_settings": len(DEFINITIONS),
        "distinct_unnamed_memberships": len(classes),
        "row_pair_segment_lengths": partitions(physical_groups, "native"),
        "source_plants": plant_checks,
        "elapsed_seconds": time.perf_counter() - start,
        "eye_by_setting": eye,
        "null_packetwise_best_costs": nulls,
    }
    (trial.RESULTS / "site_bounds.json").write_text(json.dumps(receipt, separators=(",", ":")) + "\n",
                                                   encoding="utf-8")


if __name__ == "__main__":
    main()
