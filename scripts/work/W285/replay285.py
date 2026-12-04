"""Replay W285 from physical strips, graph traversal and explicit sums."""

import hashlib
import itertools
import json
import time
from collections import Counter

from census import RESULTS, Comparison
import replay as physical


PANEL_PAIRS = (("E4", "W4"), ("E4", "E5"), ("W4", "E5"))


def physical_buckets(legs, cells, trim, selected=range(10, 19)):
    numbered = {}
    for row in selected:
        for offset in range(trim, len(legs[row]) - trim):
            pair = legs[row][offset]
            numbered.setdefault(pair, []).append((row, offset))
    return tuple(tuple(Comparison(pair, (cells[pair[0]], cells[pair[1]]), tuple(sorted(numbered[pair])))
                       for pair in sorted(numbered) if (pair[0][0], pair[1][0]) == panels)
                 for panels in PANEL_PAIRS)


def make_graph(buckets, signs, n):
    by_panel = dict(zip(("E4", "W4", "E5"), signs))
    adjacent = [[] for _ in range(n)]
    for k, bucket in enumerate(buckets):
        for j, edge in enumerate(bucket):
            left, right = edge.labels
            a, b = [cell[0] for cell in edge.coordinates]
            wanted = by_panel[a] ^ by_panel[b]
            adjacent[left].append((right, wanted, k, j))
            if left != right:
                adjacent[right].append((left, wanted, k, j))
    return adjacent


def components(adjacent, dropped):
    marked = [-1] * len(adjacent)
    groups = []
    for first in range(len(adjacent)):
        if marked[first] >= 0:
            continue
        marked[first] = 0
        sides = ([], [])
        stack = [first]
        while stack:
            source = stack.pop()
            sides[marked[source]].append(source)
            for dest, odd, k, j in adjacent[source]:
                if dropped[k] == j:
                    continue
                implied = marked[source] ^ odd
                if marked[dest] < 0:
                    marked[dest] = implied
                    stack.append(dest)
                elif marked[dest] != implied:
                    return None
        groups.append(sides)
    return groups


def attainable(groups):
    if groups is None:
        return set()
    totals = {0}
    for left, right in groups:
        totals = {x + len(left) for x in totals} | {x + len(right) for x in totals}
    return totals


def membership(groups, want):
    by_total = {0: ()}
    for group in groups:
        updated = {}
        for selected in group:
            for total, existing in by_total.items():
                updated.setdefault(total + len(selected), existing + tuple(selected))
        by_total = updated
    return sorted(by_total[want])


def count_memberships(groups, want):
    ways = {0: 1}
    for group in groups:
        updated = Counter()
        for choice in group:
            for total, count in ways.items():
                updated[total + len(choice)] += count
        ways = updated
    return ways[want] if want in ways else 0


def verify_membership(buckets, signs, policy, selected, want):
    ones = set(selected)
    assert len(ones) == want
    phase = dict(zip(("E4", "W4", "E5"), signs))
    discarded = {buckets[b][i].coordinates for b, i in enumerate(policy) if i >= 0}
    dropped_incidences = 0
    for bucket in buckets:
        for edge in bucket:
            if edge.coordinates in discarded:
                dropped_incidences += len(edge.origins)
                continue
            a, b = edge.labels
            left, right = edge.coordinates
            assert ((a in ones) ^ bool(phase[left[0]])) == ((b in ones) ^ bool(phase[right[0]]))
    return dropped_incidences


def replay_arm(buckets, source, n=83, desired=42, cap=450, save_all=False):
    started = time.process_time()
    reports = []
    loops = [range(-1, len(bucket)) for bucket in buckets]
    for flags, record in enumerate(source):
        signs = (0, flags // 2, flags % 2)
        assert tuple(record["signs"]) == signs
        graph = make_graph(buckets, signs, n)
        seen = Counter()
        digest = hashlib.sha256()
        witnesses = {}
        all_fits = []
        report = {"signs": signs, "complete": False}
        for step, policy in enumerate(itertools.product(*loops)):
            if step % 128 == 0 and time.process_time() - started >= cap:
                break
            groups = components(graph, policy)
            totals = attainable(groups)
            spectrum = sum(1 << position for position in totals)
            digest.update(spectrum.to_bytes((n + 8) // 8, "little"))
            state = "fit" if desired in totals else "capacity" if totals else "parity"
            mask = sum(2 ** i for i, index in enumerate(policy) if index != -1)
            seen[mask, state] += 1
            if step == 0 and record["complete"]:
                assert spectrum == record["zero_bits"]
            if state == "fit" and mask not in witnesses:
                selected = membership(groups, desired)
                lost = verify_membership(buckets, signs, policy, selected, desired)
                witnesses[mask] = {"indices": policy, "ones": selected, "deleted_incidences": lost}
            if save_all and state == "fit":
                selected = membership(groups, desired)
                lost = verify_membership(buckets, signs, policy, selected, desired)
                all_fits.append({"indices": policy, "ones": selected, "deleted_incidences": lost,
                                 "memberships": count_memberships(groups, desired),
                                 "component_weights": [[len(a), len(b)] for a, b in groups]})
        else:
            report["complete"] = True
        by_mask = [[seen[mask, key] for key in ("parity", "capacity", "fit")] for mask in range(8)]
        if record["complete"] and report["complete"]:
            assert by_mask == record["by_deletion_mask"]
            assert digest.hexdigest() == record["spectrum_sha256"]
            assert {int(mask): tuple(entry["indices"]) for mask, entry in record["first_feasible"].items()} == {
                mask: entry["indices"]
                for mask, entry in witnesses.items()
            }
        report.update({"by_deletion_mask": by_mask, "spectrum_sha256": digest.hexdigest(),
                       "witnesses": witnesses, "matches_primary": record["complete"] and report["complete"]})
        if save_all:
            report["all_feasible_policies"] = all_fits
        reports.append(report)
    return reports


def check_three_leg(legs, cells, reported):
    triple = physical_buckets(legs, cells, 4, (10, 11, 18))
    graph = make_graph(triple, (0, 0, 0), 83)
    baseline = components(graph, [-1] * 3)
    assert count_memberships(baseline, 42) == 0
    options = []
    for k, bucket in enumerate(triple):
        for j, edge in enumerate(bucket):
            drop = [-1] * 3
            drop[k] = j
            groups = components(graph, drop)
            assert groups is not None
            count = count_memberships(groups, 42)
            if count:
                picks = membership(groups, 42)
                assert verify_membership(triple, (0, 0, 0), drop, picks, 42) == 1
                options.append({"coordinates": edge.coordinates, "glyphs": edge.labels, "partitions": count})
    assert json.dumps(options) == json.dumps(reported)
    return {"passing": len(options), "policies": sum(map(len, triple)), "pass_witnesses_replayed": len(options)}


def main():
    legs, cells = physical.leg_pairs(), physical.physical_labels()
    for trim in (0, 4):
        source = json.loads((RESULTS / f"eye_trim{trim}.json").read_text())
        buckets = physical_buckets(legs, cells, trim)
        assert json.dumps([[vars(edge) for edge in bucket] for bucket in buckets]) == json.dumps(source["catalogue"])
        control = check_three_leg(legs, cells, source["three_leg_control"])
        started = time.process_time()
        replay = replay_arm(buckets, source["census"], save_all=True)
        payload = {"trim": trim, "cpu_seconds": time.process_time() - started,
                   "replayed_corpus_trigrams": len(cells) + 9,
                   "three_leg_control": control, "census": replay}
        (RESULTS / f"replay_trim{trim}.json").write_text(json.dumps(payload, separators=(",", ":")) + "\n")
        print(json.dumps(payload), flush=True)


if __name__ == "__main__":
    main()
