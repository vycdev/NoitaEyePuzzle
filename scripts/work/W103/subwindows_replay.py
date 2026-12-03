"""Verify the frozen subwindow catalog and score by graph reachability."""

import hashlib
import json
import signal
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from time import perf_counter

from registration_replay import (MENU, PERIODS, ROOT, SIZE, certify_added, coordinate_edges,
                                 has_direct, replay_setting, replay_stages, reproduce_plant,
                                 symbolic_words, wire_by_source_slot)


START = 2026120310500


def master_for(group):
    pair = []
    for delta in group:
        mapped = [(pos, pos + delta) for pos in range(SIZE) if 0 <= pos + delta < SIZE]
        pair.append((*mapped[0], len(mapped)))
    return tuple(pair)


def raw_by_rival():
    windows = [(a, b, n) for n in range(12, 24)
               for a, b in product(range(min(12, SIZE + 1 - n)), repeat=2)]
    labels = [tuple(range(row * SIZE, (row + 1) * SIZE)) for row in range(3)]
    for i, (periods, shift) in enumerate(MENU):
        maps = [wire_by_source_slot(row, period) for row, period in zip(labels, periods)]
        by_row = []
        for row in (1, 2):
            clean = []
            for window in windows:
                edges = coordinate_edges(maps, window, row, shift)
                parallel = sorted((a, b, 1 << u) for (a, u), (b, v) in edges if u == v)
                if not has_direct(parallel):
                    clean.append((window, parallel))
            by_row.append(clean)
        for (one, ties_one), (two, ties_two) in product(*by_row):
            yield (one, two), i, ties_one + ties_two


def verify_catalog():
    digest = hashlib.sha256()
    raw_counts = Counter()
    clean_counts = Counter()
    groups = defaultdict(lambda: defaultdict(list))
    for pair, i, edges in sorted(raw_by_rival()):
        group = tuple(right - left for left, right, _ in pair)
        aliases = symbolic_words(master_for(group))
        clean = not has_direct(edges, aliases)
        raw_counts[i] += 1
        digest.update((json.dumps([pair, i, group, clean], separators=(",", ":")) + "\n").encode())
        if clean:
            clean_counts[i] += 1
            groups[group][i].append(pair)
    hist = Counter(len(entries) for entries in groups.values())
    winner = None
    ordering = sorted(groups, key=lambda group: (
        -len(groups[group]), sum(tract[2] for tract in master_for(group)), group))
    if ordering and len(groups[ordering[0]]) >= 2:
        group = ordering[0]
        selected = []
        for i, pairs in sorted(groups[group].items()):
            def sort_key(pair):
                first, second = [set(range(start, start + width)) for start, _, width in pair]
                return len(first) + len(second), -len(first | second), pair

            selected.append([i, min(pairs, key=sort_key)])
        winner = {"translations": group, "tracts": master_for(group), "menu": selected}
    return {"raw_counts": sorted(raw_counts.items()), "symbolic_clean_counts": sorted(clean_counts.items()),
            "group_histogram": sorted(hist.items()), "menu_sha256": digest.hexdigest(),
            "selected": winner}


def verify_packet(packet, frozen):
    seed = packet["seed"]
    rows = tuple(map(tuple, packet["ciphertext"]))
    source, chart = reproduce_plant(seed, frozen["tracts"], rows)
    plain, edges, diag = replay_setting(rows, chart, PERIODS, frozen["tracts"], 0)
    assert plain == source and packet["true"]["known_chart_matches_source"]
    assert diag == {"known_chart_mismatches": [0, 0], "all_direct_pairs": []}
    assert all(packet["true"][k] == v for k, v in diag.items())
    truth = not any(s["rejected"] for s in replay_stages(edges, packet["true"]["stages"]))
    eligible = []
    scored = []
    witnesses = []
    reason_counts = Counter()
    for i, (periods, shift) in enumerate(MENU):
        record = packet["rivals"][i]
        pair = dict(frozen["menu"]).get(i)
        if pair is None:
            assert record == {"ineligible_reasons": ["not_registered"]}
            reason_counts["not_registered"] += 1
            continue
        plain, true_edges, truth_diag = replay_setting(rows, chart, PERIODS, pair, 0)
        assert plain == source and truth_diag == diag
        true_stages = replay_stages(true_edges, packet["true_subwindows"][str(i)])
        truth &= not any(item["rejected"] for item in true_stages)
        _, edges, diagnostics = replay_setting(rows, chart, periods, pair, shift)
        assert all(record[k] == v for k, v in diagnostics.items())
        reasons = [f"known_chart_window_{n}_fits"
                   for n, count in enumerate(diagnostics["known_chart_mismatches"], 1) if not count]
        if diagnostics["all_direct_pairs"]:
            reasons.append("label_direct")
        assert record["ineligible_reasons"] == reasons
        reason_counts.update(reasons)
        if not reasons:
            eligible.append(i)
        assert (i in packet["selected"]) == ("stages" in record)
        if "stages" in record:
            first, combined = replay_stages(edges, record["stages"])
            scored.append((first["rejected"], combined["rejected"]))
            if combined["rejected"] and not first["rejected"]:
                witnesses.append(certify_added(seed, i, edges, combined["colliding_labels"]))
    assert packet["eligible"] == eligible
    assert packet["selected"] == (eligible[:2] if len(eligible) >= 2 else [])
    return truth, eligible, scored, reason_counts, witnesses


def main():
    signal.alarm(300)
    started = perf_counter()
    receipt = json.loads((ROOT / "results/work/W103/subwindows.json").read_text())
    title = "### Follow-up 2 — Several registered subwindow pairs on one packet\n"
    protocol = (ROOT / "notes/work/WORK_W103.md").read_text().split(title, 1)[1]
    protocol = protocol.split("\n## Results", 1)[0].split("\n### Follow-up", 1)[0].rstrip()
    assert receipt["protocol_sha256"] == hashlib.sha256(protocol.encode()).hexdigest()
    paths = ("subwindows.py", "subwindows_replay.py", "registration.py", "registration_replay.py")
    assert receipt["source_sha256"] == {
        p: hashlib.sha256(Path(__file__).with_name(p).read_bytes()).hexdigest() for p in paths}
    catalog = verify_catalog()
    assert json.loads(json.dumps(catalog)) == receipt["layout"]
    census_time = perf_counter() - started
    counts = Counter()
    eligible_counts = Counter()
    exclusions = Counter()
    all_witnesses = []
    for seed, packet in enumerate(receipt["packets"], START):
        assert packet["seed"] == seed < START + 64 and counts["retained"] < 12
        truth, eligible, scored, reasons, witnesses = verify_packet(packet, catalog["selected"])
        eligible_counts[len(eligible)] += 1
        exclusions.update(reasons)
        counts["drawn"] += 1
        counts["true_survived"] += truth
        counts["retained"] += bool(scored)
        counts["selected_rivals"] += len(scored)
        counts["training_rejections"] += sum(first for first, _ in scored)
        counts["union_rejections"] += sum(union for _, union in scored)
        counts["added_rejection_packets"] += bool(witnesses)
        all_witnesses.extend(witnesses)
    if catalog["selected"]:
        assert counts["retained"] == 12 or counts["drawn"] == 64
    else:
        assert not receipt["packets"]
    for key in ("drawn", "true_survived", "retained", "selected_rivals",
                "training_rejections", "union_rejections", "added_rejection_packets"):
        assert counts[key] == receipt["summary"][key]
    assert sorted(eligible_counts.items()) == list(map(tuple, receipt["summary"]["eligible_count_histogram"]))
    assert exclusions == receipt["summary"]["ineligible_reason_counts"]
    verdict = "UNCLEAR"
    if counts["retained"] == 12 and counts["true_survived"] == counts["drawn"]:
        if counts["added_rejection_packets"] >= 6:
            verdict = "TOOL"
        elif counts["added_rejection_packets"] == 0:
            verdict = "NOTHING"
    assert verdict == receipt["summary"]["outcome_pending_replay"]
    print(json.dumps({"verdict": verdict, "counts": dict(counts),
                      "added_rejection_witnesses": all_witnesses, "geometry_seconds": census_time,
                      "wall_seconds": perf_counter() - started}, separators=(",", ":"), allow_nan=False))


if __name__ == "__main__":
    main()
