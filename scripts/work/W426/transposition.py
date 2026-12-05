"""Exhaust one within-panel transposition with histograms and openings fixed."""

from collections import Counter
from itertools import combinations, product
from time import perf_counter, process_time

import bank
import replay
from capacity import first_failure, observed_rows
from removal_margin import degree_counts
from run import N, load_eyes, save, utc

PREFIX = 25
TEST_SIZE = 18


def local_change(body, a, b):
    """Only edges incident to one of the swapped positions can change."""
    updates = {a: body[b], b: body[a]}
    changes = Counter()
    for i in {a - 1, a, b - 1, b}:
        u, v = updates.get(i, body[i]), updates.get(i + 1, body[i + 1])
        if u == v:
            return None
        changes[body[i], body[i + 1]] -= 1
        changes[u, v] += 1
    return changes


def swap(body, a, b):
    changed = list(body)
    changed[a], changed[b] = changed[b], changed[a]
    return changed


def changed_floor(counts, degrees, delta):
    left, right = (side.copy() for side in degrees)
    for (u, v), change in delta.items():
        before = counts[u, v]
        after = before + change
        assert after >= 0
        shift = int(after > 0) - int(before > 0)
        left[u] += shift
        right[v] += shift
    return max(0, *left.values(), *right.values())


def tiny_controls():
    cases = []
    for n, lengths in ((3, range(5, 9)), (5, range(4, 7))):
        tapes = trials = eligible = legal = 0
        for length in lengths:
            for body in product(range(n), repeat=length):
                if any(a == b for a, b in zip(body, body[1:])):
                    continue
                tapes += 1
                counts = replay.graph([body], 0)
                degrees = degree_counts(counts)
                for a, b in combinations(range(1, length - 1), 2):
                    trials += 1
                    if body[a] == body[b]:
                        continue
                    eligible += 1
                    delta = local_change(body, a, b)
                    result = swap(body, a, b)
                    no_doubles = all(u != v for u, v in zip(result, result[1:]))
                    assert (delta is not None) == no_doubles
                    if not no_doubles:
                        continue
                    legal += 1
                    reference = replay.graph([result], 0)
                    expected = Counter(counts)
                    expected.update(delta)
                    assert +expected == reference
                    floor = max(0, *(value for d in degree_counts(reference) for value in d.values()))
                    assert changed_floor(counts, degrees, delta) == floor
        cases.append({"n": n, "lengths": list(lengths), "wires": tapes, "position_pairs": trials,
                      "different_label_pairs": eligible, "legal_swaps": legal})
    return cases


def outcome(packet, trim, deadline):
    counts = replay.graph(packet, trim)
    degrees = degree_counts(counts)
    floor = max(*(value for side in degrees for value in side.values()))
    assert floor == TEST_SIZE + 1
    assert sum(counts.values()) < first_failure(N, TEST_SIZE, True)
    distributions = {name: Counter() for name in ("all", "adjacent", "separated")}
    events = Counter()
    witness = None
    for panel_index, body in enumerate(packet):
        for a, b in combinations(range(PREFIX, len(body) - 1), 2):
            if process_time() > deadline:
                raise TimeoutError("transposition enumeration exceeded its CPU cap")
            events["all_position_pairs"] += 1
            if body[a] == body[b]:
                events["same_glyph_pairs"] += 1
                continue
            delta = local_change(body, a, b)
            changed = swap(body, a, b)
            accepted = all(u != v for u, v in zip(changed, changed[1:]))
            assert (delta is not None) == accepted
            if not accepted:
                events["double_rejections"] += 1
                continue
            events["legal_swaps"] += 1
            mutated = packet.copy()
            mutated[panel_index] = changed
            assert Counter(changed) == Counter(body)
            assert changed[:PREFIX] == body[:PREFIX] and changed[-1] == body[-1]
            direct = replay.graph(mutated, trim)
            expected = counts.copy()
            expected.update(delta)
            assert +expected == direct
            direct_floor = max(0, *(value for side in degree_counts(direct) for value in side.values()))
            assert changed_floor(counts, degrees, delta) == direct_floor
            section = "adjacent" if b == a + 1 else "separated"
            distributions["all"][direct_floor] += 1
            distributions[section][direct_floor] += 1
            if direct_floor <= TEST_SIZE and witness is None:
                loopless = bank.allowed_rows(N, True)
                full, excluded = bank.complete(observed_rows(N, direct), loopless, TEST_SIZE)
                assert excluded is None
                moves = bank.decompose(full)
                use = replay.check_bank(N, True, moves, direct, TEST_SIZE)
                checked = replay.replay_occurrences(mutated, trim, moves, use)
                assert replay.feasible(N, True, direct, TEST_SIZE)
                witness = {"panel_index": panel_index, "body_positions": [a, b],
                           "original_glyphs": [body[a], body[b]], "degree_floor": direct_floor,
                           "lost_edges": sorted(counts.keys() - direct.keys()),
                           "new_edges": sorted(direct.keys() - counts.keys()),
                           "verified_bank": moves, "replayed_pairs": checked}
    assert events["all_position_pairs"] == sum(events[key] for key in
                                                ("same_glyph_pairs", "double_rejections", "legal_swaps"))
    assert events["legal_swaps"] == sum(distributions["all"].values())
    return {"counts": events, "degree_histograms": distributions,
            "swaps_permitting_18": sum(v for k, v in distributions["all"].items() if k <= TEST_SIZE),
            "first_witness": witness}


def main():
    cpu, wall, start = process_time(), perf_counter(), utc()
    controls = tiny_controls()
    packet, _ = load_eyes()
    cases = {scope: outcome(packet, trim, cpu + 300)
             for trim, scope in enumerate(("retained", "trimmed"))}
    save("transposition.json", {"prefix": PREFIX, "target_bank_size": TEST_SIZE,
                                "exhaustive_tiny": controls, "eyes": cases,
                                "utc_start": start, "utc_end": utc(),
                                "wall_seconds": perf_counter() - wall,
                                "process_seconds": process_time() - cpu})
    print({key: (row["counts"], row["swaps_permitting_18"]) for key, row in cases.items()})


if __name__ == "__main__":
    main()
