"""Remove both coordinate restrictions from the anonymous recipient template."""

import argparse
from collections import Counter, defaultdict
from itertools import product
import json
from random import Random
from time import perf_counter

import recipient
import replay
import screen


def consistent(glyphs, text):
    chart = {}
    evidence = list(zip(glyphs, text))
    result = screen.bind(glyphs, text, chart)
    assert result == (len(set(evidence)) == len({g for g, _ in evidence}))
    return result


def relaxed_bound(panel):
    wire = panel.glyphs
    head_n = recipient.HEAD_N
    suffix_n = recipient.SUFFIX_N
    head_candidates = set()
    suffix_candidates = set()
    for start in range(2, len(wire) - head_n + 1):
        if consistent(wire[start : start + head_n], recipient.PREFIX):
            head_candidates.add(start)
    for start in range(2, len(wire) - suffix_n + 1):
        if consistent(wire[start : start + suffix_n], recipient.SUFFIX):
            suffix_candidates.add(start)
    all_pairs = {(head, suffix) for head in range(2, len(wire) - head_n + 1)
                 for suffix in range(head + head_n, len(wire) - suffix_n + 1)}
    expected_n = max(0, len(wire) - head_n - suffix_n - 1)
    assert len(all_pairs) == expected_n * (expected_n + 1) // 2
    survivors = set()
    for head, suffix in all_pairs:
        glyphs = wire[head : head + head_n] + wire[suffix : suffix + suffix_n]
        checked = consistent(glyphs, recipient.PREFIX + recipient.SUFFIX)
        if checked:
            survivors.add((head, suffix))
    local_pairs = all_pairs & set(product(head_candidates, suffix_candidates))
    assert survivors <= local_pairs
    return {"head_windows": len(wire) - head_n - 1, "suffix_windows": len(wire) - suffix_n - 1,
            "exact_heads": sorted(head_candidates), "exact_suffixes": sorted(suffix_candidates),
            "ordered_pairs": len(all_pairs), "compatible_separate": len(local_pairs),
            "common_chart_pairs": sorted(survivors)}


def further_screen(panel, index, pairs):
    outcomes = []
    for head, suffix in pairs:
        max_length = (suffix - head - recipient.HEAD_N - recipient.OPEN_N) // 2
        for length in range(1, max_length + 1):
            tail = suffix - length - recipient.OPEN_N
            row = recipient.Placement(index, -1, length, head, tail, suffix + recipient.SUFFIX_N)
            outcome = recipient.classify(panel.glyphs, row)
            outcomes.append((row, outcome))
    return outcomes


def shifted_anchors(packet, case, rng):
    selected = []
    length = 6 + case % len(recipient.LENGTHS)
    for panel_index in (case % 9, (case + 1 + case // 9) % 9):
        panel = packet[panel_index]
        placements = []
        for head in range(3, len(panel.glyphs)):
            if head == panel.pair_starts[1]:
                continue
            head_end = head + recipient.HEAD_N + length
            for end in range(head_end + recipient.OPEN_N + length + recipient.SUFFIX_N, len(panel.glyphs)):
                if end == panel.pair_starts[-1]:
                    continue
                tail = end - recipient.OPEN_N - length - recipient.SUFFIX_N
                placements.append(recipient.Placement(panel_index, -1, length, head, tail, end))
        selected.append(rng.choice(placements))
    return selected


def synthetic_controls(eye, palette, physical):
    cases = []
    for case in range(24):
        rng = Random(405026600 + case)
        declarations = shifted_anchors(eye, case, rng)
        base, mate, declared, chart, names = recipient.make_plant_pair(eye, palette, declarations, rng)
        stats = defaultdict(list)
        for packet, switched in ((base, False), (mate, True)):
            recipient.audit_synthetic(packet, physical, declared, chart, names, switched)
            for row in declared:
                panel = packet[row.panel]
                bound = relaxed_bound(panel)
                assert (row.head, row.suffix) in bound["common_chart_pairs"]
                outcomes = dict(further_screen(panel, row.panel, bound["common_chart_pairs"]))
                condition = outcomes[row][0]
                assert condition == ("free_only" if switched else "shared")
                stats["mate" if switched else "positive"].append(condition)
        cases.append({"case": case, "checks": dict(stats),
                      "spans": [[screen.NAMES[row.panel], row.head, row.tail, row.end, row.length] for row in declared]})
    return cases


def main(utc):
    started = perf_counter()
    eye, records = screen.load_csv()
    physical = replay.audit_carriers(records, eye)
    palette = sorted({g for panel in eye for g in panel.glyphs})
    controls = synthetic_controls(eye, palette, physical)
    real = {}
    for index, (name, panel) in enumerate(zip(screen.NAMES, eye)):
        bound = relaxed_bound(panel)
        outcomes = further_screen(panel, index, bound["common_chart_pairs"])
        bound["template_census"] = dict(Counter(outcome[0] for _, outcome in outcomes))
        bound["template_hits"] = [{"raw_head": row.head, "raw_tail": row.tail, "raw_end": row.end,
                                   "length": row.length, "outcome": outcome[0], "direct_forecasts": len(outcome[1])}
                                  for row, outcome in outcomes if outcome[0] in ("shared", "free_only")]
        real[name] = bound
    receipt = {"utc": utc, "eye": real, "synthetic_controls": controls, "runtime_seconds": perf_counter() - started}
    output = screen.ROOT / "results/work/W404/recipient_offsets.json"
    output.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print({"pairs": sum(row["ordered_pairs"] for row in real.values()),
           "both_cues_fit_separately": sum(row["compatible_separate"] for row in real.values()),
           "both_cues_fit_jointly": sum(len(row["common_chart_pairs"]) for row in real.values()),
           "templates": sum(sum(row["template_census"].values()) for row in real.values()),
           "controls": len(controls), "runtime": receipt["runtime_seconds"]})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="UTC timestamp from date -u")
    main(parser.parse_args().utc)
