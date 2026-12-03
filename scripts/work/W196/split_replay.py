"""Replay both split menus by indexing complete triple locations."""

from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
from itertools import combinations
import json
from time import perf_counter

from followup_replay import exact_probability, packets
from replay import ORDER, OUT, catalogue, physical_sheet


def collect(bodies, covered):
    rare_counts = {}
    pair_sites = defaultdict(list)
    triple_predecessors = {}
    for panel in ORDER:
        body = bodies[panel]
        usable = set(range(24, len(body))) - covered[panel]
        rare_counts[panel] = Counter(body[i] for i in usable)
        exposed_markers = Counter()
        for i in sorted(usable & {i - 1 for i in usable} & {i - 2 for i in usable}):
            marker = body[i]
            exposed_markers[marker] += 1
            pair_sites[tuple(body[i + 1:i + 3])].append((panel, marker))
        triple_predecessors[panel] = exposed_markers
    return rare_counts, pair_sites, triple_predecessors


def replay_partitions(bodies, core_mask):
    outcome = []
    for mode in ("all_suffix", "outside_cores"):
        covered = {p: set() for p in ORDER} if mode == "all_suffix" else core_mask
        rarity, pair_sites, exposures = collect(bodies, covered)
        for holdout in combinations(ORDER, 3):
            held = set(holdout)
            train = [p for p in ORDER if p not in held]
            candidate_pairs = defaultdict(list)
            for pair, sites in pair_sites.items():
                if len(sites) < 2:
                    continue
                training_markers = Counter(m for p, m in sites if p not in held)
                total = sum(training_markers.values())
                if len(training_markers) < 2:
                    continue
                for marker, count in training_markers.items():
                    if 2 <= sum(rarity[p][marker] for p in train) <= 8 and count < total:
                        candidate_pairs[marker].append((count, pair))
            minimum = min(
                ((-count, m, pair) for m, entries in candidate_pairs.items() for count, pair in entries),
                default=None,
            )
            marker = minimum[1] if minimum is not None else None
            pairs = [
                pair for _, pair in sorted(candidate_pairs[marker], key=lambda x: (-x[0], x[1]))[:4]
            ]
            found = [m for pair in pairs for p, m in pair_sites[pair] if p in held]
            hits = found.count(marker)
            n = sum(exposures[p][marker] for p in holdout)
            total = sum(sum(exposures[p].values()) for p in holdout)
            other, other_n = len(found) - hits, total - n
            tail = (
                exact_probability(hits, n, len(found), total)
                if hits * other_n > other * n else Fraction(1)
            )
            ceiling = exact_probability(min(n, len(found)), n, len(found), total)
            outcome.append({
                "mode": mode, "test": list(holdout), "marker": marker, "pairs": [list(q) for q in pairs],
                "hold_counts": [hits, n, other, other_n], "tail": [tail.numerator, tail.denominator],
                "best_case": [ceiling.numerator, ceiling.denominator],
            })
    signature = hashlib.sha256(json.dumps(outcome, sort_keys=True, separators=(",", ":")).encode())
    return min(Fraction(*row["tail"]) for row in outcome), outcome, signature.hexdigest()


def main():
    begun = perf_counter()
    receipt = json.loads((OUT / "splits.json").read_text())
    bodies, _, _ = physical_sheet()
    covered = {p: set() for p in ORDER}
    for _, endpoints in catalogue():
        for panel, start, end in endpoints:
            covered[panel].update(range(start, end))
    minimum, observed, signature = replay_partitions(bodies, covered)
    assert observed == receipt["observed"] and signature == receipt["actual_sha256"]
    assert minimum == Fraction(*receipt["minimum_tail"]) and len(observed) == receipt["menu"] == 168
    counters = Counter({"observed_partitions": len(observed)})
    for mode in ("cores", "transition"):
        trial_summary = receipt[mode]
        scores = Counter()
        for packet in packets(trial_summary["bulk"]):
            repl = packet["bodies"]
            for panel in ORDER:
                body, twin = bodies[panel], repl[panel]
                assert twin[:24] == body[:24] and Counter(twin[24:]) == Counter(body[24:])
                assert all(a != b for a, b in zip(twin, twin[1:]))
                if mode == "cores":
                    assert all(twin[i] == body[i] for i in covered[panel])
                else:
                    assert twin[:26] == body[:26] and twin[-2:] == body[-2:]
                    assert Counter(zip(twin, twin[1:])) == Counter(zip(body, body[1:]))
                counters[f"{mode}_panels"] += 1
            value, table, signature = replay_partitions(repl, covered)
            assert value == Fraction(*packet["statistic"]) and signature == packet["sha256"]
            scores[value] += 1
            counters[f"{mode}_partitions"] += len(table)
        assert trial_summary["histogram"] == [
            [q.numerator, q.denominator, n] for q, n in sorted(scores.items())
        ]
        if trial_summary["unknown"] is None:
            assert sum(scores.values()) == 399
            assert trial_summary["tail"] == [1 + sum(n for q, n in scores.items() if q <= minimum), 400]
    (OUT / "splits_replay.json").write_text(json.dumps(counters, sort_keys=True) + "\n")
    print(json.dumps({**counters, "seconds": perf_counter() - begun}))


if __name__ == "__main__":
    main()
