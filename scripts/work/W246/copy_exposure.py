"""Exact distinct-pair coverage of locally compatible registered rows."""

import itertools
import json
import time

from copy_tolerance import CAP, Exhausted, Tolerance
from copy_transport import ORDERS, checked_obstruction, union_check
from model import BODY_NAMES, OUT, load_atlas
from run import canonical_eyes


class Exposure(Tolerance):
    def minimize(self, rows):
        selected = sum(1 << row for row in rows)
        edges = [edge for key, edge in self.edges.items() if self.membership[key] & selected]

        def search(active, spent, omitted, quota, failed):
            self.nodes += 1
            if self.nodes > CAP:
                raise Exhausted
            history = frozenset(omitted)
            if history in failed:
                return None
            contradiction = checked_obstruction(active, self.order)
            if contradiction is None:
                return sorted(history)
            if quota:
                for key in dict.fromkeys(edge[-1] for edge in contradiction["edges"]):
                    charge = self.membership[key] & selected
                    if charge & spent:
                        continue
                    finding = search(
                        [edge for edge in active if edge[-1] != key],
                        spent | charge, (*omitted, key), quota - 1, failed
                    )
                    if finding is not None:
                        return finding
            failed.add(history)
            return None

        for quota in range(len(rows) + 1):
            omissions = search(edges, 0, (), quota, set())
            if omissions is not None:
                return len(edges), omissions
        return None

    def audit_minimum(self, rows, omitted):
        mask = sum(1 << row for row in rows)
        keys = [key for key, membership in self.membership.items() if membership & mask]
        seen = 0
        for width in range(len(omitted)):
            for cut in itertools.combinations(keys, width):
                charge = 0
                for key in cut:
                    here = mask & self.membership[key]
                    if here & charge:
                        break
                    charge |= here
                else:
                    seen += 1
                    edges = [self.edges[key] for key in keys if key not in cut]
                    assert not union_check(edges, self.order)
        return seen


def optimize(eyes, windows, order, expected):
    tester = Exposure(eyes, windows, order)
    pairs = set()
    retained = []
    biggest = 0
    passing = [0] * (len(windows) + 1)
    passing[0] = 1

    def consider(rows, profile):
        nonlocal biggest
        total, omitted = profile
        assert tester.valid_witness(rows, omitted)
        passing[len(rows)] += 1
        score = total - len(omitted)
        if score > biggest:
            biggest = score
            retained.clear()
        if score == biggest:
            retained.append((rows, total, omitted))

    def extend(rows):
        for j in range(rows[-1] + 1, len(windows)):
            if not all((i, j) in pairs for i in rows):
                continue
            group = (*rows, j)
            if len(group) < 3:
                extend(group)
                continue
            profile = tester.minimize(group)
            if profile:
                consider(group, profile)
                extend(group)

    try:
        for i in range(len(windows)):
            one = tester.minimize((i,))
            if one is not None:
                consider((i,), one)
        for group in itertools.combinations(range(len(windows)), 2):
            profile = tester.minimize(group)
            if profile is not None:
                pairs.add(group)
                consider(group, profile)
        for i in range(len(windows)):
            extend((i,))
    except Exhausted:
        return {"status": "UNKNOWN_cap", "nodes": CAP, "best_lower_bound": biggest}
    assert passing == expected

    winners = []
    for rows, total, omitted in retained:
        independently = tester.audit_minimum(rows, omitted)
        groups = {
            (BODY_NAMES[i], BODY_NAMES[j], b - a)
            for _, i, a, j, b, _ in (windows[row] for row in rows)
        }
        winners.append({
            "rows": [windows[row][0] for row in rows], "untrimmed_distinct": total,
            "omitted": [
                ((BODY_NAMES[i], u), (BODY_NAMES[j], v))
                for (i, u), (j, v) in omitted
            ],
            "distinct_panel_pair_displacement_groups": sorted(groups),
            "smaller_legal_omissions_rejected_by_replay": independently,
        })
    return {
        "status": "complete", "nodes": tester.nodes,
        "max_retained_pairs": biggest, "winners": winners, "passing_by_size": passing,
    }


def main():
    start = time.perf_counter()
    eyes, chart, _ = canonical_eyes()
    assert chart == list(range(83))
    prior = json.loads((OUT / "copy_tolerance.json").read_bytes())
    windows = load_atlas()
    cases = {
        order: optimize(eyes, windows, order, prior["eye"][str(order)]["passing_by_size"])
        for order in ORDERS
    }
    receipt = {"cases": cases, "node_cap": CAP, "runtime_seconds": time.perf_counter() - start}
    path = OUT / "copy_exposure.json"
    path.write_text(json.dumps(receipt, indent=2) + "\n")
    print(f"{path.name}  {receipt['runtime_seconds']:.3f}s")


if __name__ == "__main__":
    main()
