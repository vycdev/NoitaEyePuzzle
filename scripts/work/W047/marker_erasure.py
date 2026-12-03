"""Screen a fixed editing marker across the registered Eye passage halos."""

import argparse
import hashlib
import json
import random
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
from statistics import median
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import load as load_corpus
from fa2101_glyphs import CSV_PATH, JSON_PATH, ORDER, published_sheet

ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
OUTPUT = ROOT / "results/work/W047/marker_erasure.json"
RULES = ("marker_only", "predecessor", "right_all", "successor")
HALO = 8
MIN_GAIN = 2
PACKETS = 199
LABEL_SEED = 47004701
PLACEMENT_SEED = 47004702


@dataclass(frozen=True)
class Passage:
    name: str
    pair: tuple
    starts: tuple
    ends: tuple
    core: tuple
    halos: tuple


def read_eyes():
    sheet = published_sheet()
    companion = load_corpus()
    assert tuple(sheet) == ORDER
    assert all(sheet[name] == companion[name]["values"] for name in ORDER)
    bodies = {name[0].upper() + name[-1]: tuple(series[1:]) for name, series in sheet.items()}
    assert sum(map(len, bodies.values())) == 1027
    labels = sorted({glyph for body in bodies.values() for glyph in body})
    assert len(labels) == 83
    pattern = r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\) \|"
    passages = []
    for name, left, a, b, right, c, d in re.findall(pattern, ATLAS.read_text(), re.M):
        starts = int(a), int(c)
        ends = int(b), int(d)
        pair = left, right
        core = tuple(bodies[body][start:end] for body, start, end in zip(pair, starts, ends))
        assert len(core[0]) == len(core[1]) == ends[0] - starts[0] == ends[1] - starts[1]
        halos = tuple(bodies[body][end:end + HALO] for body, end in zip(pair, ends))
        passages.append(Passage(name, pair, starts, ends, core, halos))
    assert [row.name for row in passages] == [f"P{i:02}" for i in range(1, 19)]
    return passages, labels


def mapped_prefix(forward, left, right):
    for index, (source, target) in enumerate(zip(left, right)):
        if forward.get(source) != target:
            return index
    return min(len(left), len(right))


def replay_prefix(row, side=None, indices=()):
    """Rebuild the prefix from the original indexed cells and core edge set."""
    edges = set(zip(*row.core))
    retained = [
        [(row.ends[endpoint] + index, glyph) for index, glyph in enumerate(halo)
         if endpoint != side or index not in indices]
        for endpoint, halo in enumerate(row.halos)
    ]
    prefix = []
    for left, right in zip(*retained):
        if (left[1], right[1]) not in edges:
            break
        prefix.append((left, right))
    return prefix


def mask_tables(row):
    forward = dict(zip(*row.core))
    backward = dict(zip(*reversed(row.core)))
    assert len(forward) == len(backward) == len(set(zip(*row.core)))
    baseline = mapped_prefix(forward, *row.halos)
    assert baseline == len(replay_prefix(row))
    buckets = {}
    gains = {}
    for side, halo in enumerate(row.halos):
        for size in (1, 2):
            masks = tuple(combinations(range(len(halo)), size))
            buckets[side, size] = masks
            for mask in masks:
                halos = list(row.halos)
                halos[side] = [glyph for index, glyph in enumerate(halo) if index not in mask]
                score = mapped_prefix(forward, *halos)
                assert score == len(replay_prefix(row, side, mask))
                gain = score - baseline
                gains[side, mask] = gain if gain >= MIN_GAIN else 0
    return baseline, buckets, gains


def marker_masks(halos, marker, rule):
    options = []
    for side, halo in enumerate(halos):
        positions = [index for index, glyph in enumerate(halo) if glyph == marker]
        if rule == "right_all":
            if side == 1 and 1 <= len(positions) <= 2:
                options.append((side, tuple(positions)))
            continue
        for index in positions:
            if rule == "marker_only":
                options.append((side, (index,)))
            elif rule == "predecessor" and index > 0:
                options.append((side, (index - 1, index)))
            elif rule == "successor" and index + 1 < len(halo):
                options.append((side, (index, index + 1)))
    return options


def split_scores(labels, rows, tables):
    scores = {}
    for label in labels:
        for rule in RULES:
            row_options = [marker_masks(row.halos, label, rule) for row in rows]
            row_gains = [
                max((table[2][mask] for mask in options), default=0)
                for table, options in zip(tables, row_options)
            ]
            scores[label, rule] = sum(row_gains), row_gains, row_options
    return scores


def arbitrary_control(tables, option_sets, rng):
    groups = []
    for (_, buckets, gains), options in zip(tables, option_sets):
        counts = Counter((side, len(mask)) for side, mask in options)
        row_groups = []
        for (side, size), count in sorted(counts.items()):
            row_groups.append((tuple(gains[side, mask] for mask in buckets[side, size]), count))
        groups.append(row_groups)
    totals = [
        sum(max((score for bucket, count in row for score in rng.sample(bucket, count)), default=0)
            for row in groups)
        for _ in range(PACKETS)
    ]
    ceilings = {
        str(size): sum(max((gain for (_, mask), gain in gains.items() if len(mask) == size),
                           default=0) for _, _, gains in tables)
        for size in (1, 2)
    }
    return {"totals": totals, "median": median(totals), "exhaustive_ceilings": ceilings}


def split_receipt(rows, tables, scores, selected, rng):
    total, selected_gains, option_sets = scores[selected]
    all_positive = {}
    breakdown = {}
    for rule in RULES:
        settings = {label: row for (label, name), row in scores.items() if name == rule}
        positive = {label: row[0] for label, row in settings.items() if row[0]}
        breakdown[rule] = {
            "legal_placement_trials": sum(len(options) for _, _, option_sets in settings.values()
                                          for options in option_sets),
            "positive_settings": len(positive),
            "positive_setting_rows": sum(sum(gain > 0 for gain in row[1])
                                         for row in settings.values()),
            "maximum_total": max(positive.values(), default=0),
        }
        all_positive[rule] = positive
    witnesses = []
    for row, (_, _, gain_table), options, gain in zip(rows, tables, option_sets, selected_gains):
        if not gain:
            continue
        side, mask = min(option for option in options if gain_table[option] == gain)
        witnesses.append({
            "passage": row.name,
            "body_pair": row.pair,
            "deleted_body": row.pair[side],
            "deleted_body_indices": [row.ends[side] + index for index in mask],
            "deleted_glyphs": [row.halos[side][index] for index in mask],
            "mapped_pairs": replay_prefix(row, side, mask),
            "gain": gain,
        })
    return {
        "selected_total": total,
        "selected_body_pairs": sorted({tuple(sorted(row.pair)) for row, gain
                                       in zip(rows, selected_gains) if gain}),
        "selected_legal_placements_by_row": [len(options) for options in option_sets],
        "selected_witnesses": witnesses,
        "menu_breakdown": breakdown,
        "positive_setting_totals": all_positive,
        "arbitrary": arbitrary_control(tables, option_sets, rng),
    }


def evaluate(rows, labels):
    training, later = rows[:5], rows[5:]
    assert len(later) == 13
    assert not {body for row in training for body in row.pair} & {
        body for row in later for body in row.pair
    }
    train_tables = [mask_tables(row) for row in training]
    later_tables = [mask_tables(row) for row in later]
    train_scores = split_scores(labels, training, train_tables)
    later_scores = split_scores(labels, later, later_tables)
    selected = min(train_scores, key=lambda setting: (-train_scores[setting][0], setting))
    marker, rule = selected
    rng = random.Random(LABEL_SEED)
    null_markers = [rng.sample(labels, len(labels))[labels.index(marker)] for _ in range(PACKETS)]
    null_totals = [later_scores[label, rule][0] for label in null_markers]
    observed = later_scores[selected][0]
    upper = sum(total >= observed for total in null_totals)
    placement_rng = random.Random(PLACEMENT_SEED)
    training_receipt = split_receipt(training, train_tables, train_scores, selected, placement_rng)
    later_receipt = split_receipt(later, later_tables, later_scores, selected, placement_rng)
    p_value = (1 + upper) / (1 + PACKETS)
    if (train_scores[selected][0] > 0 and len(later_receipt["selected_body_pairs"]) >= 2
            and observed > later_receipt["arbitrary"]["median"] and p_value <= 0.05):
        verdict = "SIGNAL"
    elif not any(total for total, _, _ in later_scores.values()):
        verdict = "NOTHING"
    else:
        verdict = "UNCLEAR"
    return {
        "verdict": verdict,
        "selected_marker": marker,
        "selected_rule": rule,
        "training": training_receipt,
        "later": later_receipt,
        "identity_null": {
            "markers": null_markers,
            "totals": null_totals,
            "greater_or_equal": upper,
            "inclusive_p": p_value,
            "exact_label_tail_count": sum(later_scores[label, rule][0] >= observed for label in labels),
        },
        "unedited_prefix_scores": [table[0] for table in train_tables + later_tables],
        "arbitrary_masks_replayed": sum(len(gains) for _, _, gains in train_tables + later_tables),
    }


def planted_rows(rule):
    marker = 82
    rows = []
    for index in range(18):
        source = (0, 1, 2, 3, 4, 5, 0)
        forward = {glyph: 20 + (glyph + index) % 8 for glyph in range(6)}
        if rule == "marker_only":
            forward[1] = marker  # The second occurrence is an ordinary mapped label.
        left = (0, 1, 2, 3, 4, 5, 0, 1)
        right = tuple(forward[glyph] for glyph in left)
        junk = 60 + index
        if rule == "marker_only":
            right = (marker, *right)[:HALO]
        elif rule == "predecessor":
            right = (junk, marker, *right)[:HALO]
        elif rule == "right_all":
            right = (marker, *right[:2], marker, *right[2:])[:HALO]
        else:
            right = (marker, junk, *right)[:HALO]
        assert all(a != b for a, b in zip(right, right[1:]))
        rows.append(Passage(
            f"P{index + 1:02}", (f"L{index}", f"R{index}"), (0, 0),
            (len(source), len(source)), (source, tuple(forward[glyph] for glyph in source)),
            (left, right),
        ))
    return rows


def controls():
    results = {}
    for rule in RULES:
        result = evaluate(planted_rows(rule), list(range(83)))
        assert (result["selected_marker"], result["selected_rule"]) == (82, rule), result
        expected = 7 if rule == "marker_only" else 6
        assert result["training"]["selected_total"] == expected * 5
        assert result["later"]["selected_total"] == expected * 13
        assert result["verdict"] == "SIGNAL"
        results[rule] = {
            "marker": result["selected_marker"],
            "training_total": result["training"]["selected_total"],
            "later_total": result["later"]["selected_total"],
            "later_body_pairs": len(result["later"]["selected_body_pairs"]),
            "arbitrary_median": result["later"]["arbitrary"]["median"],
            "identity_p": result["identity_null"]["inclusive_p"],
        }
    assert marker_masks(((82, 0), (1, 82)), 82, "right_all") == [(1, (1,))]
    assert marker_masks(((82, 0), (1, 82)), 82, "predecessor") == [(1, (0, 1))]
    assert marker_masks(((82, 0), (1, 82)), 82, "successor") == [(0, (0, 1))]
    assert marker_masks(((82, 0), (82, 1, 82, 2, 82)), 82, "right_all") == []
    assert marker_masks(((0, 82), (82, 1, 82)), 82, "right_all") == [(1, (0, 2))]
    row = Passage("control", ("A", "B"), (0, 0), (2, 2), ((0, 1), (10, 11)),
                  ((0, 1, 2, 0), (10, 11, 12, 10)))
    baseline, _, gains = mask_tables(row)
    assert baseline == 2 and max(gains.values()) == 0
    assert replay_prefix(row) == [((2, 0), (2, 10)), ((3, 1), (3, 11))]
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--controls-only", action="store_true")
    args = parser.parse_args()
    start = perf_counter()
    plants = controls()
    control_seconds = perf_counter() - start
    if args.controls_only:
        print(json.dumps(plants, indent=2))
        return
    rows, labels = read_eyes()
    eye = evaluate(rows, labels)
    receipt = {
        "settings": {
            "rules": RULES, "halo": HALO, "minimum_gain": MIN_GAIN, "labels": labels,
            "label_null_packets": PACKETS, "placement_null_packets": PACKETS,
            "label_seed": LABEL_SEED, "placement_seed": PLACEMENT_SEED,
            "inputs_sha256": {
                str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                for path in (CSV_PATH, JSON_PATH, ATLAS)
            },
        },
        "controls": plants,
        "eye": eye,
        "passages": [dict(row.__dict__, core_map=sorted(set(zip(*row.core)))) for row in rows],
        "seconds": {"controls": control_seconds, "total": perf_counter() - start},
    }
    OUTPUT.write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({
        "verdict": eye["verdict"],
        "selection": [eye["selected_marker"], eye["selected_rule"]],
        "training_total": eye["training"]["selected_total"],
        "later_total": eye["later"]["selected_total"],
        "inclusive_p": eye["identity_null"]["inclusive_p"],
        "receipt": str(OUTPUT.relative_to(ROOT)),
    }))


if __name__ == "__main__":
    main()
