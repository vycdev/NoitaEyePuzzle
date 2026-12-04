"""Verify the strongest partial column registrations by permutation enumeration."""

import json
import signal
from collections import Counter
from itertools import combinations, permutations
from time import perf_counter

from column_chart_replay import TRACKS, build_blocks, conditioned, extract
from replay import independent_atlas, physical_bodies
from screen import OUTPUT, write_receipt
from shared_map_replay import replay_mask


def informative_pairs(first, second):
    a, left_distinct = first
    b, right_distinct = second
    aligned = [(col, lhs[1], rhs[1]) for col, (lhs, rhs) in enumerate(zip(a, b))
               if lhs[0] == rhs[0] and lhs[1]]
    good = min(left_distinct, right_distinct) >= 7 and len(set().union(
        *(lhs for _, lhs, _ in aligned))) >= 4
    discrete = sum(lhs[0] == rhs[0] and not lhs[1] for lhs, rhs in zip(a, b))
    return aligned, good, discrete


def exact(aligned, minimum):
    strongest = 0
    if len(aligned) < minimum:
        return strongest
    ordered = sorted(aligned, key=lambda match: -len(match[1]))
    for chart in permutations(TRACKS):
        hits = []
        for done, (_, left, right) in enumerate(ordered, 1):
            for a, b in left:
                # The two partitions have the same size profile at this point.
                new_a, new_b = chart[a], chart[b]
                if ((new_a, new_b) if new_a < new_b else (new_b, new_a)) not in right:
                    break
            else:
                hits.append(left)
            if len(hits) + len(ordered) - done < max(minimum, strongest + 1):
                break
        else:
            if sum(i != j for i, j in enumerate(chart)) < 3 or len(set().union(*hits)) < 4:
                continue
            strongest = max(strongest, len(hits))
            if strongest == len(aligned):
                return strongest
    return strongest


def passes_threshold(aligned, minimum):
    """Assign tracks while incrementally discarding incompatible columns."""
    if len(aligned) < minimum:
        return False
    pair_ids = tuple(combinations(TRACKS, 2))
    left = {pair: 0 for pair in pair_ids}
    right = left.copy()
    for column, (_, a, b) in enumerate(aligned):
        for pair in a:
            left[pair] |= 1 << column
        for pair in b:
            right[pair] |= 1 << column
    weighted = [sum(bin(mask).count("1") for pair, mask in left.items() if i in pair) for i in TRACKS]
    sources = sorted(TRACKS, key=lambda i: -weighted[i])
    mapping = {}
    incompatibility = {
        (a, b): x ^ y for a, x in left.items() for b, y in right.items()
    }

    def search(depth, occupied, live, moved):
        if moved + len(TRACKS) - depth < 3 or bin(live).count("1") < minimum:
            return False
        if sum(bool(chart & live) for chart in left.values()) < 4:
            return False
        if depth == len(TRACKS):
            return True
        i = sources[depth]
        for j in TRACKS:
            if occupied & (1 << j):
                continue
            usable = live
            for other, dest in mapping.items():
                p = (i, other) if i < other else (other, i)
                q = (j, dest) if j < dest else (dest, j)
                usable &= ~incompatibility[p, q]
            mapping[i] = j
            if search(depth + 1, occupied | (1 << j), usable, moved + (i != j)):
                return True
            del mapping[i]
        return False

    return search(0, 0, (1 << len(aligned)) - 1, 0)


def witness(blocks, match):
    s, t = match["starts"]
    first, second = blocks[s], blocks[t]
    choice = match["mapping"]
    assert sorted(choice) == list(TRACKS) and sum(i != j for i, j in enumerate(choice)) >= 3
    kept = []
    trivial = 0
    evidence = []
    for col, ((_, left), (_, right)) in enumerate(zip(first[0], second[0])):
        moved = {(min(choice[i], choice[j]), max(choice[i], choice[j])) for i, j in left}
        if moved == right and left:
            kept.append(col)
            evidence.append(left)
        elif not left and not right:
            trivial += 1
    assert kept == match["kept_collision_columns"]
    assert len(kept) == match["informative"] and len(kept) + trivial == match["all_retained"]
    assert len(set().union(*evidence)) >= 4
    assert min(first[1], second[1]) >= 7


def main():
    signal.alarm(900)
    began = perf_counter()
    receipt = json.loads((OUTPUT / "informative.json").read_text())
    bodies = physical_bodies()
    catalogue = independent_atlas()
    lags = {abs(t - s) for _, _, s, _, _, t, _ in catalogue}
    columns = extract(bodies)
    blocks = build_blocks(columns)
    groups = {arm: [] for arm in ("atlas", "absent")}
    for s, t in combinations(blocks, 2):
        groups["atlas" if t - s in lags else "absent"].append((s, t))
    proven = {}
    for arm, pairs in groups.items():
        best = receipt["max_informative"][arm]
        tested = 0
        bounds = Counter()
        winning_locations = set()
        for s, t in pairs:
            aligned, legal, _ = informative_pairs(blocks[s], blocks[t])
            bounds[str(len(aligned))] += 1
            if legal and len(aligned) >= max(1, best):
                tested += 1
                score = exact(aligned, max(1, best))
                assert score <= best
                assert passes_threshold(aligned, max(1, best)) == bool(score)
                if score == best and score:
                    winning_locations.add((s, t))
        assert bounds == receipt["profile_upper_bounds"][arm]
        assert {tuple(row["starts"]) for row in receipt["witnesses"][arm]} == winning_locations
        for row in receipt["witnesses"][arm]:
            witness(blocks, row)
        proven[arm] = {"brute_permutation_problems": tested, "winning_start_pairs": len(winning_locations)}
    tail_replayed = {}
    if receipt["exploratory_bar_met"]:
        minimum = receipt["max_informative"]["atlas"]
        for name, scores in receipt["nulls"].items():
            exceed = 0
            for case, score in enumerate(scores):
                if name == "atlas_masked":
                    packet, _ = replay_mask(catalogue, bodies, case)
                    sampled = extract(packet)
                else:
                    sampled = conditioned(columns, case)
                kept = build_blocks(sampled)
                a_witness = False
                for s, t in groups["atlas"]:
                    aligned, legal, _ = informative_pairs(kept[s], kept[t])
                    if legal and passes_threshold(aligned, minimum):
                        a_witness = True
                        break
                assert a_witness == (score >= minimum)
                exceed += a_witness
            assert receipt["tails"][name]["numerator"] == 1 + exceed
            tail_replayed[name] = len(scores)
    write_receipt("informative_replay.json", {
        "eye_replay": proven, "threshold_crossing_nulls_replayed": tail_replayed,
        "elapsed_seconds": perf_counter() - began,
    })
    signal.alarm(0)


if __name__ == "__main__":
    main()
