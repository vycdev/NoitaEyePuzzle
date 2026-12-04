"""Rebuild physical rows and independently score the registered draws."""

import csv
import hashlib
import itertools
import json
import random
import subprocess
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
TRIGRAMS = ROOT / "data/derived/trigrams.csv"
MESSAGES = ROOT / "data/derived/messages.json"
OUT = ROOT / "results/work/W309"
ORDER = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LEARN = frozenset(("E1", "W1", "E2", "E3", "E4"))
TEST = frozenset(ORDER) - LEARN


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def plain(value):
    return json.loads(json.dumps(value))


def hash_json(value):
    return hashlib.sha256(json.dumps(value, separators=(",", ":"), sort_keys=True).encode()).hexdigest()


def reconstruct():
    archive = json.loads(MESSAGES.read_text())["messages"]
    flat = {}
    native = {}
    raw_rows = {}
    all_expected_csv = []
    pupils = 0
    for panel in ORDER:
        name = ("east" if panel[0] == "E" else "west") + panel[1]
        source = archive[name]
        rows = source["rows"]
        assert rows == [list(map(int, row)) for row in source["rendered_stream"].removesuffix("5").split("5")]
        bins = defaultdict(dict)
        for row, line in enumerate(rows):
            for column, pupil in enumerate(line):
                block, column_within = divmod(column, 3)
                # A pupil determines its own triangle and its place in that triangle.
                if row % 2:
                    kind, digit = (0, 2) if column_within == 0 else (1, 2 - column_within)
                else:
                    kind, digit = (0, column_within) if column_within < 2 else (1, 2)
                place = bins[row // 2, block, kind]
                assert digit not in place
                place[digit] = (pupil, [row, column])
                pupils += 1
        raw_rows[panel] = []
        derived = []
        native[panel] = []
        for index, key in enumerate(sorted(bins)):
            row, _, kind = key
            assert set(bins[key]) == {0, 1, 2}
            digits, places = zip(*(bins[key][digit] for digit in range(3)))
            orientation = ("up", "down")[kind]
            literal = "".join(str(digit) for digit in digits)
            value = int(literal, 5)
            derived.append(value)
            raw_rows[panel].append(row)
            all_expected_csv.append((name, index, row, orientation, literal, value))
            assert source["trigrams"][index] == {
                "index": index, "row_pair": row, "type": orientation,
                "coordinates": list(places), "digits": list(digits), "value": value,
            }
            if index:
                native[panel].append((index - 1, row, orientation))
        assert source["values"] == derived and derived[1] == 66
        flat[panel] = tuple(derived[1:])
    observed = []
    with TRIGRAMS.open(newline="") as stream:
        for record in csv.DictReader(stream):
            observed.append((
                record["message"], int(record["index"]), int(record["row_pair"]),
                record["type"], record["digits_base5"], int(record["value"]),
            ))
    assert observed == all_expected_csv
    return flat, native, {"raw_trigrams": len(observed), "physical_pupils": pupils, "rows": raw_rows}


def catalogue():
    mask_ranges = {panel: [] for panel in ORDER}
    count = 0
    for line in ATLAS.read_text().splitlines():
        if not line.startswith("| P") or " / " not in line.split("|")[2]:
            continue
        passage, ranges = [cell.strip() for cell in line.split("|")[1:3]]
        if not passage[1:].isdigit():
            continue
        count += 1
        for address in ranges.split(" / "):
            name, half_open = address.split(" ")
            a, b = map(int, half_open[1:-1].split(","))
            mask_ranges[name].append((a, b))
    assert count == 18
    return mask_ranges


def covered_at(cell, ranges, opening, atlas):
    return (opening and cell < 24) or (atlas and any(a <= cell < b for a, b in ranges))


def physical_points(native, ranges, offset=(0, 0), opening=True, atlas=True):
    points = {}
    profile = {}
    for panel in ORDER:
        by_row = defaultdict(list)
        for idx, row, _ in native[panel]:
            by_row[row].append(idx)
        active = []
        entries = []
        for row, cells in by_row.items():
            first, last = offset
            span = cells[first:len(cells) - last] if first + last + 8 <= len(cells) else []
            valid = (
                len(span) >= 8 and (row > 0 or first > 0)
                and all(not covered_at(idx, ranges[panel], opening, atlas) for idx in span[:2] + span[-2:])
                and sum(not covered_at(idx, ranges[panel], opening, atlas) for idx in span) >= 8
            )
            if valid:
                active.append((row, span[0], span[-2]))
            if offset == (0, 0):
                ends = cells[:2] + cells[-2:]
                entries.append({
                    "row": row, "body": (cells[0], cells[-1] + 1), "eligible": valid,
                    "masked": sum(covered_at(idx, ranges[panel], opening, atlas) for idx in cells),
                    "masked_ends": sorted({idx for idx in ends if covered_at(idx, ranges[panel], opening, atlas)})
                    if len(cells) >= 4 else None,
                })
        points[panel] = active
        profile[panel] = entries
    return points, profile


def blocks(values, points):
    return tuple((tuple(values[head:head + 2]), tuple(values[tail:tail + 2])) for _, head, tail in points)


def score(literals, learn=LEARN, held=TEST, oracle=False):
    chronological = [pair for panel in ORDER if panel in learn for pair in literals[panel]]
    candidates = []
    partner_sets = defaultdict(set)
    end_list = []
    for initial, final in chronological:
        partner_sets[final].add(initial)
        end_list.append(final)
    for final in dict.fromkeys(end_list):
        if len(partner_sets[final]) > 1:
            candidates.append(final)
    candidates.sort(key=end_list.count, reverse=True)  # Stable on earliest appearance.
    offered = candidates if oracle else candidates[:4]
    forward_rows, reverse_rows = [], []
    for panel in ORDER:
        if panel not in held:
            continue
        for a, b in literals[panel]:
            if b in offered and a not in partner_sets[b]:
                forward_rows.append((b, a))
            if a in offered and b not in partner_sets[a]:
                reverse_rows.append((a, b))
    forward = sorted(set(forward_rows))
    reverse = sorted(set(reverse_rows))
    return {
        "F": len(forward), "R": len(reverse), "D": len(forward) - len(reverse),
        "T": len({ending for ending, _ in forward}),
        "forward_rows": len(forward_rows), "reverse_rows": len(reverse_rows),
        "forward": forward, "reverse": reverse, "training_qualified": len(candidates),
        "selected": [(g, end_list.count(g), sorted(partner_sets[g])) for g in offered],
    }


def all_clear(values):
    return all(values[i - 1] != values[i] for i in range(1, len(values)))


def valid_directions(values, sites):
    legal = []
    for assignment in itertools.product((0, 1), repeat=len(sites)):
        changed = list(values)
        code = 0
        for bit, (swap, (_, head, tail)) in enumerate(zip(assignment, sites)):
            if swap:
                code |= 1 << bit
                changed[head:head + 2], changed[tail:tail + 2] = values[tail:tail + 2], values[head:head + 2]
        if all_clear(changed):
            legal.append((code, blocks(changed, sites)))
    return sorted(legal)


def valid_margins(values, sites):
    endings = [values[tail:tail + 2] for _, _, tail in sites]
    legal = {}
    for indices in itertools.permutations(range(len(sites))):
        changed = list(values)
        ordered = tuple(tuple(endings[i]) for i in indices)
        for (_, _, tail), group in zip(sites, ordered):
            changed[tail:tail + 2] = group
        if all_clear(changed):
            legal[ordered] = blocks(changed, sites)
    return sorted(legal.items())


def replay(flat, points, record, fixed=False, exhaustive=False):
    literals = {p: blocks(flat[p], points[p]) for p in ORDER}
    known = score(literals)
    assert record["observed"] == plain(known)
    distributions = {}
    for p in ORDER:
        if fixed and p in LEARN:
            distributions[p] = [(0, literals[p])]
        elif fixed:
            distributions[p] = valid_margins(flat[p], points[p])
        else:
            distributions[p] = valid_directions(flat[p], points[p])
    assert record["legal_per_panel"] == {p: len(distributions[p]) for p in ORDER}
    rng = random.Random(record["seed"])
    traces = []
    for _ in range(399):
        draw = [batch[rng.randrange(len(batch))] for batch in distributions.values()]
        choice, shown = zip(*draw)
        result = score(dict(zip(ORDER, shown)))
        traces.append((choice, result["D"], result["T"], result["training_qualified"]))
    assert record["null_trace_sha256"] == hash_json(traces)
    for metric, ix in (("null_D", 1), ("null_T", 2), ("null_candidates", 3)):
        assert record[metric] == plain(Counter(row[ix] for row in traces))
    assert record["p_numerator"] == 1 + sum(row[1] >= known["D"] for row in traces)
    support = [len(points[p]) for p in ORDER if p in TEST]
    matched_call = sum(support) >= 12 and sum(bool(s) for s in support) >= 3 and known["T"] >= 3
    assert record["call"] == (matched_call and known["D"] > 0 and record["p_numerator"] <= 20)
    if exhaustive:
        counts = Counter()
        for setting in itertools.product(*distributions.values()):
            result = score({p: item[1] for p, item in zip(ORDER, setting)})
            counts[(result["D"], result["T"], result["training_qualified"])] += 1
        return counts
    return {}


def verify_opportunities(flat, native, ranges, receipt):
    for setting in receipt["placements"]:
        mask = setting["mask"]
        cuts, _ = physical_points(native, ranges, tuple(setting["inward"]), mask in ("both", "opening"), mask in ("both", "atlas"))
        found = {p: [row for row, _, _ in cuts[p]] for p in ORDER}
        assert found == setting["eligible_rows"]
        literals = {p: blocks(flat[p], cuts[p]) for p in ORDER}
        recorded = setting["opportunity"]
        known = score(literals, oracle=True)
        repeated = Counter(final for p in LEARN for _, final in literals[p])
        assert recorded["training_repeated"] == sum(n >= 2 for n in repeated.values())
        assert (recorded["forward_ending_ceiling"], recorded["training_qualified"]) == (known["T"], len(known["selected"]))
        assert recorded["forward_witness_groups"] == plain(known["forward"])
        witnesses = []
        for p in ORDER:
            if p not in TEST:
                continue
            for site, (a, b) in zip(cuts[p], literals[p]):
                if (b, a) in known["forward"]:
                    witnesses.append((p, *site))
        assert setting["witness_sites"] == plain(witnesses)
    cuts, _ = physical_points(native, ranges, opening=False, atlas=False)
    literals = {p: blocks(flat[p], cuts[p]) for p in ORDER}
    assert [entry["held_panels"] for entry in receipt["unmasked_native_splits"]] == [
        list(group) for group in itertools.combinations(ORDER, 4)
    ]
    for entry in receipt["unmasked_native_splits"]:
        hold = frozenset(entry["held_panels"])
        known = score(literals, frozenset(ORDER) - hold, hold, oracle=True)
        recorded = entry["opportunity"]
        assert (recorded["forward_ending_ceiling"], recorded["training_qualified"]) == (known["T"], len(known["selected"]))
        assert recorded["forward_witness_groups"] == plain(known["forward"])


def verify_plants(native, ranges, receipt):
    # The generator is shared to reconstruct the input packets from their seeds.
    # All eligibility, group counts, swaps, tails and calls below use this replayer.
    from plants import build_packets
    from screen import Row

    shape = {}
    for panel in ORDER:
        by_row = itertools.groupby(native[panel], key=lambda entry: entry[1])
        shape[panel] = []
        for row, group in by_row:
            cells = list(group)
            shape[panel].append(Row(panel, row, cells[0][0], (0,) * len(cells)))
    total = Counter()
    for profile, record in receipt["profiles"].items():
        masked = profile == "masked"
        masks = {
            p: {i for i, _, _ in native[p] if covered_at(i, ranges[p], masked, masked)}
            for p in ORDER
        }
        points, _ = physical_points(native, ranges, opening=masked, atlas=masked)
        for case in record["records"]:
            positive, negative, design = build_packets(shape, masks, case["plant_seed"])
            assert plain(design) == case["design"]
            for panel in ORDER:
                assert [len(row.cells) for row in positive[panel]] == [len(row.cells) for row in negative[panel]]
                assert [len(row.cells) for row in positive[panel]] == [len(row.cells) for row in shape[panel]]
                pa = tuple(value for row in positive[panel] for value in row.cells)
                na = tuple(value for row in negative[panel] for value in row.cells)
                assert all_clear(pa) and all_clear(na) and Counter(pa) == Counter(na)
                a, b = blocks(pa, points[panel]), blocks(na, points[panel])
                assert Counter(head for head, _ in a) == Counter(head for head, _ in b)
                assert Counter(tail for _, tail in a) == Counter(tail for _, tail in b)
            for name, packet in (("positive", positive), ("negative", negative)):
                flat = {p: tuple(value for row in packet[p] for value in row.cells) for p in ORDER}
                replay(flat, points, case[name]["primary"])
                total["direction_traces"] += 1
                if "fixed_margins" in case[name]:
                    replay(flat, points, case[name]["fixed_margins"], fixed=True)
                    total["marginal_traces"] += 1
                if name == "positive" and "atomic_alias" in case:
                    # Independent first-use dictionary rather than lexicographic compilation.
                    values = list(dict.fromkeys(row.cells for p in ORDER for row in packet[p]))
                    token_stream = {p: [values.index(row.cells) for row in packet[p]] for p in ORDER}
                    emitted = {p: tuple(x for token in token_stream[p] for x in values[token]) for p in ORDER}
                    assert emitted == flat
                    assert len(values) == case["atomic_alias"]["dictionary_size"]
                    total["atomic_aliases"] += 1
    return dict(total)


def main():
    start, tick = utc(), time.perf_counter()
    eye = json.loads((OUT / "eye.json").read_text())
    controls = json.loads((OUT / "controls.json").read_text())
    opportunity = json.loads((OUT / "opportunity.json").read_text())
    flat, native, corpus = reconstruct()
    ranges = catalogue()
    points, profile = physical_points(native, ranges)
    assert eye["footprint"] == plain(profile)
    for p in ORDER:
        found = [(e["row"], e["head_cell"], e["tail_cell"]) for e in eye["eligible_endpoints"][p]]
        assert found == points[p]
        assert [e["groups"] for e in eye["eligible_endpoints"][p]] == plain(blocks(flat[p], points[p]))
    exact = replay(flat, points, eye["primary"], exhaustive=True)
    exact_fixed = replay(flat, points, eye["fixed_margins"], fixed=True, exhaustive=True)
    verify_opportunities(flat, native, ranges, opportunity)
    plant_counts = verify_plants(native, ranges, controls)
    result = {
        "start_utc": start, "end_utc": utc(), "wall_seconds": time.perf_counter() - tick,
        "message_json_sha256": hashlib.sha256(MESSAGES.read_bytes()).hexdigest(),
        "raw_trigrams": corpus["raw_trigrams"], "physical_pupils": corpus["physical_pupils"],
        "physical_pairs": sum(len(set(r)) for r in corpus["rows"].values()),
        "canonical_cells": sum(map(len, flat.values())),
        "exact_eye_null": [(key, count) for key, count in sorted(exact.items())],
        "exact_eye_fixed_margin_null": [(key, count) for key, count in sorted(exact_fixed.items())],
        "placement_replays": 19, "split_replays": 126, "plant_replays": plant_counts,
    }
    (OUT / "replay.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
