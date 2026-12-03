"""Measure signature visibility with shared, displaced, and different Trifid weaves."""

import hashlib
import json
import random
import signal
from collections import Counter
from itertools import product
from time import perf_counter

import register as run
from scripts.work.W154.replay import candidate_list, geometry, within


CUBE = tuple(product(range(5), repeat=3))
SEEDS = range(2026120315500, 2026120315548)
ENCODINGS = {
    "different_periods": ((3, 5, 7), (0, 0, 0)),
    "same_period_displaced": ((3, 3, 3), (0, 0, 0)),
    "same_period_aligned": ((3, 3, 3), (0, 1, 1)),
}
POSITIVE_CORE = ((0, 1, 21), (0, 4, 21))
TITLE = "### Follow-up 1 — Isolate the effect of block alignment"
TRACTS = ((0, 1, 25), (0, 4, 22))


def phase_protocol(title):
    section = run.NOTE.read_text().split(f"{title}\n", 1)[1]
    section = section.split("\n## Results\n", 1)[0].split("\n### Follow-up ", 1)[0]
    return hashlib.sha256(section.strip().encode()).hexdigest()


def source_pair(seed, index):
    rng = random.Random(seed)
    bank = rng.sample(CUBE, 27)
    base = [[rng.choice(bank) for _ in range(26)] for _ in range(3)]
    two = [row.copy() for row in base]
    one = [row.copy() for row in base]
    absent = 2 - index % 2
    match = None
    for receiver, (a, b, width) in enumerate(TRACTS, 1):
        template = base[0][a:a + width]
        two[receiver][b:b + width] = template
        if receiver == absent:
            one[receiver][b:b + width], match = run.match_tract(template, bank, seed)
        else:
            one[receiver][b:b + width] = template
    assert match is not None
    return (("two", None, two, None), ("one", absent, one, match))


def shifted_weave(row, period, prefix):
    return run.prior.weave(row[:prefix], period) + run.prior.weave(row[prefix:], period)


def encode(source, periods, prefixes, seed):
    woven = [shifted_weave(row, period, prefix)
             for row, period, prefix in zip(source, periods, prefixes)]
    used = set().union(*map(set, woven))
    rng = random.Random(seed + 200000)
    chart = sorted(used) + rng.sample([cell for cell in CUBE if cell not in used], 83 - len(used))
    rng.shuffle(chart)
    codebook = {cell: label for label, cell in enumerate(chart)}
    assert len(codebook) == 83 and set(chart) <= set(CUBE)
    return [[codebook[cell] for cell in row] for row in woven], chart


def physical_wires(period, prefix):
    """From each ciphertext output/component to its source position/component."""
    block_starts = range(prefix, 26, period)
    bounds = [(0, prefix)] if prefix else []
    bounds.extend((start, min(26, start + period)) for start in block_starts)
    mapped = []
    for start, end in bounds:
        width = end - start
        for output in range(width):
            lanes = [divmod(3 * output + component, width) for component in range(3)]
            mapped.append(tuple((start + offset, axis) for axis, offset in lanes))
    return mapped


def literal_replay(ciphertext, chart, source, maps):
    for cipher_row, source_row, wires in zip(ciphertext, source, maps):
        assert len(wires) == len(cipher_row) == len(source_row) == 26
        for label, coordinates in zip(cipher_row, wires):
            assert chart[label] == tuple(source_row[pos][axis] for pos, axis in coordinates)


def symbolic_patterns(maps, absent):
    source_ids = [[(r, i) for i in range(26)] for r in range(3)]
    for receiver, (a, b, n) in enumerate(TRACTS, 1):
        if receiver != absent:
            source_ids[receiver][b:b + n] = source_ids[0][a:a + n]
    return [tuple(tuple((*source_ids[row][pos], axis) for pos, axis in output) for output in slots)
            for row, slots in enumerate(maps)]


def cross_aliases(symbolic):
    left = symbolic[0]
    return [tuple((i, j) for i, a in enumerate(left) for j, b in enumerate(right) if a == b)
            for right in symbolic[1:]]


def run_phase():
    windows = run.prior.windows()
    windows_replay = geometry()
    assert set(windows) == set(windows_replay)
    true_windows = [[window for window in windows if within(window, master)] for master in TRACTS]
    states = {name: {arm: Counter() for arm in ("two", "one")} for name in ENCODINGS}
    masks = {}
    records = []
    for index, seed in enumerate(SEEDS):
        for arm, absent, source, match in source_pair(seed, index):
            for name, (periods, prefixes) in ENCODINGS.items():
                rows, chart = encode(source, periods, prefixes, seed)
                anchor, *receivers = rows
                scan = [run.ranked(run.candidates(anchor, row, windows)) for row in receivers]
                maps = [physical_wires(period, prefix) for period, prefix in zip(periods, prefixes)]
                literal_replay(rows, chart, source, maps)
                aliases = cross_aliases(symbolic_patterns(maps, absent))
                mask_key = f"{name}/{absent}"
                masks.setdefault(mask_key, aliases)
                assert masks[mask_key] == aliases
                for n, (row, predicted, (a, b, width)) in enumerate(
                        zip(receivers, aliases, POSITIVE_CORE), 1):
                    assert all(anchor[i] == row[j] for i, j in predicted)
                    if n != absent and name == "same_period_aligned":
                        assert anchor[a:a + width] == row[b:b + width]
                        assert set((i, j) for i, j in zip(range(a, a + width), range(b, b + width))) <= set(predicted)
                by_receiver = []
                for n, (row, hits, true_geometry) in enumerate(zip(receivers, scan, true_windows), 1):
                    replay = candidate_list(anchor, row, windows_replay)
                    assert [(grade, tuple(window)) for grade, window in replay] == hits
                    selected = hits[0][1] if hits else None
                    record = {"row": n, "selected": selected, "eligible": len(hits), "correct": False}
                    if n != absent:
                        planted = list(run.candidates(anchor, row, true_geometry, min_types=0))
                        counts = Counter(min(grade, 2) for grade, _ in planted)
                        opportunity = any(grade >= 2 for grade, _ in planted)
                        correct = within(selected, TRACTS[n - 1])
                        record.update({"planted_pattern_matches": dict(counts), "correct": correct,
                                       "opportunity": opportunity,
                                       "total_planted_windows": len(true_geometry)})
                        counts_before_threshold = candidate_list(anchor, row, true_geometry, min_types=0)
                        assert set((grade, tuple(w)) for grade, w in counts_before_threshold) == set(planted)
                    by_receiver.append(record)

                tally = states[name][arm]
                tally["packets"] += 1
                tally["unmatched"] += bool(match and abs(match["target_pairs"] - match["actual_pairs"]) > 1)
                tally["both_selected"] += all(row["selected"] for row in by_receiver)
                tally["both_correct"] += all(row["correct"] for row in by_receiver)
                tally["both_opportunities"] += all(row.get("opportunity", False) for row in by_receiver)
                for row in by_receiver:
                    tally["selected_legs"] += row["selected"] is not None
                    if row["row"] == absent:
                        tally["noncopy_selected"] += row["selected"] is not None
                        continue
                    tally["genuine_legs"] += 1
                    extra = row["planted_pattern_matches"]
                    tally["zero_repeat_patterns"] += extra.get(0, 0)
                    tally["one_repeat_patterns"] += extra.get(1, 0)
                    tally["two_plus_repeat_patterns"] += extra.get(2, 0)
                    tally["no_matching_pattern"] += not extra
                    tally["too_few_types"] += bool(extra) and not row["opportunity"]
                    tally["rank_lost"] += row["opportunity"] and not row["correct"]
                    tally["correct_legs"] += row["correct"]
                records.append({"seed": seed, "arm": arm, "encoding": name, "absent": absent,
                                "receivers": by_receiver, "match": match})
    assert all(not tally["unmatched"] for arms in states.values() for tally in arms.values())
    return {"protocol_sha256": phase_protocol(TITLE), "script_sha256": run.digest(run.ROOT / "scripts/work/W154/phase.py"),
            "window_comparisons": len(records) * len(windows) * 2,
            "positions_reencoded": len(records) * 78, "phase_control_met": states["same_period_aligned"]["two"]["both_correct"] >= 12,
            "tallies": states, "symbolic_alias_positions": masks, "records": records}


def main():
    signal.alarm(300)
    started = perf_counter()
    report = run_phase()
    report["seconds"] = perf_counter() - started
    run.write(run.ROOT / "results/work/W154/phase.json", report)
    print(json.dumps({key: report[key] for key in ("phase_control_met", "tallies", "seconds")}, indent=2))


if __name__ == "__main__":
    main()
