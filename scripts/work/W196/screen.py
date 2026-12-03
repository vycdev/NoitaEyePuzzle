"""Screen a trained raw marker and ordered-pair list against registered cores."""

import argparse
from collections import Counter
import hashlib
import json
from math import comb
from pathlib import Path
from random import Random
import re
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W047"))
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import load as load_corpus
from fa2101_glyphs import CSV_PATH, JSON_PATH, ORDER, published_sheet
from marker_erasure import mapped_prefix


ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
OUTPUT = ROOT / "results/work/W196"
PANELS = tuple(name[0].upper() + name[-1] for name in ORDER)
TRAIN, HOLD = PANELS[:6], PANELS[6:]
CUT = 24
HALO = 8
NULL_DRAWS = 399
EYE_NULL_SEED = 196213602


def no_double(seq):
    return all(a != b for a, b in zip(seq, seq[1:]))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_receipt(name, receipt):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    target = OUTPUT / name
    target.write_text(json.dumps(receipt, separators=(",", ":"), sort_keys=True) + "\n")


def read_eyes():
    sheet = published_sheet()
    companion = load_corpus()
    assert tuple(sheet) == ORDER
    assert all(sheet[name] == companion[name]["values"] for name in ORDER)
    bodies = {panel: tuple(sheet[name][1:]) for panel, name in zip(PANELS, ORDER)}
    assert all(body[0] == 66 and no_double(body) for body in bodies.values())
    assert sum(map(len, bodies.values())) == 1027
    assert len(set().union(*bodies.values())) == 83
    pattern = r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\) \|"
    rows = [
        (name, ((a, int(a0), int(a1)), (b, int(b0), int(b1))))
        for name, a, a0, a1, b, b0, b1 in re.findall(pattern, ATLAS.read_text(), re.M)
    ]
    assert [row[0] for row in rows] == [f"P{i:02}" for i in range(1, 19)]
    return bodies, rows


def opportunities(body):
    return zip(body[CUT:], zip(body[CUT + 1:], body[CUT + 2:]))


def learn(bodies):
    suffix_counts = Counter(x for panel in TRAIN for x in bodies[panel][CUT:])
    joint = Counter(event for panel in TRAIN for event in opportunities(bodies[panel]))
    pair_counts = Counter()
    for (marker, pair), repeats in joint.items():
        pair_counts[pair] += repeats
    ranked = sorted(
        (-repeats, marker, pair, pair_counts[pair] - repeats)
        for (marker, pair), repeats in joint.items()
        if 2 <= suffix_counts[marker] <= 8 and pair_counts[pair] > repeats
    )
    menu = []
    entries_per_marker = Counter()
    for negated, marker, pair, unmarked in ranked:
        if entries_per_marker[marker] >= 4:
            continue
        menu.append((marker, pair, -negated, unmarked))
        entries_per_marker[marker] += 1
    marker = menu[0][0] if menu else None
    return {
        "marker": marker,
        "pairs": [pair for symbol, pair, _, _ in menu if symbol == marker],
        "menu": menu,
        "before_per_marker_cap": len(ranked),
        "rare_labels": sum(2 <= count <= 8 for count in suffix_counts.values()),
        "suffix_counts": sorted(suffix_counts.items()),
        "opportunities": sum(joint.values()),
    }


def frequency_table(bodies, marker, pairs):
    counts = {panel: [0, 0, 0, 0] for panel in HOLD}
    for panel in HOLD:
        for preceding, pair in opportunities(bodies[panel]):
            bucket = 0 if preceding == marker else 2
            counts[panel][bucket] += pair in pairs
            counts[panel][bucket + 1] += 1
    return counts


def sum_frequencies(counts):
    return tuple(map(sum, zip(*counts.values())))


def hypergeom_tail(marker_hits, marker_total, other_hits, other_total):
    all_hits = marker_hits + other_hits
    all_total = marker_total + other_total
    numerator = sum(
        comb(all_hits, h) * comb(all_total - all_hits, marker_total - h)
        for h in range(marker_hits, min(marker_total, all_hits) + 1)
        if marker_total - h <= all_total - all_hits
    )
    return numerator, comb(all_total, marker_total)


def at_least_rate(null, observed):
    hits, total = null[:2]
    target_hits, target_total = observed[:2]
    return hits * max(1, target_total) >= target_hits * max(1, total)


def shuffled_suffix(body, rng):
    suffix = list(body[CUT:])
    attempts = 0
    while True:
        attempts += 1
        rng.shuffle(suffix)
        if suffix[0] != body[CUT - 1] and no_double(suffix):
            return (*body[:CUT], *suffix), attempts


def enrichment(bodies, marker, pairs, seed):
    counts = frequency_table(bodies, marker, pairs)
    observed = sum_frequencies(counts)
    h, n, other_h, other_n = observed
    exact_tail = hypergeom_tail(*observed)
    rng = Random(seed)
    null = []
    attempts = 0
    for _ in range(NULL_DRAWS):
        packet = {}
        for panel in HOLD:
            packet[panel], tries = shuffled_suffix(bodies[panel], rng)
            attempts += tries
        null.append(sum_frequencies(frequency_table(packet, marker, pairs)))
    tail_hits = sum(at_least_rate(row, observed) for row in null)
    rate_support = sorted({(x / n_ if n_ else 0.0) for x, n_, _, _ in null})
    return {
        "by_panel": counts,
        "pooled": observed,
        "risk_difference": h / n - other_h / other_n if n and other_n else None,
        "hypergeom_tail": exact_tail,
        "null_rate_support": rate_support,
        "shuffle_tail": (1 + tail_hits, 1 + NULL_DRAWS),
        "null_histogram": sorted(Counter(null).items()),
        "null_attempts": attempts,
        "passes": bool(n and other_n and h * other_n > other_h * n
                       and 20 * exact_tail[0] <= exact_tail[1]
                       and 20 * (1 + tail_hits) <= 1 + NULL_DRAWS),
    }


def halo_indices(body, start, end, direction, width=HALO):
    if direction == "left":
        return tuple(range(start - 1, max(-1, start - width - 1), -1))
    return tuple(range(end, min(len(body), end + width)))


def registration(bodies, row):
    _, bounds = row
    core = [bodies[panel][start:end] for panel, start, end in bounds]
    assert len(core[0]) == len(core[1]) and len(core[0]) >= 2
    arrows = set(zip(*core))
    forward = dict(arrows)
    inverse = {v: k for k, v in arrows}
    assert len(forward) == len(inverse) == len(arrows)
    return forward, inverse


def edited_prefix(forward, inverse, sequences, side, drop):
    retained = list(sequences)
    edited = sequences[side]
    retained[side] = edited[:drop] + edited[drop + 1:]
    size = mapped_prefix(forward, *retained)
    assert all(inverse[right] == left
               for left, right in zip(retained[0][:size], retained[1][:size]))
    return size


def halos(bodies, rows, marker, pairs, editable=HOLD, width=HALO):
    tables = []
    for row in rows:
        name, bounds = row
        forward, inverse = registration(bodies, row)
        for direction in ("left", "right"):
            indices = [halo_indices(bodies[p], a, b, direction, width) for p, a, b in bounds]
            seqs = [tuple(bodies[p][i] for i in idx) for (p, _, _), idx in zip(bounds, indices)]
            baseline = mapped_prefix(forward, *seqs)
            for side, (panel, start, end) in enumerate(bounds):
                if panel not in editable:
                    continue
                body = bodies[panel]
                own = indices[side]
                maximum = min(len(own) - 1, len(indices[1 - side]))
                scores = {
                    idx: edited_prefix(forward, inverse, seqs, side, offset)
                    for offset, idx in enumerate(own)
                    if maximum >= max(baseline + 2, offset + 1)
                }
                gains = {
                    idx: score - baseline
                    for offset, idx in enumerate(own)
                    if idx in scores and (score := scores[idx]) >= max(baseline + 2, offset + 1)
                }
                hits, nominated = [], []
                for idx in scores:
                    if idx < CUT or idx + 2 >= len(body) or body[idx] != marker:
                        continue
                    pair = tuple(body[idx + 1:idx + 3])
                    nominated.append((idx, pair))
                    if pair not in pairs:
                        continue
                    pred_gain = gains.get(idx - 1, 0) if idx - 1 in scores else None
                    retained = [i for i in own if i != idx][:scores[idx]]
                    verified = set(retained) | set(range(start, end))
                    hits.append({
                        "index": idx, "pair": pair, "marker_gain": gains.get(idx, 0),
                        "predecessor_gain": pred_gain,
                        "pair_in_verified_extension": idx + 1 in verified and idx + 2 in verified,
                    })
                tables.append({
                    "row": name, "panels": sorted(b[0] for b in bounds), "direction": direction,
                    "endpoint": panel, "baseline": baseline, "eligible": len(scores),
                    "gains": sorted(gains.items()), "marker_sites": nominated, "hits": hits,
                })
    return tables


def summarize_extensions(tables, truth=None):
    all_sites = []
    marker_successes = []
    arbitrary_trials = arbitrary_successes = predecessor_calls = paired_marker_calls = 0
    predecessor_trials = 0
    for row in tables:
        hits = row["hits"]
        if not hits:
            continue
        arbitrary_trials += row["eligible"]
        arbitrary_successes += len(row["gains"])
        for hit in hits:
            hit_location = (row["endpoint"], hit["index"])
            all_sites.append(hit_location)
            if hit["predecessor_gain"] is not None:
                predecessor_trials += 1
                predecessor_calls += hit["predecessor_gain"] > 0
                paired_marker_calls += hit["marker_gain"] > 0
            if hit["marker_gain"] and (truth is None or hit_location in truth):
                marker_successes.append((row["panels"], hit_location))
    enough_pairs = any(
        pair != other_pair and site != other_site
        for pair, site in marker_successes for other_pair, other_site in marker_successes
    )
    return {
        "marker_trials": len(all_sites),
        "unique_marker_sites": len(set(all_sites)),
        "marker_calls": len(marker_successes),
        "distinct_success_pairs": len({tuple(pair) for pair, _ in marker_successes}),
        "arbitrary_trials": arbitrary_trials,
        "arbitrary_calls": arbitrary_successes,
        "arbitrary_all_trials": sum(row["eligible"] for row in tables),
        "arbitrary_all_calls": sum(len(row["gains"]) for row in tables),
        "predecessor_trials": predecessor_trials,
        "predecessor_calls": predecessor_calls,
        "paired_marker_calls": paired_marker_calls,
        "two_distinct_pair_and_site": enough_pairs,
        "passes": bool(enough_pairs
                       and len(marker_successes) * arbitrary_trials > arbitrary_successes * len(all_sites)
                       and (not predecessor_trials or paired_marker_calls > predecessor_calls)),
    }


def score(bodies, rows, training, seed, truth=None):
    marker = training["marker"]
    pairs = set(map(tuple, training["pairs"]))
    contexts = enrichment(bodies, marker, pairs, seed) if marker is not None else None
    tables = halos(bodies, rows, marker, pairs)
    structure = summarize_extensions(tables, truth)
    immobile = not structure["marker_trials"] and (
        contexts is None or len(contexts["null_rate_support"]) <= 1
    )
    return {
        "enrichment": contexts,
        "extension": structure, "halos": tables,
        "extension_holdout_only": summarize_extensions(
            [row for row in tables if set(row["panels"]) <= set(HOLD)], truth
        ),
        "immobile": immobile,
        "call": bool(contexts and contexts["passes"] and structure["passes"]),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("eye", "overlap"))
    args = parser.parse_args()
    started = perf_counter()
    if args.stage == "eye":
        controls = json.loads((OUTPUT / "controls.json").read_text())
        assert controls["qualified"], "Run and qualify the synthetic triples first"
        bodies, rows = read_eyes()
        training = learn({panel: bodies[panel] for panel in TRAIN})
        result = score(bodies, rows[5:], training, EYE_NULL_SEED)
        inputs = {str(path.relative_to(ROOT)): digest(path) for path in (CSV_PATH, JSON_PATH, ATLAS)}
        write_receipt("eye.json", {"inputs": inputs, "training": training, **result})
        result = {key: value for key, value in result.items() if key != "halos"}
        if result["enrichment"]:
            result["enrichment"].pop("null_histogram")
        print(json.dumps({"training": {k: v for k, v in training.items() if k != "suffix_counts"},
                          **result, "seconds": perf_counter() - started}, indent=2))
    else:
        bodies, rows = read_eyes()
        tables = halos(bodies, rows, None, set(), PANELS)
        right = [row for row in tables if row["direction"] == "right"]
        raw_right_slots = sum(
            len(halo_indices(bodies[p], a, b, "right")) for _, bounds in rows for p, a, b in bounds
        )
        assert raw_right_slots == 288 and all(not row["gains"] for row in right)
        overlap = {"right_halos": len(right), "raw_slots": raw_right_slots,
                   "eligible_slots": sum(row["eligible"] for row in right), "gains": 0}
        write_receipt("overlap.json", overlap)
        print(json.dumps({**overlap, "seconds": perf_counter() - started}))


if __name__ == "__main__":
    main()
