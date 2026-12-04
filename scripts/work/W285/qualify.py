"""Replay seeded signed control policies against exhaustive memberships."""

import hashlib
import itertools
import json
import random
import time

from census import PANEL_PAIRS, RESULTS, SIGN_MENU, census, register
from replay285 import replay_arm, verify_membership


def build_panel(arrows):
    rows = {}
    cells = {}
    for k, ((a, b), entries) in enumerate(zip(PANEL_PAIRS, arrows)):
        base = []
        aliases = []
        for i, (left, right, incidences) in enumerate(entries):
            pair = ((a, k * 100 + i), (b, k * 100 + i + 50))
            base.append(pair)
            cells[pair[0]], cells[pair[1]] = left, right
            if incidences == 2:
                # Reverse endpoints on the duplicate row to test canonicalization.
                aliases.append(pair[::-1])
        rows[10 + k] = base
        rows[20 + k] = aliases
    result = register(rows, cells)
    assert tuple(map(len, result)) == tuple(map(len, arrows))
    for actual, expected in zip(result, arrows):
        assert [(a, b, len(edge.origins)) for edge in actual for a, b in [edge.labels]] == expected
    return result


def positive(seed, case):
    rng = random.Random(seed)
    n = 7 + case % 3
    ones = rng.sample(range(n), (n + 1) // 2)
    classes = [sorted(set(range(n)) - set(ones)), sorted(ones)]
    signs = SIGN_MENU[case % 4]
    arrows = []
    erase = []
    for k, (a, b) in enumerate(PANEL_PAIRS):
        flags = dict(zip(("E4", "W4", "E5"), signs))
        parity = flags[a] ^ flags[b]
        entries = []
        for i in range(5 + case % 2):
            left = rng.randrange(n)
            right = rng.choice(classes[int(left in ones) ^ parity])
            entries.append((left, right, 2 if i == 0 else 1))
        # A legal pair of labels at a second coordinate must survive deletion of the first.
        entries.append((*entries[0][:2], 1))
        if case >= 4 and (case % 3 == k or case >= 9):
            first = rng.randrange(n)
            last = rng.choice(classes[int(first in ones) ^ parity ^ 1])
            erase.append(len(entries))
            entries.append((first, last, 2))
        else:
            erase.append(-1)
        arrows.append(entries)
    buckets = build_panel(arrows)
    dropped_incidences = verify_membership(buckets, signs, erase, ones, (n + 1) // 2)
    assert dropped_incidences == 2 * sum(i != -1 for i in erase)
    return n, buckets, {"known_signs": signs, "known_ones": sorted(ones), "known_erasure": erase}


def negative(seed, case):
    rng = random.Random(seed)
    n = 8
    labels = rng.sample(range(n), n)
    # All panel signs are forced equal by two distinct self-comparisons per bucket.
    arrows = [[(labels[k], labels[k], 2), (labels[k], labels[k], 1)] for k in range(3)]
    pieces = [labels[:5]] if case < 6 else [labels[:3], labels[3:6], labels[6:]]
    for segment in pieces:
        for left, right in zip(segment, segment[1:]):
            bucket = rng.choice(arrows)
            # Two distinct coordinates carry the same equality. One erasure cannot remove it.
            bucket.extend([(left, right, 2), (right, left, 1)])
    return n, build_panel(arrows), {"forced_groups": [sorted(x) for x in pieces]}


def direct_oracle(buckets, n):
    """Enumerate all label memberships first and derive allowed deletions from violations."""
    catalog = [tuple(range(-1, len(bucket))) for bucket in buckets]
    for signs in SIGN_MENU:
        bits_by_policy = dict.fromkeys(itertools.product(*catalog), 0)
        required = {panel: signs[i] for i, panel in enumerate(("E4", "W4", "E5"))}
        for member_bits in range(1 << n):
            one_count = bin(member_bits).count("1")
            choices = []
            for bucket, policies in zip(buckets, catalog):
                violated = []
                for i, edge in enumerate(bucket):
                    corrected = [(member_bits >> glyph & 1) ^ required[cell[0]]
                                 for glyph, cell in zip(edge.labels, edge.coordinates)]
                    if corrected[0] != corrected[1]:
                        violated.append(i)
                if len(violated) > 1:
                    break
                choices.append(violated or policies)
            else:
                for policy in itertools.product(*choices):
                    bits_by_policy[policy] |= 1 << one_count
        yield bits_by_policy


def expected_table(n, oracle_table, primary):
    for expected, result in zip(oracle_table, primary):
        digest = hashlib.sha256()
        fit = 0
        for spectrum in expected.values():
            digest.update(spectrum.to_bytes((n + 8) // 8, "little"))
            fit += bool(spectrum & (1 << ((n + 1) // 2)))
        assert digest.hexdigest() == result["spectrum_sha256"]
        assert fit == sum(row[2] for row in result["by_deletion_mask"])
        assert result["complete"]
    return sum(len(arm) for arm in oracle_table)


def explicit_counterexample():
    arrows = ([(0, 0, 1), (0, 0, 2), (0, 1, 1), (0, 1, 2), (1, 2, 1), (1, 2, 1), (6, 7, 1)],
              [(0, 0, 1), (0, 0, 2), (2, 3, 1), (2, 3, 2)],
              [(0, 0, 1), (0, 0, 2), (3, 4, 1), (3, 4, 2)])
    buckets = build_panel(arrows)
    local_counts = []
    for k in range(3):
        local = tuple(bucket if i == k else () for i, bucket in enumerate(buckets))
        [even, *_] = direct_oracle(local, 8)
        assert all(bits & (1 << 4) for bits in even.values())
        local_counts.append(len(even))
    full = census(buckets, 8, 4)
    checked = expected_table(8, list(direct_oracle(buckets, 8)), full)
    replay_arm(buckets, full, 8, 4)
    assert sum(mask[2] for sign in full for mask in sign["by_deletion_mask"]) == 0
    return {"each_bucket_alone_even_feasible_policies": local_counts, "joint_policies": checked,
            "joint_feasible": 0, "locked_five_label_component": [0, 1, 2, 3, 4]}


def main():
    started = time.process_time()
    cases = []
    for i in range(24):
        seed = 28500 + i
        if i < 12:
            n, buckets, planted = positive(seed, i)
        else:
            n, buckets, planted = negative(seed, i - 12)
        desired = (n + 1) // 2
        primary = census(buckets, n, desired)
        oracle = list(direct_oracle(buckets, n))
        policies = expected_table(n, oracle, primary)
        replay_arm(buckets, primary, n, desired)
        if i < 12:
            proof = oracle[SIGN_MENU.index(planted["known_signs"])][tuple(planted["known_erasure"])]
            assert proof & (1 << desired)
        else:
            assert all(not bits & (1 << desired) for signs in oracle for bits in signs.values())
            assert all(oracle[0].values()) and all(not bits for signs in oracle[1:] for bits in signs.values())
        totals = [sum(mask[c] for sign in primary for mask in sign["by_deletion_mask"]) for c in range(3)]
        cases.append({"seed": seed, "n": n, "policies": policies, "parity_capacity_fit": totals, **planted})
    result = {"cases": cases, "joint_policies": sum(case["policies"] for case in cases),
              "counterexample": explicit_counterexample(), "cpu_seconds": time.process_time() - started}
    (RESULTS / "qualification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key != "cases"}))


if __name__ == "__main__":
    main()
