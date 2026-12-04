"""Use protected cells only as context and grade fresh equality links."""

from __future__ import annotations

import json
import random
from collections import Counter
from dataclasses import replace
from fractions import Fraction
from time import perf_counter

from joins import NAMES, WIDTHS, collapse, disjoint_pairs, geometry, prepare, support, write_receipt
from replay import components, physical_replay
from run_screen import ATTEMPT_CAP, CONTROL_REPS, NULL_REPS, Shuffler, checked_scan
from run_screen import matched_geometry, no_double, slots
from shorter import fraction_json, holm, upper_tail

SHUFFLE_SEEDS = (2153134, 2153266)
CONTROL_SEED = 2154234


def protected_positions(panels, sites):
    protected = {}
    for window in sites:
        panel = panels[window.panel]
        indices = panel.path[window.start:window.stop]
        protected[window] = frozenset(i for i, index in enumerate(indices) if index in panel.masked)
    return protected


def context_scan(packet, visible, sites, protected):
    base = checked_scan(packet, visible, sites)
    kept, witnesses = [], []
    for pair, full in sorted(base.pairs.items()):
        unavailable = protected[pair[0]] | protected[pair[1]]
        fresh_support = []
        for window in pair:
            panel = visible[window.panel]
            row = packet[window.panel]
            indices = panel.path[window.start:window.stop]
            spans, previous, edges = {}, {}, []
            for offset, index in enumerate(indices):
                if offset in unavailable:
                    continue
                label = row[index]
                first = spans.get(label, (offset, offset))[0]
                spans[label] = first, offset
                if label in previous:
                    edges.append((previous[label], offset))
                previous[label] = offset
            declared = support(spans, sites[window])
            audit = tuple((cut, count) for cut in sites[window]
                          if (count := sum(a < cut <= b for a, b in edges)) >= 2)
            assert declared == audit
            fresh_support.append(declared)
        if all(fresh_support):
            kept.append(pair)
        witnesses.append({
            "sites": [(NAMES[w.panel], w.start, w.width) for w in pair],
            "protected_aligned_offsets": sorted(unavailable),
            "full_support": full,
            "fresh_support": fresh_support,
        })
    events = collapse(kept)
    assert events == components(kept)
    return set(kept), events, witnesses


def plant_geometry(sites, protected):
    by_width = {}
    matched = matched_geometry(sites)
    for width in WIDTHS:
        compatible = []
        for a, b, offset in matched[width, 2]:
            held = protected[a] | protected[b]
            if not held:
                continue
            left = tuple(i for i in range(offset) if i not in held)
            right = tuple(i for i in range(offset, width) if i not in held)
            if min(len(left), len(right)) >= 2:
                compatible.append((a, b, offset, tuple(sorted(held)), left, right))
        by_width[width] = compatible
    return by_width


def paired_context_plant(rng, packet, panels, layout, alphabet):
    a, b, offset, held, left, right = layout
    for attempt in range(1, ATTEMPT_CAP + 1):
        used_left, used_right = rng.sample(left, 2), rng.sample(right, 2)
        pattern = slots(a.width, zip(used_left, used_right), 2)
        held_offset = rng.choice(held)
        fresh_offset = rng.choice(used_left if held_offset < offset else used_right)
        altered = list(pattern)
        altered[fresh_offset], altered[held_offset] = altered[held_offset], altered[fresh_offset]
        variants = [list(packet), list(packet)]
        for window in (a, b):
            indices = panels[window.panel].path[window.start:window.stop]
            names = rng.sample(alphabet, a.width - 2)
            for rows, layout in zip(variants, (pattern, altered)):
                row = list(rows[window.panel])
                for index, role in zip(indices, layout):
                    row[index] = names[role]
                rows[window.panel] = tuple(row)
        if all(no_double(rows[window.panel]) for rows in variants for window in (a, b)):
            return variants, (fresh_offset, held_offset), attempt
    raise RuntimeError("protected-context control placement reached its cap")


def run_controls(panels, visible, sites, protected):
    rng = random.Random(CONTROL_SEED)
    choices = plant_geometry(sites, protected)
    alphabet = sorted({value for panel in panels for value in panel.framed[1:]})
    shuffler = Shuffler(panels)
    receipts = []
    for trial in range(CONTROL_REPS):
        width = WIDTHS[trial % len(WIDTHS)]
        layout = rng.choice(choices[width])
        a, b, cut, *_ = layout
        matching = a, b
        packet, background_attempts = shuffler.sample(rng)
        variants, exchange, attempts = paired_context_plant(rng, packet, panels, layout, alphabet)
        grades = []
        for variant in variants:
            pairs, events, witnesses = context_scan(variant, visible, sites, protected)
            target = [(NAMES[w.panel], w.start, w.width) for w in matching]
            proof = next(w for w in witnesses if w["sites"] == target)
            assert all(proof["full_support"])
            grades.append((matching in pairs, len(events)))
        receipts.append({
            "width": width, "cut": cut, "target": target, "exchanged_offsets": exchange,
            "background_attempts": background_attempts, "placement_attempts": attempts,
            "positive_call": grades[0][0], "rival_target_call": grades[1][0],
            "rival_packet_call": grades[1][1] > 0,
        })
    return receipts


def main():
    begun = perf_counter()
    panels, raw, _, hashes = prepare()
    physical_replay(raw, panels)
    visible = tuple(replace(p, masked=frozenset({0})) for p in panels)
    sites = geometry(visible)
    protected = protected_positions(panels, sites)
    controls = run_controls(panels, visible, sites, protected)
    positive = sum(row["positive_call"] for row in controls)
    negative = sum(row["rival_packet_call"] for row in controls)

    draws = []
    for keep_equalities, seed in zip((False, True), SHUFFLE_SEEDS):
        shuffler = Shuffler(panels, keep_equalities)
        rng = random.Random(seed)
        replicates = []
        for _ in range(NULL_REPS):
            packet, attempts = shuffler.sample(rng)
            qualified, events, witnesses = context_scan(packet, visible, sites, protected)
            replicates.append((len(events), len(qualified), len(witnesses), attempts))
        draws.append(replicates)

    observed = tuple(p.framed for p in panels)
    matching, events, witnesses = context_scan(observed, visible, sites, protected)
    tails = [upper_tail(len(events), [row[0] for row in arm]) for arm in draws]
    corrected = holm(tails)
    if positive < 18 or negative > 2:
        verdict = "UNCLEAR"
    elif max(corrected) > Fraction(1, 20):
        verdict = "NOTHING"
    else:
        verdict = "SIGNAL" if disjoint_pairs(events) else "UNCLEAR"
    report = {
        "input_sha256": hashes, "widths": list(WIDTHS), "control_seed": CONTROL_SEED,
        "null_seeds": SHUFFLE_SEEDS, "controls": controls, "null_replicates": draws,
        "null_event_histograms": [dict(Counter(row[0] for row in arm)) for arm in draws],
        "inclusive_tails": list(map(fraction_json, tails)),
        "holm_tails": list(map(fraction_json, corrected)),
        "witnesses": witnesses, "observed_events": len(events),
        "observed_qualifying_windows": len(matching), "verdict": verdict,
    }
    write_receipt("context_links.json", report)
    print(json.dumps({"events": len(events), "qualifying_pairs": len(matching),
                      "full_pairs": len(witnesses), "controls": [positive, negative],
                      "holm_tails": list(map(float, corrected)), "verdict": verdict,
                      "null_histograms": report["null_event_histograms"],
                      "seconds": perf_counter() - begun}))


if __name__ == "__main__":
    main()
