"""Enumerate the complete boundary-restoration frontier of the trimmed repairs."""

import itertools
import json
import time
from collections import Counter

from census import RESULTS, capacity_bits
from replay285 import components, count_memberships, make_graph, physical, physical_buckets, verify_membership


N = 83
DESIRED = 42
ROWS = tuple(range(10, 19))
EMPTY = (0,) * 18


def orientations(groups, desired):
    remaining = [0] * (len(groups) + 1)
    remaining[-1] = 1
    for i in range(len(groups) - 1, -1, -1):
        a, b = groups[i]
        remaining[i] = (remaining[i + 1] << len(a)) | (remaining[i + 1] << len(b))

    def pick(i, left, membership):
        if i == len(groups):
            assert left == 0
            yield membership
            return
        for side in groups[i]:
            next_left = left - len(side)
            if next_left >= 0 and remaining[i + 1] & (1 << next_left):
                bits = sum(1 << item for item in side)
                yield from pick(i + 1, next_left, membership | bits)

    yield from pick(0, desired, 0)


def addition_sequences(legs):
    return tuple(side for leg in ROWS for side in (legs[leg][:4][::-1], legs[leg][-4:]))


def satisfied(pair, bits, signs, dropped, cells):
    if pair in dropped:
        return True
    by_panel = dict(zip(("E4", "W4", "E5"), signs))
    a, b = pair
    a_side = (bits >> cells[a] & 1) ^ by_panel[a[0]]
    b_side = (bits >> cells[b] & 1) ^ by_panel[b[0]]
    return a_side == b_side


def replay_profiles(buckets, solved, tails, cells, outer, deadline):
    cases = []
    profiles = Counter()
    proofs = {}
    independently_addable = set()
    seen = 0
    for sign_row in solved:
        signs = sign_row["signs"]
        assert sign_row["matches_primary"]
        graph = make_graph(buckets, signs, N)
        for fit in sign_row["all_feasible_policies"]:
            policy = fit["indices"]
            removed = frozenset(buckets[k][j].coordinates for k, j in enumerate(policy) if j >= 0)
            assert len(removed) == 3
            groups = components(graph, policy)
            assert groups is not None
            assert count_memberships(groups, DESIRED) == fit["memberships"]
            seen_memberships = set()
            local = Counter()
            for membership in orientations(groups, DESIRED):
                if time.process_time() >= deadline or seen >= 100_000:
                    return None
                assert membership not in seen_memberships
                seen_memberships.add(membership)
                assert len(seen_memberships) <= fit["memberships"]
                profile = tuple(sum(1 for _ in itertools.takewhile(
                    lambda pair: satisfied(pair, membership, signs, removed, cells), tail)) for tail in tails)
                selected = [a for a in range(N) if membership & (1 << a)]
                verify_membership(buckets, signs, policy, selected, DESIRED)
                independently_addable.update(pair for pair in outer
                                               if satisfied(pair, membership, signs, removed, cells))
                local[profile] += 1
                proofs.setdefault(profile, {"removed": sorted(removed), "ones": selected, "signs": signs})
                seen += 1
            assert len(seen_memberships) == fit["memberships"]
            cases.append({"signs": signs, "removed": sorted(removed), "memberships": len(seen_memberships),
                          "profile_counts": sorted(local.items())})
            profiles.update(local)
    return cases, profiles, proofs, independently_addable


def covers(left, right):
    return all(a >= b for a, b in zip(left, right))


def added(tails, profile):
    return {pair for chunk, count in zip(tails, profile) for pair in chunk[:count]}


def capacity_replay(cells, fixed, scopes):
    results = []
    for scope in scopes:
        compatible = []
        for case in fixed:
            discarded = {tuple(tuple(cell) for cell in pair) for pair in case["removed"]}
            sign = dict(zip(("E4", "W4", "E5"), case["signs"]))
            arrows = ((cells[p], cells[q], sign[p[0]] ^ sign[q[0]]) for p, q in scope - discarded)
            compatible.append(bool(capacity_bits(arrows, N) & (1 << DESIRED)))
        results.append(compatible)
    return results


def main():
    started = time.process_time()
    replay = json.loads((RESULTS / "replay_trim4.json").read_text())
    legs, cells = physical.leg_pairs(), physical.physical_labels()
    buckets = physical_buckets(legs, cells, 4)
    tails = addition_sequences(legs)
    base = {comparison.coordinates for bucket in buckets for comparison in bucket}
    outer = sorted(set(itertools.chain.from_iterable(tails)) - base)
    frontier = replay_profiles(buckets, replay["census"], tails, cells, outer, started + 90)
    if frontier is None:
        record = {"complete": False, "cpu_seconds": time.process_time() - started}
        (RESULTS / "endpoints.json").write_text(json.dumps(record) + "\n")
        print(json.dumps(record))
        return
    cases, profiles, proofs, independently_addable = frontier
    maximal = sorted(profile for profile in profiles if not any(
        other != profile and covers(other, profile) for other in profiles))
    winners = [base | added(tails, profile) for profile in maximal]
    neighbors = set()
    for profile in maximal:
        for i, count in enumerate(profile):
            if count < 4:
                raised = list(profile)
                raised[i] += 1
                neighbors.add(tuple(raised))
    adjacent_extensions = [base | added(tails, profile) for profile in sorted(neighbors)]
    assert all(any(row) for row in capacity_replay(cells, cases, winners))
    assert not any(any(row) for row in capacity_replay(cells, cases, adjacent_extensions))
    singleton = capacity_replay(cells, cases, [base | {pair} for pair in outer])
    possible_coordinates = {pair for pair, row in zip(outer, singleton) if any(row)}
    assert possible_coordinates == independently_addable
    assert (set.union(*(added(tails, profile) for profile in maximal)) - base) <= possible_coordinates
    uniform = capacity_replay(cells, cases, [base | added(tails, (4 - trim,) * len(EMPTY)) for trim in range(5)])
    assert [any(row) for row in uniform] == [any(covers(profile, (4 - trim,) * len(EMPTY)) for profile in maximal)
                                             for trim in range(5)]
    facts = [{"profile": profile, "count_realizing_exact_profile": profiles[profile],
              "unique_added": len(scope - base), "added_incidences": sum(profile), "example": proofs[profile]}
             for profile, scope in zip(maximal, winners)]
    payload = {"complete": True, "cpu_seconds": time.process_time() - started, "policies": cases,
               "end_order": [[leg, side] for leg in ROWS for side in ["left", "right"]],
               "number_of_memberships": sum(profiles.values()), "maximal_profiles": facts,
               "lower_than_maximal_profiles": len(profiles) - len(maximal),
               "immediate_upward_vectors_replayed": len(neighbors), "uniform_trim_feasible_by_policy": uniform,
               "distinct_outer_coordinates": len(outer), "can_be_restored_alone": sorted(possible_coordinates),
               "cannot_be_restored_alone": [pair for pair in outer if pair not in possible_coordinates]}
    (RESULTS / "endpoints.json").write_text(json.dumps(payload, separators=(",", ":")) + "\n")
    print(json.dumps({key: value for key, value in payload.items() if key != "policies"}))


if __name__ == "__main__":
    main()
