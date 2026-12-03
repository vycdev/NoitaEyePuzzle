"""Verify paired deletion masks and the body-boundary obstruction certificate."""

from collections import Counter
from itertools import product
import json
from time import perf_counter

from followup_replay import equality_prefix, packets
from replay import ORDER, OUT, catalogue, fit, full_edges, physical_sheet, window


def frontier_bench(bodies, coordinates, rows, expected):
    results = []
    for row, bounds in rows:
        edges = full_edges(*(bodies[p][a:b] for p, a, b in bounds))
        for direction in ("left", "right"):
            flanks = window(bodies, bounds, direction, 200)
            aligned = list(zip(*flanks))
            n, _, _, initial = equality_prefix(edges, aligned, None)
            assert n == 0 and initial[0] == "conflict"
            for side, (panel, _, _) in enumerate(bounds):
                if panel in ORDER[:6]:
                    continue
                removed, glyph = flanks[side][0]
                suffix = [list(leg) if s != side else list(leg[1:]) for s, leg in enumerate(flanks)]
                alignment = list(zip(*suffix))
                n, inherited, fresh, stop = equality_prefix(edges, alignment, None)
                assert inherited == 0 and fresh == len(set((a, b) for (_, a), (_, b) in alignment[:n]))
                steps = []
                new = set()
                for (i, a), (j, b) in alignment[:n]:
                    new.add((a, b))
                    steps.append([i, j, a, b, 0, len(new)])
                results.append({
                    "row": row, "panels": sorted(b[0] for b in bounds), "panel": panel,
                    "direction": direction, "index": removed, "glyph": glyph,
                    "unaltered_stop": list(initial), "unaltered_prefix_length": 0,
                    "continuation": steps, "termination": list(stop),
                })
                assert len(coordinates[panel][removed]) == 3
    assert results == expected["frontier"]
    assert expected["candidate_count"] == len(results)
    assert max(map(lambda x: len(x["continuation"]), results)) == expected["max_compatible"]
    assert expected["max_inherited"] == 0 and expected["first_pair_obstructs_every_row_side"]
    return len(results)


def replay_masks(bodies, rows, lookup=None):
    checked = 0
    expected_stats = []
    nominated = 0
    confirmed = set()
    for width in (8, 16):
        tallies = {k: Counter() for k in (0, 1, None)}
        sites = {k: [set(), set()] for k in tallies}
        panel_pairs = {k: [set(), set()] for k in tallies}
        for _, bounds in rows:
            p, q = (span[0] for span in bounds)
            pair = tuple(sorted((p, q)))
            edges = full_edges(*(bodies[s][lo:hi] for s, lo, hi in bounds))
            for direction in ("left", "right"):
                trails = window(bodies, bounds, direction, width)
                zipped = list(zip(*trails))
                unaltered = {cap: equality_prefix(edges, zipped, cap)[0] for cap in tallies}
                for cap in tallies:
                    tallies[cap]["all_trials"] += len(trails[0]) * len(trails[1])
                    tallies[cap]["synchronous_trials"] += min(map(len, trails))
                for drop_left, drop_right in product(*trails):
                    i, j = drop_left[0], drop_right[0]
                    if unaltered[None] == 0 and i != trails[0][0][0] and j != trails[1][0][0]:
                        continue
                    trimmed = list(zip(*(tuple(cell for cell in vals if cell != drop)
                                         for vals, drop in zip(trails, (drop_left, drop_right)))))
                    memberships = [
                        (all((index > anchor) if direction == "right" else (index < anchor)
                             for (index, _), anchor in zip(cells, (i, j))), a, b)
                        for cells in trimmed for (_, a), (_, b) in [cells]
                    ]
                    offsets_equal = abs(i - trails[0][0][0]) == abs(j - trails[1][0][0])
                    locations = tuple(sorted(((p, i), (q, j))))
                    for cap in tallies:
                        n, _, _, _ = equality_prefix(edges, trimmed, cap)
                        checked += 1
                        if n < unaltered[cap] + 2:
                            continue
                        inherited = {(a, b) for beyond, a, b in memberships[:n] if beyond and (a, b) in edges}
                        if len(inherited) < 2:
                            continue
                        tallies[cap]["all_wins"] += 1
                        sites[cap][0].add(locations)
                        panel_pairs[cap][0].add(pair)
                        if offsets_equal:
                            tallies[cap]["synchronous_wins"] += 1
                            sites[cap][1].add(locations)
                            panel_pairs[cap][1].add(pair)
                        if lookup:
                            source, source_context = bodies[p][i], tuple(bodies[p][i + 1:i + 3])
                            receiver, receiver_context = bodies[q][j], tuple(bodies[q][j + 1:j + 3])
                            if source == receiver and i >= 24 and j >= 24 and {
                                source_context, receiver_context
                            } <= lookup.get(source, set()):
                                nominated += 1
                                confirmed.add(source)
        for cap in tallies:
            all_pairs, synchronous_pairs = [
                [list(row) for row in sorted(table)] for table in panel_pairs[cap]
            ]
            all_sites, synchronous_sites = [
                [[list(pos) for pos in loc] for loc in sorted(tab)] for tab in sites[cap]
            ]
            expected_stats.append({
                "width": width, "cap": cap,
                **{k: tallies[cap][k] for k in
                   ("all_trials", "synchronous_trials", "all_wins", "synchronous_wins")},
                "all_pairs": all_pairs, "synchronous_pairs": synchronous_pairs,
                "all_sites": all_sites, "synchronous_sites": synchronous_sites,
            })
    return expected_stats, max(len(item["all_pairs"]) for item in expected_stats), checked, nominated, confirmed


def physical_witnesses(bodies, coordinates, atlas, found):
    observed = {}
    for witness in found:
        row = witness["row"]
        bounds = dict(atlas)[row]
        edits = dict(witness["masks"])
        direction = witness["direction"]
        allowance = witness["cap"]
        pair = [p for p, _, _ in bounds]
        core = full_edges(*(bodies[p][a:b] for p, a, b in bounds))
        flanks = window(bodies, bounds, direction, witness["width"])
        trimmed = list(zip(*([cell for cell in vals if cell[0] != edits[p]]
                             for p, vals in zip(pair, flanks))))
        length, _, _, _ = equality_prefix(core, trimmed, allowance)
        assert length == len(witness["extension"])
        registered, new, later = set(), set(), set()
        for ((i, a), (j, b)), step in zip(trimmed[:length], witness["extension"]):
            (registered if (a, b) in core else new).add((a, b))
            assert step == [i, j, a, b, len(registered), len(new)]
            crossed = all(pos > edits[p] if direction == "right" else pos < edits[p]
                          for p, pos in zip(pair, (i, j)))
            if crossed and (a, b) in core:
                later.add((a, b))
        assert sorted(map(list, later)) == witness["later_registered_arrows"]
        assert all((a == x) == (b == y) for a, b in core | new for x, y in core | new)
        if allowance == 0:
            ordered_sites = [(p, edits[p]) for p in pair]
            verified = {
                p: [edits[p]] + [cells[side][0] for cells in trimmed[:length]]
                for side, p in enumerate(pair)
            }
            other_locks = {}
            for p, positions in verified.items():
                coverage = {i: [name for name, endpoints in atlas if name != row
                                and any(other == p and a <= i < b for other, a, b in endpoints)]
                            for i in positions}
                other_locks[p] = coverage
            observed[row, tuple(ordered_sites)] = {
                "row": row, "extension_indices": [[i, j] for i, j, *_ in witness["extension"]],
                "removed": [
                    {"panel": p, "body_index": i, "raw_index": i + 1,
                     "glyph": bodies[p][i], "pupils": coordinates[p][i]}
                    for p, i in ordered_sites
                ],
                "other_core_locks": other_locks,
            }
    return list(observed.values())


def main():
    begun = perf_counter()
    receipt = json.loads((OUT / "bilateral.json").read_text())
    bodies, coordinates, _ = physical_sheet()
    atlas = catalogue()
    trained = fit(bodies)
    lookup = {}
    for marker, pair, _, _ in trained["menu"]:
        lookup.setdefault(marker, set()).add(tuple(pair))
    count = frontier_bench(bodies, coordinates, atlas[5:], receipt["frontier"])
    observed, value, checked, hits, markers = replay_masks(bodies, atlas[8:], lookup)
    assert observed == receipt["bilateral"]["stats"] and value == receipt["bilateral"]["max_pairs"]
    assert sum(row["all_wins"] for row in observed) == len(receipt["bilateral"]["witnesses"])
    assert hits == receipt["dictionary_matches"]
    primary = sum(w["dictionary_match"] == trained["marker"] for w in receipt["bilateral"]["witnesses"])
    assert primary == receipt["primary_dictionary_matches"]
    assert markers == {w["dictionary_match"] for w in receipt["bilateral"]["witnesses"]
                       if w["dictionary_match"] is not None}
    wires = physical_witnesses(bodies, coordinates, atlas, receipt["bilateral"]["witnesses"])
    null_totals = Counter()
    for trial in packets(receipt["null_input"]):
        _, score, masks, _, _ = replay_masks({**bodies, **trial["bodies"]}, atlas[8:])
        null_totals[score] += 1
        checked += masks
    assert sorted(null_totals.items()) == [tuple(rec) for rec in receipt["null_totals"]]
    assert sum(null_totals.values()) == 399
    assert receipt["tail"] == [1 + sum(n for k, n in null_totals.items() if k >= value), 400]
    replay = {"unextended_frontiers": count, "compatible_mask_checks": checked, "null_packets": 399,
              "strict_physical_witnesses": wires}
    (OUT / "bilateral_replay.json").write_text(json.dumps(replay, sort_keys=True) + "\n")
    print(json.dumps({**replay, "seconds": perf_counter() - begun}))


if __name__ == "__main__":
    main()
