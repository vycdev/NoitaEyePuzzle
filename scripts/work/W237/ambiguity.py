"""Enumerate two-class replacements and normalized starts for the Eye witness."""

from argparse import ArgumentParser
from collections import Counter
from itertools import combinations, product
import json
import time

from certify import OffsetOracle, csv_bodies, physical_frame
from model import CAP, K, N, OUT
from replay import signature, spread_at_prefixes, verify_witness
from run import write


def partitions(union):
    first, *others = union
    for size in range(max(1, len(union) - CAP), min(CAP, len(union) - 1) + 1):
        for chosen in combinations(others, size - 1):
            left = (first, *chosen)
            right = tuple(a for a in others if a not in chosen)
            yield left, right


def vectors(body, group, lead):
    projected = tuple(label for label in body if label in group)
    return [offset for offset in product(range(lead + 1), repeat=len(group))
            if min(offset) == 0 and spread_at_prefixes(projected, group, offset) <= lead]


def clique_replay(bodies, labels):
    edges = Counter()
    for a, b in combinations(labels, 2):
        for panel, body in enumerate(bodies):
            current = low = high = 0
            for glyph in body:
                current += int(glyph == a) - int(glyph == b)
                low, high = min(low, current), max(high, current)
            if high - low > 2:
                edges[panel] += 1
                break
        else:
            raise AssertionError((a, b))
    return dict(edges)


def replacement_menu(bodies, witness, oracle):
    groups = [tuple(group) for group, _, _ in witness]
    orig_lead = {tuple(group): lead for group, lead, _ in witness}
    base_relaxed = {tuple(group) for group, lead, _ in witness if lead == 2}
    base_ids = set().union(*map(set, base_relaxed))
    global_alternatives = set()
    by_mode = Counter()
    representatives = {}
    tested = 0

    def threshold(group):
        if oracle.fits(1, group):
            return 1
        return 2 if oracle.fits(2, group) else 3

    for a, b in combinations(groups, 2):
        oracle.check_time()
        union = tuple(sorted((*a, *b)))
        for left, right in partitions(union):
            if {left, right} == {a, b}:
                continue
            tested += 1
            thresholds = (threshold(left), threshold(right))
            if max(thresholds) > 2 or thresholds.count(2) != (orig_lead[a], orig_lead[b]).count(2):
                continue
            other = tuple(sorted((left, right, *(group for group in groups if group not in (a, b)))))
            if other in global_alternatives:
                continue
            global_alternatives.add(other)
            relaxed = set(base_relaxed) - {a, b}
            relaxed.update(group for group, lead in zip((left, right), thresholds) if lead == 2)
            relaxed_ids = set().union(*map(set, relaxed))
            change = "same" if relaxed == base_relaxed else "regrouped" if relaxed_ids == base_ids else "different"
            feature = len(relaxed_ids), change
            by_mode[feature] += 1
            if feature not in representatives:
                representatives[feature] = other, relaxed
    checks = []
    for (count, change), (classes, relaxed) in sorted(representatives.items()):
        selected = []
        for group in classes:
            lead = 2 if group in relaxed else 1
            selected.append((group, lead, [vectors(body, group, lead)[0] for body in bodies]))
        cert = verify_witness(bodies, selected, N, K, 3, CAP)
        assert cert["exceptions"] == 3
        checks.append({"exception_labels": count, "exception_membership": change,
                       "replay": cert, "witness": selected})
    return {"class_pairs": K * (K - 1) // 2, "tested": tested, "different_legal_partitions": len(global_alternatives),
            "alternative_buckets": {f"{count}/{change}": n for (count, change), n in sorted(by_mode.items())},
            "replayed_representatives": checks}


def main():
    parser = ArgumentParser()
    parser.add_argument("--utc", required=True, help="UTC from date -u")
    args = parser.parse_args()
    start = time.process_time()
    bodies = csv_bodies()
    frame = physical_frame(bodies)
    data = json.loads((OUT / "relaxed_eye_3.json").read_text())
    assert data["signature"] == signature(bodies)
    witness = data["decisions"]["3"]["witness"]
    verified = {ceiling: verify_witness(bodies, witness, N, K, ceiling, CAP) for ceiling in (3, 4)}
    oracle = OffsetOracle(bodies, N, start + 35)
    primary = json.loads((OUT / "eye.json").read_text())
    largest = max(primary["clique_witnesses"], key=len)
    assert len(largest) - 2 * (CAP - 1) > K
    clique = clique_replay(bodies, largest)
    assert sum(clique.values()) == len(largest) * (len(largest) - 1) // 2

    vectors_check = {1: Counter(), 2: Counter()}
    nonzero_starts = Counter()
    shared_start = Counter()
    for group, lead, old_offsets in witness:
        common = set()
        for panel, (body, previous) in enumerate(zip(bodies, old_offsets, strict=True)):
            possible = vectors(body, tuple(group), lead)
            assert tuple(previous) in possible
            vectors_check[lead][len(possible)] += 1
            nonzero_starts[lead] += int(any(previous))
            common = set(possible) if panel == 0 else common.intersection(possible)
        shared_start[lead] += bool(common)
    alternate = replacement_menu(bodies, witness, oracle)
    receipt = {"utc": args.utc, "frame": frame, "signature": signature(bodies),
               "original_witness_replays": verified, "clique_size": len(largest), "clique_pairs_by_body": clique,
               "two_exceptions_class_floor": len(largest) - 2 * (CAP - 1),
               "offset_options_histogram_by_lead": {lead: dict(hist) for lead, hist in vectors_check.items()},
               "supplied_nonzero_starts": dict(nonzero_starts), "classes_with_a_shared_vector": dict(shared_start),
               "alternatives": alternate, "cpu_seconds": round(time.process_time() - start, 6)}
    write("ambiguity_eye", receipt)
    print("minimum", 3, "alternatives", alternate["different_legal_partitions"],
          "by mode", alternate["alternative_buckets"], "seconds", receipt["cpu_seconds"], flush=True)


if __name__ == "__main__":
    main()
