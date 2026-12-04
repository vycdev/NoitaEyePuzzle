"""Run the frozen W215 screen and write compact receipts."""

from __future__ import annotations

import itertools
import json
import random
from collections import Counter, defaultdict
from time import perf_counter

from joins import NAMES, WIDTHS, disjoint_pairs, geometry, panel_pairs, prepare, scan, write_receipt
from replay import describe_pairs, physical_replay, scan_gaps

NULL_SEED = 2152224
CONTROL_SEED = 2152162
NULL_REPS = 399
CONTROL_REPS = 24
ATTEMPT_CAP = 10_000


def no_double(row):
    return all(a != b for a, b in zip(row[1:], row[2:]))


class Shuffler:
    def __init__(self, panels, keep_equalities=False):
        self.panels = panels
        self.keep_equalities = keep_equalities
        self.free = [self.free_groups(panel) for panel in panels]
        self.label_pools = [
            [tuple(panel.framed[group[0]] for group in subset) for subset in subsets]
            for panel, subsets in zip(panels, self.free)
        ]
        self.histograms = [
            [Counter(panel.framed[index] for index in stratum) for stratum in panel.strata]
            for panel in panels
        ]
        assert all(no_double(panel.framed) for panel in panels)

    def free_groups(self, panel):
        if not self.keep_equalities:
            return [tuple((index,) for index in stratum if index not in panel.masked)
                    for stratum in panel.strata]
        pools = []
        for stratum in panel.strata:
            classes = defaultdict(list)
            for index in stratum:
                classes[panel.framed[index]].append(index)
            grouped = defaultdict(list)
            for indices in classes.values():
                if not any(index in panel.masked for index in indices):
                    grouped[len(indices)].append(tuple(indices))
            pools.extend(grouped.values())
        return pools

    def sample(self, rng):
        packet, attempts = [], []
        for panel, subsets, pools, expected in zip(
                self.panels, self.free, self.label_pools, self.histograms):
            for attempt in range(1, ATTEMPT_CAP + 1):
                row = list(panel.framed)
                for subset, pool in zip(subsets, pools):
                    if len(subset) < 2:
                        continue
                    labels = list(pool)
                    rng.shuffle(labels)
                    for group, value in zip(subset, labels):
                        for index in group:
                            row[index] = value
                if no_double(row):
                    assert all(row[index] == panel.framed[index] for index in panel.masked)
                    assert [Counter(row[index] for index in stratum)
                            for stratum in panel.strata] == expected
                    if self.keep_equalities:
                        for stratum in panel.strata:
                            mapping = {panel.framed[index]: row[index] for index in stratum}
                            assert len(mapping) == len(set(mapping.values()))
                            assert all(mapping[panel.framed[index]] == row[index] for index in stratum)
                    packet.append(tuple(row))
                    attempts.append(attempt)
                    break
            else:
                raise RuntimeError("no-double panel rejection reached its cap")
        return tuple(packet), tuple(attempts)


def matched_geometry(sites):
    aligned = defaultdict(list)
    for window, cuts in sorted(sites.items()):
        if len(cuts) == 1:
            aligned[window.width, cuts[0]].append(window)
    eligible = defaultdict(list)
    for (width, cut), windows in sorted(aligned.items()):
        for count in (2, 3, 4):
            if min(cut, width - cut) < count or max(cut, width - cut) < 2 * count:
                continue
            for a, b in itertools.combinations(windows, 2):
                if a.panel != b.panel:
                    eligible[width, count].append((a, b, cut))
    return eligible


def slots(width, cuts, repeat_types):
    positions = [None] * width
    for label, (a, b) in enumerate(cuts):
        positions[a] = positions[b] = label
    singletons = iter(range(repeat_types, width - repeat_types))
    return tuple(next(singletons) if label is None else label for label in positions)


def paired_plant(rng, background, panels, window_pair, cut, count, alphabet):
    width = window_pair[0].width
    left, right = range(cut), range(cut, width)
    long_sides = [side for side in (left, right) if len(side) >= 2 * count]
    for attempt in range(1, ATTEMPT_CAP + 1):
        plant = slots(width, zip(rng.sample(left, count), rng.sample(right, count)), count)
        same_side = rng.choice(long_sides)
        pick = rng.sample(same_side, 2 * count)
        negative = slots(width, zip(pick[:count], pick[count:]), count)
        variants = [list(background), list(background)]
        for window in window_pair:
            panel = panels[window.panel]
            indices = panel.path[window.start:window.stop]
            names = rng.sample(alphabet, width - count)
            assert not set(indices) & panel.masked
            assert Counter(names[i] for i in plant) == Counter(names[i] for i in negative)
            for packet, pattern in zip(variants, (plant, negative)):
                row = list(packet[window.panel])
                for index, label in zip(indices, pattern):
                    row[index] = names[label]
                packet[window.panel] = tuple(row)
        if all(no_double(packet[window.panel])
               for packet in variants for window in window_pair):
            return variants, (plant, negative), attempt
    raise RuntimeError("geometry-matched plant rejection reached its cap")


def checked_scan(packet, panels, sites, widths=WIDTHS, cuts=None):
    result = scan(packet, panels, sites, widths)
    replay = scan_gaps(packet, panels, cuts, widths)
    assert result == replay
    return result


def summary(result, sites, menu=WIDTHS):
    categories = Counter()
    widths = Counter()
    for (a, b), (a_support, b_support) in result.pairs.items():
        sides_crossing = sum(bool(sites[w]) for w in (a, b))
        sides_qualified = bool(a_support) + bool(b_support)
        categories[f"cuts_in_{sides_crossing}_windows__support_in_{sides_qualified}"] += 1
        widths[a.width] += 1
    return {
        "legal_windows_by_width": dict(zip(menu, result.legal)),
        "windows_with_two_repeated_types_by_width": dict(zip(menu, result.repeated)),
        "putative_pairs_by_width": dict(widths),
        "categories": dict(categories),
        "qualifying_window_pairs": len(result.qualified),
        "events": len(result.events),
        "panel_pairs": [[NAMES[a], NAMES[b]] for a, b in panel_pairs(result.events)],
        "has_two_disjoint_panel_pairs": disjoint_pairs(result.events),
    }


def run_controls(panels, sites, shuffler, widths=WIDTHS, seed=CONTROL_SEED):
    rng = random.Random(seed)
    choices = matched_geometry(sites)
    alphabet = sorted({value for panel in panels for value in panel.framed[1:]})
    controls = []
    for trial in range(CONTROL_REPS):
        width, repeat_types = widths[trial % len(widths)], 2 + trial % 3
        a, b, cut = rng.choice(choices[width, repeat_types])
        target = a, b
        background, tries = shuffler.sample(rng)
        variants, patterns, plant_tries = paired_plant(
            rng, background, panels, target, cut, repeat_types, alphabet,
        )
        base = checked_scan(background, panels, sites, widths)
        positive, negative = [checked_scan(packet, panels, sites, widths) for packet in variants]
        assert target in positive.pairs and negative.pairs[target] == ((), ())
        assert all(Counter(Counter(pattern).values()) == {1: width - 2 * repeat_types,
                                                            2: repeat_types}
                   for pattern in patterns)
        controls.append({
            "trial": trial + 1, "target": [(NAMES[w.panel], w.start, w.width) for w in target],
            "cut_offset": cut, "repeated_types": repeat_types,
            "eligible_geometries": len(choices[width, repeat_types]),
            "target_patterns": patterns, "sampling_attempts": tries,
            "plant_attempts": plant_tries, "target_positive": target in positive.qualified,
            "target_negative": target in negative.qualified, "base_events": len(base.events),
            "positive_events": len(positive.events), "negative_events": len(negative.events),
        })
    return controls


def run_null(panels, sites, shuffler):
    rng = random.Random(NULL_SEED)
    results = []
    for _ in range(NULL_REPS):
        packet, tries = shuffler.sample(rng)
        null = checked_scan(packet, panels, sites)
        results.append({
            "events": len(null.events), "attempts": tries, "matched_pairs": len(null.pairs),
            "qualifying_window_pairs": len(null.qualified),
            "two_disjoint_pairs": disjoint_pairs(null.events),
        })
    return results


def main():
    started = perf_counter()
    panels, raw, history, hashes = prepare()
    coordinates = physical_replay(raw, panels)
    sites = geometry(panels)
    shuffler = Shuffler(panels)
    after_prepare = perf_counter()
    controls = run_controls(panels, sites, shuffler)
    after_controls = perf_counter()
    nulls = run_null(panels, sites, shuffler)
    after_null = perf_counter()
    observed = checked_scan(tuple(panel.framed for panel in panels), panels, sites)
    receipts = describe_pairs(observed, panels, coordinates)
    observed_summary = summary(observed, sites)
    pos = sum(row["target_positive"] for row in controls)
    neg = sum(row["negative_events"] > 0 for row in controls)
    hits = sum(row["events"] >= len(observed.events) for row in nulls)
    tail = (hits + 1) / (NULL_REPS + 1)
    if pos < 18 or neg > 2:
        verdict = "UNCLEAR"
    elif tail > 0.05:
        verdict = "NOTHING"
    else:
        verdict = "SIGNAL" if disjoint_pairs(observed.events) else "UNCLEAR"
    report = {
        "settings": {
            "widths": list(WIDTHS), "null_seed": NULL_SEED, "null_reps": NULL_REPS,
            "control_seed": CONTROL_SEED, "control_reps_per_kind": CONTROL_REPS,
            "attempt_cap": ATTEMPT_CAP,
        },
        "input_sha256": hashes, "history": history, "observed": observed_summary,
        "geometry": [{
            "panel": name, "body_length": len(panel.path),
            "masked_body_indices": sorted(i - 1 for i in panel.masked if i),
            "row_local_body_path_framed_indices": panel.path, "du_cuts": panel.cuts,
            "legal_windows": sum(w.panel == number for w in sites),
            "windows_with_du_cut": sum(w.panel == number and bool(c) for w, c in sites.items()),
        } for number, (name, panel) in enumerate(zip(NAMES, panels))],
        "controls": {"planted_calls": pos, "one_sided_packet_calls": neg, "trials": controls},
        "null": {"inclusive_tail": tail, "ties_or_exceedances": hits,
                 "event_histogram": dict(Counter(row["events"] for row in nulls)),
                 "replicates": nulls},
        "verdict": verdict,
    }
    write_receipt("screen.json", report)
    write_receipt("replayed_eye_pairs.json", receipts)
    print(json.dumps({
        "historical": history, "observed": observed_summary, "controls": [pos, neg],
        "null_event_histogram": report["null"]["event_histogram"],
        "tail": tail, "verdict": verdict,
        "seconds": {"prepare": after_prepare - started, "controls": after_controls - after_prepare,
                    "nulls": after_null - after_controls, "total": perf_counter() - started},
    }, sort_keys=True))


if __name__ == "__main__":
    main()
