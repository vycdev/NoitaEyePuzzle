"""Literal split replay for the promising W267 free-origin profiles."""

import json
import time
from collections import defaultdict
from itertools import combinations

from free_exposure import audit_pairs, independent_bound, rows_and_dependencies
from origins import origins_menu
from replay import OUT, PERIODS, eye_records, physical_bodies, read, sha, utc


def index_atlas(atlas, pupils):
    endpoints = defaultdict(set)
    center_edges = defaultdict(set)
    unique_center = set()
    for name, a, b in atlas:
        i = int(name[1:]) - 1
        endpoints[i].update((a, b))
        if all(pupils[u][t][-1] == 0 for u, t in (a, b)):
            center_edges[i].add((a, b))
            unique_center.add((a, b))
    return endpoints, center_edges, sorted(unique_center)


def all_splits(indexed, frames, origins, period, suppliers, deadline):
    endpoints, center_edges, unique = indexed
    capable = [i for i in range(18) if any(mask & (1 << i) for mask in suppliers)]
    phases = {(u, t): (t + origins[u]) % period for a, b in unique for u, t in (a, b)}
    keys = {(a, b): (phases[a], phases[b], frames[a[0]][a[1]]) for a, b in unique}
    diagonal = [edge for edge in unique if phases[edge[0]] == phases[edge[1]]]
    visited = 0
    best = (-1, -1)
    for n in range(1, len(capable) + 1):
        for training in combinations(capable, n):
            consumed = set().union(*(endpoints[i] for i in training))
            known = {keys[edge] for i in training for edge in center_edges[i]}
            equal = sum(a not in consumed and b not in consumed for a, b in diagonal)
            mapped = sum(a not in consumed and b not in consumed and keys[a, b] in known for a, b in unique)
            best = max(best, (min(equal, mapped), equal + mapped))
            visited += 1
            if best[0] >= 8:
                return True, best, visited
            if visited % 1024 == 0 and time.monotonic() > deadline:
                raise TimeoutError("literal split replay exceeded 240 seconds")
    return False, best, visited


def main():
    started, tick = utc(), time.monotonic()
    target = read("free_exposure.json")
    atlas = eye_records()
    frames, pupils = physical_bodies()
    namespace = sorted({u for _, a, b in atlas for u, _ in (a, b)})
    rows = rows_and_dependencies(atlas, pupils, frames)
    indexed = index_atlas(atlas, pupils)
    assert len(rows) == len(indexed[2]) == target["both_center_edges"]
    summary = {}
    for p in PERIODS:
        comparisons = audit_pairs(rows, p)
        decisions = {}
        promising = successes = tried = 0
        best = (-1, -1)
        for i, origin in enumerate(origins_menu(namespace, p)):
            diagonals, suppliers = independent_bound(rows, comparisons, origin, p)
            if min(sum(diagonals), sum(bool(s) for s in suppliers)) >= 8:
                promising += 1
                profile = diagonals, suppliers
                if profile not in decisions:
                    passed, attainable, splits = all_splits(indexed, frames, origin, p, suppliers, tick + 240)
                    decisions[profile] = passed
                    best = max(best, attainable)
                    tried += splits
                successes += decisions[profile]
            if i % 1024 == 0 and time.monotonic() - tick > 240:
                raise TimeoutError("phase profile replay exceeded 240 seconds")
        expected = target["periods"][str(p)]
        assert promising == expected["counts"]["both_floors_upper_bound"]
        assert len(decisions) == expected["profiles_examined_for_joint_split"]
        assert successes == expected["counts"].get("origins_with_joint_split", 0)
        if successes == 0:
            assert tried == expected["counts"].get("training_splits_checked", 0)
        summary[p] = {"origin_profiles": len(decisions), "training_sets": tried, "origins_with_joint_split": successes,
                      "best_joint_score_among_examined_profiles": best}
    result = {"started": started, "original_sha256": sha(OUT / "free_exposure.json"), "periods": summary,
              "finished": utc(), "seconds": time.monotonic() - tick}
    (OUT / "free_exposure_replay.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
