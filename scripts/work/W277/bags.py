"""Enumerate the bag menus for the three literal-opening reset policies."""

from argparse import ArgumentParser
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W277"
BULK = ROOT / "generated/work_W277"
sys.path.insert(0, str(ROOT / "scripts/work/W257"))

from catalog import OffsetOracle, csv_bodies, payload, physical_bodies, read_json
from catalog import signature, weight_menu, write_json
from replay import NAMES
from phase import directional

ARMS = {"independent": 0, "first9": 9, "first5": 5}
SLOTS, POPULATION, SIZES = 24, 14, (4, 5, 5)


def groups_at(bodies, width):
    if width == 0:
        return tuple((i,) for i in range(len(bodies)))
    grouped = {}
    for i, body in enumerate(bodies):
        grouped.setdefault(tuple(body[:width]), []).append(i)
    return tuple(tuple(group) for group in grouped.values())


def eye_groups(utc):
    physical, csv = physical_bodies(), csv_bodies()
    assert physical == csv
    settings = {arm: groups_at(physical, width) for arm, width in ARMS.items()}
    coarser = [set(group) for group in settings["first5"]]
    assert all(any(set(group) <= g for g in coarser) for group in settings["first9"])
    result = {"utc": utc, "signature": signature(physical), "lengths": list(map(len, physical)),
              "arms": {arm: {"literal_prefix_width": ARMS[arm],
                             "groups": groups,
                             "panels": [[NAMES[i] for i in group] for group in groups],
                             "opening_keys": [physical[g[0]][:ARMS[arm]] for g in groups]}
                       for arm, groups in settings.items()}}
    write_json(OUT / "opening_groups.json", result)
    print(result["arms"], flush=True)


def bounded(seconds_from_now):
    if time.process_time() >= seconds_from_now:
        raise TimeoutError("catalog CPU cap")


@lru_cache(maxsize=None)
def vectors(size, lead):
    return tuple(start for start in product(range(lead + 1), repeat=size) if min(start) == 0)


@lru_cache(maxsize=None)
def permitted(size, lead, i, j, lower, upper):
    bits = 0
    for k, s in enumerate(vectors(size, lead)):
        if lower <= s[i] - s[j] <= upper:
            bits |= 1 << k
    return bits


class BitStarts:
    """Intersect normalized starts by applying each ordered pair's exact interval."""

    def __init__(self, bodies, n, groups, deadline, matrices=None):
        self.groups = groups
        self.n = n
        self.deadline = deadline
        if matrices is None:
            matrices = directional(bodies, n)
        self.matrices = matrices
        self.cluster_maxima = [[[max(matrices[p][a][b] for p in group)
                                 for b in range(n)] for a in range(n)]
                               for group in groups]

    def domains(self, block, lead):
        size = len(block)
        pool = (1 << len(vectors(size, lead))) - 1
        entry_pairs = tuple(combinations(enumerate(block), 2))
        for matrix in self.cluster_maxima:
            legal = pool
            for (i, a), (j, b) in entry_pairs:
                lo, hi = matrix[b][a] - lead, lead - matrix[a][b]
                if lo > hi:
                    legal = 0
                    break
                legal &= permitted(size, lead, i, j, lo, hi)
                if not legal:
                    break
            yield legal

    def fits(self, lead, block):
        return all(self.domains(block, lead))

    def strict(self, lead=1):
        followers = [{b for b in range(a + 1, self.n) if self.fits(lead, (a, b))}
                     for a in range(self.n)]

        def extend(prefix, candidates):
            bounded(self.deadline)
            for a in sorted(candidates):
                block = (*prefix, a)
                if len(block) > 2 and not self.fits(lead, block):
                    continue
                yield block
                if len(block) < 5 and followers[a]:
                    yield from extend(block, candidates & followers[a])

        return sorted(extend((), set(range(self.n))))


class DomainStarts:
    """Independently project the CSV by pair, then enumerate finite integer assignments."""

    def __init__(self, oracle, groups):
        self.n = oracle.n
        self.deadline = oracle.deadline
        self.matrices = oracle.matrices
        self.groups = groups
        self.cluster_maxima = [self.matrices[g[0]] if len(g) == 1 else [
            [max(values) for values in zip(*rows, strict=True)]
            for rows in zip(*(self.matrices[p] for p in g), strict=True)
        ] for g in groups]
        self.pair_leads = [[max((m[a][b] + m[b][a] + 1) // 2 for m in self.cluster_maxima)
                            for b in range(self.n)] for a in range(self.n)]

    def fits(self, lead, block):
        if any(self.pair_leads[a][b] > lead for a, b in combinations(block, 2)):
            return False
        if len(block) < 3:
            return True
        for counts in self.cluster_maxima:
            chosen = []

            def assign():
                j = len(chosen)
                if j == len(block):
                    return True
                a = block[j]
                lo, hi = 0, lead
                for b, value in zip(block[:j], chosen, strict=True):
                    lo = max(lo, value - lead + counts[b][a])
                    hi = min(hi, value + lead - counts[a][b])
                for value in range(lo, hi + 1):
                    chosen.append(value)
                    found = assign()
                    chosen.pop()
                    if found:
                        return True
                return False

            # Any feasible bounded vector can be recentered without changing differences.
            if not assign():
                return False
        return True

    def strict(self, lead=1):
        layer = {(a,) for a in range(self.n)}
        catalog = set(layer)
        for size in range(2, 6):
            next_layer = set()
            for block in layer:
                bounded(self.deadline)
                for a in range(block[0]):
                    item = (a, *block)
                    if (all(item[:i] + item[i + 1:] in layer for i in range(1, size))
                            and self.fits(lead, item)):
                        next_layer.add(item)
            catalog.update(next_layer)
            layer = next_layer
        return sorted(catalog)


def prior_certificates(sig):
    prior = ROOT / "results/work/W237"
    base = read_json(prior / "weights_eye.json")
    tight = read_json(prior / "relaxed_tight.json")
    subs = read_json(prior / "weight_subsets_eye.json")
    replay = read_json(prior / "replay_reduced.json")
    old_fit = read_json(prior / "relaxed_eye_3.json")
    assert all(row["signature"] == sig for row in (base, tight, old_fit))
    assert replay["frame"] == {"body_cells": 1027, "raw_cells": 1036}
    certificates = [base["strict"], *tight["decisions"]["3"]["weight_cuts"]]
    assert len(certificates) == subs["weight_conditions"] == 26
    return certificates, subs["eligible_labels"]


def build(arm, source, utc, cpu):
    start = time.process_time()
    deadline = start + cpu
    bodies = physical_bodies() if source == "physical" else csv_bodies()
    assert set().union(*map(set, bodies)) == set(range(83))
    group_note = read_json(OUT / "opening_groups.json")
    sig = signature(bodies)
    groups = groups_at(bodies, ARMS[arm])
    assert sig == group_note["signature"]
    assert [list(group) for group in groups] == group_note["arms"][arm]["groups"]
    if source == "physical":
        oracle = BitStarts(bodies, 83, groups, deadline)
        independent = BitStarts(bodies, 83, groups_at(bodies, 0), deadline, oracle.matrices)
    else:
        pair_oracle = OffsetOracle(bodies, 83, deadline)
        oracle = DomainStarts(pair_oracle, groups)
        independent = DomainStarts(pair_oracle, groups_at(bodies, 0))
    strict = oracle.strict()
    strict_set = set(strict)
    certs, expected_eligible = prior_certificates(sig)
    kept, eligible, capacities = weight_menu(strict, certs, 83, SLOTS, POPULATION)
    assert list(eligible) == expected_eligible
    tight_capacities = []
    for weights, old_capacity, _ in capacities:
        new_capacity = max(sum(weights[a] for a in bag) for bag in strict)
        assert 0 < new_capacity <= old_capacity
        tight_capacities.append(new_capacity)
    broad, demoted = [], []
    menu_sizes = Counter()
    for size in sorted(set(SIZES)):
        for bag in combinations(eligible, size):
            bounded(deadline)
            menu_sizes[size] += 1
            if bag not in strict_set and oracle.fits(2, bag):
                broad.append(bag)
                if independent.fits(1, bag):
                    demoted.append(bag)
    broad.sort()
    body = payload(83, SLOTS, SIZES, kept, eligible, capacities, broad)
    (BULK / f"{arm}_{source}.txt").write_text(body, encoding="utf-8")
    overview = {"utc": utc, "arm": arm, "source": source, "groups": groups,
                "signature": sig, "sha256": sha256(body.encode()).hexdigest(),
                "all_strict_sha256": sha256(str(strict).encode()).hexdigest(),
                "strict_counts": Counter(map(len, strict)), "retained_strict": len(kept),
                "eligible": eligible, "exceptional_menu": menu_sizes,
                "exceptional_counts": Counter(map(len, broad)), "demoted": demoted,
                "independent_weight_capacities": [cap for _, cap, _ in capacities],
                "actual_weight_capacities": tight_capacities,
                "capacity_lower_bounds": [(sum(w) + m - 1) // m
                                          for (w, _, _), m in zip(capacities, tight_capacities, strict=True)],
                "cpu_seconds": time.process_time() - start}
    write_json(OUT / f"menu_{arm}_{source}.json", overview)
    print(arm, source, overview["strict_counts"], overview["exceptional_counts"],
          len(demoted), max(overview["capacity_lower_bounds"]), overview["cpu_seconds"], flush=True)
    (BULK / f"{arm}_{source}_strict.json").write_text(str_json(strict), encoding="utf-8")


def str_json(value):
    import json
    return json.dumps(value, separators=(",", ":")) + "\n"


def main():
    parser = ArgumentParser()
    parser.add_argument("stage", choices=("groups", *ARMS))
    parser.add_argument("--source", choices=("physical", "csv"))
    parser.add_argument("--utc", required=True)
    parser.add_argument("--cpu", default=150, type=float)
    args = parser.parse_args()
    if args.stage == "groups":
        eye_groups(args.utc)
    else:
        if args.source is None:
            parser.error("--source is required for catalog construction")
        build(args.stage, args.source, args.utc, args.cpu)


if __name__ == "__main__":
    main()
