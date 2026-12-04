"""Screen one-position discordance while retaining both repeat-link certificates."""

from __future__ import annotations

import itertools
import json
import random
from collections import Counter, defaultdict
from time import perf_counter

from joins import NAMES, WIDTHS, canonical_signature, collapse, disjoint_pairs
from joins import geometry, panel_pairs, prepare, support, write_receipt
from replay import components, distances, physical_replay
from run_screen import ATTEMPT_CAP, CONTROL_REPS, NULL_REPS, Shuffler
from run_screen import matched_geometry, no_double, paired_plant

NULL_SEED = 2152534
CONTROL_SEED = 2153434
HOLE = 255


def canonical_holes(values, cuts):
    encoding, spans, _ = canonical_signature(values)
    certificate = support(spans, cuts)
    if not certificate:
        return
    classes = defaultdict(list)
    for i, representative in enumerate(encoding):
        classes[representative].append(i)
    for hole, first in enumerate(encoding):
        members = classes[first]
        kept = certificate
        if len(members) > 1:
            last = members[-1]
            new_first = members[1] if hole == first else first
            new_last = members[-2] if hole == last else last
            kept = tuple((cut, remaining)
                         for cut, count in certificate
                         if (remaining := (count - (first < cut <= last)
                                           + (new_first < cut <= new_last))) >= 2)
        if kept:
            adjusted = bytearray(encoding)
            if hole == first and len(members) > 1:
                for position in members[1:]:
                    adjusted[position] = members[1]
            adjusted[hole] = HOLE
            yield bytes(adjusted), hole, kept, encoding


def gap_holes(values, cuts):
    gaps = distances(values)
    edges = [(i - d, i) for i, d in enumerate(gaps) if d]
    certificate = [(cut, count) for cut in cuts
                   if (count := sum(a < cut <= b for a, b in edges)) >= 2]
    if not certificate:
        return
    successor = dict(edges)
    for hole, gap in enumerate(gaps):
        predecessor = hole - gap if gap else None
        following = successor.get(hole)
        kept = []
        for cut, count in certificate:
            count -= predecessor is not None and predecessor < cut <= hole
            count -= following is not None and hole < cut <= following
            count += (predecessor is not None and following is not None
                      and predecessor < cut <= following)
            if count >= 2:
                kept.append((cut, count))
        if kept:
            adjusted = bytearray(gaps)
            if following is not None:
                adjusted[following] = following - predecessor if predecessor is not None else 0
            adjusted[hole] = HOLE
            yield bytes(adjusted), hole, tuple(kept), gaps


def find_pairs(packet, panels, sites, enumerator):
    signatures = defaultdict(list)
    for window, cuts in sites.items():
        if not cuts:
            continue
        row = packet[window.panel]
        path = panels[window.panel].path
        values = tuple(row[i] for i in path[window.start:window.stop])
        for signature, hole, kept, full in enumerator(values, cuts):
            signatures[signature].append((window, hole, kept, full))
    pairs = defaultdict(dict)
    for occurrences in signatures.values():
        for (a, hole, left, full_a), (b, other, right, full_b) in itertools.combinations(occurrences, 2):
            assert hole == other
            if a.panel != b.panel and full_a != full_b:
                if a.panel < b.panel:
                    pairs[a, b][hole] = left, right
                else:
                    pairs[b, a][hole] = right, left
    return dict(pairs)


def checked_pairs(packet, panels, sites):
    declared = find_pairs(packet, panels, sites, canonical_holes)
    replayed = find_pairs(packet, panels, sites, gap_holes)
    assert declared == replayed
    events = collapse(declared)
    assert events == components(replayed)
    return declared, events


def direct_replay(packet, panels, sites, windows, hole):
    projected = []
    crossing = []
    unprojected = []
    for window in windows:
        panel = panels[window.panel]
        row = packet[window.panel]
        indices = panel.path[window.start:window.stop]
        labels = [row[index] for index in indices]
        kept = [i for i in range(window.width) if i != hole]
        # Explicit comparison over every pair of retained original offsets.
        projected.append({(a, b) for a, b in itertools.combinations(kept, 2)
                          if labels[a] == labels[b]})
        unprojected.append(distances(labels))
        links = defaultdict(list)
        for i in kept:
            links[labels[i]].append(i)
        kept_cuts = []
        for cut in sites[window]:
            support_count = sum(positions[0] < cut <= positions[-1] for positions in links.values())
            if support_count >= 2:
                kept_cuts.append((cut, support_count))
        crossing.append(tuple(kept_cuts))
    return projected[0] == projected[1] and unprojected[0] != unprojected[1], tuple(crossing)


def disturb(rng, panels, variants, patterns, windows):
    common_singletons = [i for i in range(windows[0].width)
                         if all(pattern.count(pattern[i]) == 1 for pattern in patterns)]
    recipient = windows[1]
    panel = panels[recipient.panel]
    indices = panel.path[recipient.start:recipient.stop]
    for attempt in range(1, ATTEMPT_CAP + 1):
        hole, donor = rng.sample(common_singletons, 2)
        disturbed = []
        for variant in variants:
            packet = list(variant)
            row = list(packet[recipient.panel])
            row[indices[hole]] = row[indices[donor]]
            packet[recipient.panel] = tuple(row)
            disturbed.append(packet)
        if all(no_double(packet[recipient.panel]) for packet in disturbed):
            return disturbed, hole, donor, attempt
    raise RuntimeError("discordant control placement reached its cap")


def controls(panels, sites, shuffler):
    choices = matched_geometry(sites)
    alphabet = sorted({value for panel in panels for value in panel.framed[1:]})
    rng = random.Random(CONTROL_SEED)
    data = []
    for trial in range(CONTROL_REPS):
        width, repeated = WIDTHS[trial % len(WIDTHS)], 2 + trial % 3
        a, b, cut = rng.choice(choices[width, repeated])
        windows = a, b
        background, background_tries = shuffler.sample(rng)
        variants, patterns, tries = paired_plant(
            rng, background, panels, windows, cut, repeated, alphabet,
        )
        disturbed, hole, donor, repair_tries = disturb(rng, panels, variants, patterns, windows)
        outputs = []
        for packet in disturbed:
            runs, events = checked_pairs(packet, panels, sites)
            repaired, crossing = direct_replay(packet, panels, sites, windows, hole)
            assert repaired
            assert bool(crossing[0] and crossing[1]) == (hole in runs.get(windows, {}))
            outputs.append((hole in runs.get(windows, {}), len(events)))
        data.append({
            "windows": [(NAMES[w.panel], w.start, w.width) for w in windows],
            "seam": cut, "repeated_types": repeated, "hole": hole, "donor": donor,
            "background_attempts": background_tries, "plant_attempts": tries,
            "discordance_attempts": repair_tries, "positive_call": outputs[0][0],
            "negative_call": bool(outputs[1][1]), "packet_events": [r[1] for r in outputs],
        })
    return data


def main():
    begun = perf_counter()
    panels, raw, _, hashes = prepare()
    coordinates = physical_replay(raw, panels)
    sites = geometry(panels)
    shuffler = Shuffler(panels)
    planted = controls(panels, sites, shuffler)
    positives = sum(row["positive_call"] for row in planted)
    negatives = sum(row["negative_call"] for row in planted)
    rng = random.Random(NULL_SEED)
    null = []
    for _ in range(NULL_REPS):
        shuffled, attempts = shuffler.sample(rng)
        pairs, events = checked_pairs(shuffled, panels, sites)
        null.append([len(events), len(pairs), attempts])

    packet = tuple(p.framed for p in panels)
    pairs, events = checked_pairs(packet, panels, sites)
    tail = (1 + sum(n >= len(events) for n, _, _ in null)) / (1 + len(null))
    survivors = []
    for windows, repairs in sorted(pairs.items()):
        record = {"windows": [], "repairs": repairs}
        for window in windows:
            path = panels[window.panel].path[window.start:window.stop]
            record["windows"].append({
                "panel": NAMES[window.panel], "start": window.start, "width": window.width,
                "framed_path": path, "coordinates": [coordinates[window.panel][i] for i in path],
            })
        for hole, support_after_erase in repairs.items():
            restored, crossing = direct_replay(packet, panels, sites, windows, hole)
            assert restored and crossing == support_after_erase
        survivors.append(record)
    if positives < 18 or negatives > 2:
        verdict = "UNCLEAR"
    elif tail > 0.05:
        verdict = "NOTHING"
    else:
        verdict = "SIGNAL" if disjoint_pairs(events) else "UNCLEAR"
    data = {
        "widths": list(WIDTHS), "input_sha256": hashes, "null_seed": NULL_SEED,
        "control_seed": CONTROL_SEED, "controls": planted, "null": null, "tail": tail,
        "observed_events": len(events),
        "observed_pairs": [[NAMES[a], NAMES[b]] for a, b in panel_pairs(events)],
        "observed_witnesses": survivors, "verdict": verdict,
    }
    write_receipt("discordant.json", data)
    print(json.dumps({"events": len(events), "qualifying_pairs": len(pairs),
                      "null_histogram": dict(Counter(row[0] for row in null)),
                      "controls": [positives, negatives], "tail": tail,
                      "verdict": verdict, "seconds": perf_counter() - begun}))


if __name__ == "__main__":
    main()
