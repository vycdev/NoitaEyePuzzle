"""Independent integer-bound, residual-cut, and physical-framing replay."""

from argparse import ArgumentParser
from collections import Counter
from functools import lru_cache
from itertools import combinations
import json
import sys
import time

from replay import LENGTHS, NAMES, OUT, ROOT, csv_bodies, signature, verify_row

sys.path.insert(0, str(ROOT / "scripts/work/W213"))
from audit import shuffle_again


def physical_frame(bodies):
    sys.path.insert(0, str(ROOT / "scripts"))
    from corpus import load, triangles

    data = load()
    assert tuple(data) == NAMES
    rebuilt = tuple(tuple(triangle["value"] for triangle in triangles(data[name]["rows"]))
                    for name in NAMES)
    assert tuple(map(len, rebuilt)) == tuple(n + 1 for n in LENGTHS)
    assert all(list(body) == data[name]["values"] for name, body in zip(NAMES, rebuilt))
    assert tuple(body[1:] for body in rebuilt) == bodies
    return {"raw_cells": sum(map(len, rebuilt)), "body_cells": sum(map(len, bodies))}


class OffsetOracle:
    """Pair-projected maxima and independent finite-domain offset search."""

    def __init__(self, bodies, n, deadline):
        self.n = n
        self.deadline = deadline
        rows = []
        for body in bodies:
            positions = [[] for _ in range(n)]
            for index, label in enumerate(body):
                positions[label].append((index, label))
            top = [[0] * n for _ in range(n)]
            for a, b in combinations(range(n), 2):
                counts = 0
                for _, label in sorted(positions[a] + positions[b]):
                    counts += 1 if label == a else -1
                    top[a][b] = max(top[a][b], counts)
                    top[b][a] = max(top[b][a], -counts)
            rows.append(top)
        self.matrices = rows
        self.evaluations = 0
        self.pair_leads = [[max((m[a][b] + m[b][a] + 1) // 2 for m in rows)
                            for b in range(n)] for a in range(n)]

    def check_time(self):
        if time.process_time() >= self.deadline:
            raise TimeoutError("replay CPU cap")

    @lru_cache(maxsize=60_000)
    def fits(self, lead, block):
        self.evaluations += 1
        if self.evaluations % 128 == 0:
            self.check_time()
        if len(block) <= 1:
            return True
        if any(self.pair_leads[a][b] > lead for a, b in combinations(block, 2)):
            return False
        if len(block) == 2:
            return True
        for counts in self.matrices:
            previous = []

            def assign():
                j = len(previous)
                if j == len(block):
                    return True
                a = block[j]
                lo, hi = 0, lead
                for b, value in zip(block[:j], previous):
                    lo = max(lo, value + counts[b][a] - lead)
                    hi = min(hi, value + lead - counts[a][b])
                for value in range(lo, hi + 1):
                    previous.append(value)
                    found = assign()
                    previous.pop()
                    if found:
                        return True
                return False

            if not assign():
                return False
        return True

    def prove_capacity(self, lead, weights, max_weight, cap):
        """Check all classes that could exceed max_weight by weight alone."""
        assert len(weights) == self.n
        positive = tuple(sorted((a for a in range(self.n) if weights[a] > 0),
                                key=lambda a: (-weights[a], -a)))
        assert all(weight <= max_weight for weight in weights)
        if not positive:
            return {"search_nodes": 0, "heavier_checked_by_size": {}}
        visits = 0
        tested = Counter()

        def exempt_from_overweight(group, total, candidates):
            nonlocal visits
            visits += 1
            if visits % 128 == 0:
                self.check_time()
            if total > max_weight:
                block = tuple(sorted(group))
                tested[len(block)] += 1
                assert not self.fits(lead, block), (lead, block, total, max_weight)
                return
            remaining = cap - len(group)
            if not remaining:
                return
            for index, a in enumerate(candidates):
                if total + sum(weights[v] for v in candidates[index:index + remaining]) <= max_weight:
                    break
                suffix = tuple(v for v in candidates[index + 1:] if self.pair_leads[a][v] <= lead)
                exempt_from_overweight((*group, a), total + weights[a], suffix)

        exempt_from_overweight((), 0, positive)
        return {"search_nodes": visits, "heavier_checked_by_size": dict(tested)}

    def replay_leftover(self, remaining, e, cap):
        @lru_cache(maxsize=None)
        def search(labels, k):
            self.check_time()
            if k == 0:
                return not labels
            if not k <= len(labels) <= k * cap:
                return False
            a, *tail = labels
            for width in range(max(1, len(labels) - (k - 1) * cap),
                               min(cap, len(labels) - k + 1) + 1):
                for rest in combinations(tail, width - 1):
                    group = (a, *rest)
                    if self.fits(2, group) and search(tuple(v for v in tail if v not in rest), k - 1):
                        return True
            return False

        assert not search(tuple(remaining), e), (remaining, e)
        return search.cache_info().currsize


def replay_weight_row(bodies, row, deadline):
    assert row["signature"] == signature(bodies)
    oracle = OffsetOracle(bodies, 83, deadline)
    output = {"strict": None, "mixed": None}
    cert = row["strict"]
    if cert is not None:
        assert sum(cert["weights"]) == cert["total"]
        assert cert["max_strict"] > 0
        assert -(-cert["total"] // cert["max_strict"]) == cert["minimum_strict_classes"]
        verify = oracle.prove_capacity(1, cert["weights"], cert["max_strict"], 5)
        output["strict"] = {"bound": cert["minimum_strict_classes"], **verify}
    cert = row["mixed"]["certificate"]
    if cert is not None:
        w, p, scale = cert["weights"], cert["class_price"], cert["scale"]
        assert scale == 1_000_000
        assert cert["max_strict"] + p <= 0 and cert["max_broad"] + p <= scale
        assert sum(w) + 27 * p == cert["scaled_lower"]
        assert -(-cert["scaled_lower"] // scale) == cert["minimum_exceptions"]
        broad = cert["maximizing_broad_class"]
        assert sum(w[a] for a in broad) == cert["max_broad"]
        assert oracle.fits(2, tuple(broad))
        strict_result = oracle.prove_capacity(1, w, cert["max_strict"], 5)
        broad_result = oracle.prove_capacity(2, w, cert["max_broad"], 5)
        output["mixed"] = {"bound": cert["minimum_exceptions"],
                           "strict_pricing": strict_result, "broad_pricing": broad_result}
    OffsetOracle.fits.cache_clear()
    return output


def replay_packing_row(bodies, row, deadline):
    output = verify_row(bodies, row)
    oracle = OffsetOracle(bodies, 83, deadline)
    output["residual_cuts"] = {}
    for e, result in row["decisions"].items():
        output["residual_cuts"][e] = [oracle.replay_leftover(loose, int(e), 5)
                                      for loose in result["leftover_cuts"]]
    OffsetOracle.fits.cache_clear()
    return output



def replay_relaxed_row(bodies, row, deadline):
    output = verify_row(bodies, row)
    oracle = OffsetOracle(bodies, 83, deadline)
    output["weight_cuts"] = {}
    initial = row["initial_weight"]
    if initial is not None:
        assert sum(initial["weights"]) == initial["total"]
        output["initial_weight"] = oracle.prove_capacity(
            1, initial["weights"], initial["max_strict"], 5
        )
    for e, result in row["decisions"].items():
        if row.get("loose_count") is not None and result["grade"] == "SAT":
            assert sum(len(group) for group, lead, _ in result["witness"] if lead == 2) <= row["loose_count"]
        checked = []
        rejected = [record["relaxed"] for record in result["rounds"]
                    if record.get("strict") == "WEIGHT_REFUTED"]
        for cert, groups in zip(result["weight_cuts"], rejected, strict=True):
            w, maximum, total = cert["weights"], cert["max_strict"], cert["total"]
            assert sum(w) == total and total > (27 - int(e)) * maximum
            assert all(w[a] == 0 for group in groups for a in group)
            checked.append(oracle.prove_capacity(1, w, maximum, 5))
        output["weight_cuts"][e] = checked
    OffsetOracle.fits.cache_clear()
    return output



def replay_reduced_row(bodies, row, deadline):
    output = verify_row(bodies, row)
    oracle = OffsetOracle(bodies, 83, deadline)
    full = row["arms"]["full"]
    output["residual_cuts"] = []
    if full is not None:
        for loose in full.get("leftover_cuts", []):
            assert len(loose) == 14 and len(set(loose)) == 14
            output["residual_cuts"].append(oracle.replay_leftover(loose, 3, 5))
    OffsetOracle.fits.cache_clear()
    return output


def replay_strict_catalog(bodies, row, deadline):
    assert row["signature"] == signature(bodies)
    oracle = OffsetOracle(bodies, 83, deadline)
    current = {(a,) for a in range(83)}
    counts = {1: len(current)}
    for size in range(2, 6):
        expanded = set()
        for block in current:
            oracle.check_time()
            for a in range(block[0]):
                item = (a, *block)
                if all(item[:i] + item[i + 1:] in current for i in range(1, size)):
                    if oracle.fits(1, item):
                        expanded.add(item)
        counts[size] = len(expanded)
        current = expanded
    assert {str(size): count for size, count in counts.items()} == row["strict_columns_by_size"]
    assert sum(oracle.pair_leads[a][b] > 1 for a, b in combinations(range(83), 2)) == row["forbidden_pairs"]["1"]
    assert sum(oracle.pair_leads[a][b] > 2 for a, b in combinations(range(83), 2)) == row["forbidden_pairs"]["2"]
    OffsetOracle.fits.cache_clear()
    return {"columns_by_size": counts, "finite_offset_evaluations": oracle.evaluations}


def main():
    parser = ArgumentParser()
    parser.add_argument("arm", choices=("packing", "weights", "relaxed", "tight", "reduced", "catalog"))
    parser.add_argument("--utc", required=True, help="UTC from date -u")
    args = parser.parse_args()
    start = time.process_time()
    eyes = csv_bodies()
    frame = physical_frame(eyes)
    rows = []
    methods = {
        "packing": replay_packing_row,
        "weights": replay_weight_row,
        "relaxed": replay_relaxed_row,
        "tight": replay_relaxed_row,
        "reduced": replay_reduced_row,
        "catalog": replay_strict_catalog,
    }
    settings = {
        "packing": [None, *range(2373000, 2373006)],
        "weights": [None, *range(2373000, 2373006)],
        "relaxed": [None, *range(2373000, 2373012)],
        "tight": [None],
        "reduced": [None],
        "catalog": [None],
    }
    for seed in settings[args.arm]:
        bodies, attempts = (eyes, []) if seed is None else shuffle_again(eyes, seed, cutoff=24, bins=3)
        label = "eye" if seed is None else f"null_{seed}"
        if args.arm == "catalog":
            names = [label]
        elif args.arm == "relaxed":
            names = [f"relaxed_{label}_{e}" for e in (3, 4)]
        elif args.arm == "tight":
            names = ["relaxed_tight"]
        elif args.arm == "reduced":
            names = ["reduced_eye"]
        else:
            names = [f"{args.arm}_{label}"]
        for name in names:
            path = OUT / f"{name}.json"
            if args.arm in ("packing", "relaxed") and not path.is_file():
                continue
            row_start = time.process_time()
            row = json.loads(path.read_text())
            assert row["attempts"] == attempts
            try:
                output = methods[args.arm](bodies, row, row_start + (75 if seed is None else 12))
            except TimeoutError:
                output = {"status": "UNKNOWN", "reason": "replay capped"}
            elapsed = time.process_time() - row_start
            rows.append({"seed": seed, "data": output, "cpu_seconds": round(elapsed, 6), "name": name})
            print(args.arm, name, output, round(elapsed, 3), flush=True)
    receipt = {"utc": args.utc, "frame": frame, "rows": rows,
               "cpu_seconds": round(time.process_time() - start, 6)}
    with (OUT / f"replay_{args.arm}.json").open("x", encoding="utf-8") as handle:
        json.dump(receipt, handle, separators=(",", ":"), sort_keys=True)
        handle.write("\n")


if __name__ == "__main__":
    main()
