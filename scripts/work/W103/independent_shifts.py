"""Census and verify a common copy geometry with independent rival shifts."""

import argparse
import hashlib
import json
import signal
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from pathlib import Path
from time import perf_counter

import registration as reg
from registration_replay import (coordinate_edges, has_direct, reproduce_plant, symbolic_words,
                                 wire_by_source_slot)
from scripts.work.W103.replay import certify_added, graph, replay_stages
from hidden_trifid import Closure


START = 2026120310600
PERMUTED = tuple(p for p, _ in reg.MENU[:5])
SHIFTS = range(1, 12)
MENU = tuple((periods, (0, 0), (i, i)) for i, periods in enumerate(PERMUTED))
MENU += tuple((reg.PERIODS, (a, b), (a + 4, b + 4)) for a, b in product(SHIFTS, repeat=2))
TITLE = "### Follow-up 4 — Try independent rival shifts at shared boundaries\n"
RECEIPT = reg.ROOT / "results/work/W103/independent_shifts.json"


@lru_cache(maxsize=None)
def expanded(menu_a, menu_b):
    coupled = [i for i in range(5) if menu_a & menu_b & (1 << i)]
    first = [shift for shift in SHIFTS if menu_a & (1 << (shift + 4))]
    second = [shift for shift in SHIFTS if menu_b & (1 << (shift + 4))]
    coupled.extend(5 + (a - 1) * len(SHIFTS) + b - 1 for a, b in product(first, second))
    return coupled


def rank_geometry(pair, indexes, alias_clean):
    starts = [set(range(start, start + width)) for start, _, width in pair]
    return (-len(alias_clean), -len(indexes), sum(map(len, starts)), -len(starts[0] | starts[1]),
            *pair[0], *pair[1])


def report_census(windows, histogram, contenders):
    return {"per_window": len(windows), "geometry_pairs": len(windows) ** 2,
            "rival_checks": len(windows) ** 2 * len(MENU), "menu_size": len(MENU),
            "position_clean_histogram": sorted(histogram.items()),
            "selected": min(contenders, key=lambda x: x["rank"], default=None)}


def screen_census():
    windows = reg.windows()
    a, b = reg.base_masks(windows)
    histogram = Counter()
    contenders = []
    for pair in product(windows, repeat=2):
        x, y = pair
        indexes = expanded(a[x][0], b[y][0])
        histogram[len(indexes)] += 1
        if len(indexes) < 2:
            continue
        aliases = reg.true_aliases(pair)
        clean = [i for i in indexes if not reg.direct_pairs(
            a[x][1][MENU[i][2][0]] + b[y][1][MENU[i][2][1]], aliases)]
        contenders.append({"windows": pair, "index_clean": indexes, "symbolic_clean": clean,
                           "rank": rank_geometry(pair, indexes, clean)})
    return report_census(windows, histogram, contenders)


def replay_census():
    windows = sorted((a, b, w) for w in range(12, 24)
                     for a, b in product(range(min(12, reg.SIZE + 1 - w)), repeat=2))
    rows = [list(range(r * reg.SIZE, (r + 1) * reg.SIZE)) for r in range(3)]
    wires = [[wire_by_source_slot(row, period) for row, period in zip(rows, periods)]
             for periods, _ in reg.MENU]
    classes = [defaultdict(list), defaultdict(list)]
    details = {}
    for right, window in product((1, 2), windows):
        indexes = []
        for i, (_, shift) in enumerate(reg.MENU):
            edges = coordinate_edges(wires[i], window, right, shift)
            parallel = [(a, b, 1 << u) for (a, u), (b, v) in edges if u == v]
            if not has_direct(parallel):
                indexes.append(i)
                details[right, window, i] = parallel
        classes[right - 1][frozenset(indexes)].append(window)
    histogram = Counter()
    contenders = []
    for (a, left), (b, right) in product(classes[0].items(), classes[1].items()):
        candidates = [i for i, (_, _, (x, y)) in enumerate(MENU) if x in a and y in b]
        histogram[len(candidates)] += len(left) * len(right)
        if len(candidates) < 2:
            continue
        for pair in product(left, right):
            aliases = symbolic_words(pair)
            x, y = pair
            clean = [i for i in candidates if not has_direct(
                details[1, x, MENU[i][2][0]] + details[2, y, MENU[i][2][1]], aliases)]
            contenders.append({"windows": pair, "index_clean": candidates, "symbolic_clean": clean,
                               "rank": rank_geometry(pair, candidates, clean)})
    return report_census(windows, histogram, contenders)


def settings_report(rows, chart, periods, pair, shifts):
    slots = [reg.inverse_slots(row, period) for row, period in zip(rows, periods)]
    plaintext = tuple(reg.inverse_values(row, period, chart) for row, period in zip(rows, periods))
    edges = [reg.ties(slots, window, right, shift)
             for right, (window, shift) in enumerate(zip(pair, shifts), 1)]
    mismatches = [sum(plaintext[0][i] != plaintext[right][j] for i, j in reg.aligned(window, shift))
                  for right, (window, shift) in enumerate(zip(pair, shifts), 1)]
    return {"known_chart_mismatches": mismatches,
            "all_direct_pairs": reg.direct_pairs(edges[0] + edges[1])}, plaintext


def score_stages(rows, periods, pair, shifts):
    slots = [reg.inverse_slots(row, period) for row, period in zip(rows, periods)]
    closure = Closure(reg.LABEL_COUNT)
    results = {}
    for right, (window, shift, stage) in enumerate(zip(pair, shifts, ("training", "combined")), 1):
        a, b, width = window
        closure.add_copy(slots[0][a:a + width], slots[right][b:b + width], (0, width), shift)
        results[stage] = closure.summarize()
    return results


def reason_for(report):
    reasons = [f"known_chart_window_{n}_fits"
               for n, count in enumerate(report["known_chart_mismatches"], 1) if not count]
    if report["all_direct_pairs"]:
        reasons.append("label_direct")
    return reasons


def screen_cohort(winner):
    if not winner:
        return []
    packets = []
    accepted = 0
    pair = winner["windows"]
    for seed in range(START, START + 64):
        source, chart, rows = reg.make_plant(seed, pair)
        true, literal = settings_report(rows, chart, reg.PERIODS, pair, (0, 0))
        true["known_chart_matches_source"] = literal == source
        rivals = [{"ineligible_reasons": ["position_direct"]} for _ in MENU]
        eligibility = []
        for i in winner["index_clean"]:
            periods, shifts, _ = MENU[i]
            report, _ = settings_report(rows, chart, periods, pair, shifts)
            reasons = reason_for(report)
            rivals[i] = {**report, "ineligible_reasons": reasons}
            if not reasons:
                eligibility.append(i)
        selected = eligibility[:2] if len(eligibility) >= 2 else []
        packets.append({"seed": seed, "ciphertext": rows, "true": true, "rivals": rivals,
                        "eligible": eligibility, "selected": selected})
        accepted += bool(selected)
        if accepted == reg.TARGET:
            break
    for packet in packets:
        rows = packet["ciphertext"]
        packet["true"]["stages"] = score_stages(rows, reg.PERIODS, pair, (0, 0))
        for i in packet["selected"]:
            periods, shifts, _ = MENU[i]
            packet["rivals"][i]["stages"] = score_stages(rows, periods, pair, shifts)
    return packets


def independently_measure(rows, chart, periods, pair, shifts):
    slots = [wire_by_source_slot(row, period) for row, period in zip(rows, periods)]
    edges = [coordinate_edges(slots, window, right, shift)
             for right, (window, shift) in enumerate(zip(pair, shifts), 1)]
    plaintext = [tuple(tuple(chart[label][axis] for label, axis in
                             (wire[p, a] for a in range(3))) for p in range(reg.SIZE))
                 for wire in slots]
    mismatch = []
    for right, ((a, b, width), shift) in enumerate(zip(pair, shifts), 1):
        received = plaintext[right][b:b + width]
        expected = plaintext[0][a:a + width]
        mismatch.append(sum(x != y for x, y in zip(expected, received[shift:] + received[:shift])))
    adj = graph(edges)
    direct = sorted([a, b] for a in range(reg.LABEL_COUNT) for b, axis in adj[a, 0]
                    if a < b and axis == 0 and all((b, u) in adj[a, u] for u in (1, 2)))
    return {"known_chart_mismatches": mismatch, "all_direct_pairs": direct}, plaintext, edges


def replay_cohort(winner, packets):
    all_witnesses = []
    truth = 0
    kept = 0
    for seed, packet in enumerate(packets, START):
        assert packet["seed"] == seed < START + 64 and kept < reg.TARGET
        pair = winner["windows"]
        rows = tuple(map(tuple, packet["ciphertext"]))
        source, chart = reproduce_plant(seed, pair, rows)
        true, decoded, edges = independently_measure(rows, chart, reg.PERIODS, pair, (0, 0))
        assert decoded == source and packet["true"]["known_chart_matches_source"]
        assert all(packet["true"][k] == v for k, v in true.items())
        assert true == {"known_chart_mismatches": [0, 0], "all_direct_pairs": []}
        truth += not any(s["rejected"] for s in replay_stages(edges, packet["true"]["stages"]))
        eligible = []
        checks = {}
        assert len(packet["rivals"]) == len(MENU)
        for i, record in enumerate(packet["rivals"]):
            if i not in winner["index_clean"]:
                assert record == {"ineligible_reasons": ["position_direct"]}
                continue
            periods, shifts, _ = MENU[i]
            report, _, ties = independently_measure(rows, chart, periods, pair, shifts)
            assert all(record[k] == v for k, v in report.items())
            expected = []
            if report["all_direct_pairs"]:
                expected.append("label_direct")
            for n, mismatches in enumerate(report["known_chart_mismatches"], 1):
                if mismatches == 0:
                    expected.append(f"known_chart_window_{n}_fits")
            assert set(record["ineligible_reasons"]) == set(expected)
            if not expected:
                eligible.append(i)
            checks[i] = ties
        selected = eligible[:2] if len(eligible) >= 2 else []
        assert eligible == packet["eligible"] and selected == packet["selected"]
        kept += bool(selected)
        for i, ties in checks.items():
            record = packet["rivals"][i]
            assert (i in selected) == ("stages" in record)
            if i in selected:
                first, union = replay_stages(ties, record["stages"])
                if union["rejected"] and not first["rejected"]:
                    all_witnesses.append(certify_added(seed, i, ties, union["colliding_labels"]))
    if winner:
        assert kept == reg.TARGET or len(packets) == 64
    else:
        assert not packets
    return truth, kept, all_witnesses


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true")
    replay = parser.parse_args().replay
    signal.alarm(300)
    started = perf_counter()
    note = reg.NOTE.read_text()
    protocol = note.split(TITLE, 1)[1].split("\n## Results", 1)[0].split("\n### Follow-up", 1)[0].rstrip()
    pins = {"protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
            "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    if replay:
        receipt = json.loads(RECEIPT.read_text())
        assert all(receipt[k] == value for k, value in pins.items())
        geometry = replay_census()
        assert json.loads(json.dumps(geometry)) == receipt["geometry"]
        after_geometry = perf_counter()
        truth, kept, witnesses = replay_cohort(geometry["selected"], receipt["packets"])
        summary = receipt["summary"]
        assert truth == summary["true_survived"] and kept == summary["retained"]
        assert len({w["seed"] for w in witnesses}) == summary["added_rejection_packets"]
        assert len(witnesses) == summary["union_rejections"] - summary["training_rejections"]
        result = {**pins, "geometry_rival_checks": geometry["rival_checks"],
                  "packet_count": len(receipt["packets"]), "true_survived": truth,
                  "retained": kept, "added_rejection_witnesses": witnesses,
                  "verdict": summary["outcome_pending_replay"]}
    else:
        geometry = screen_census()
        after_geometry = perf_counter()
        packets = screen_cohort(geometry["selected"])
        result = {**pins, "geometry": geometry, "summary": reg.summarize(packets, reg.TARGET),
                  "packets": packets}
    result["geometry_seconds"] = after_geometry - started
    result["wall_seconds"] = perf_counter() - started
    print(json.dumps(result, separators=(",", ":"), allow_nan=False))


if __name__ == "__main__":
    main()
