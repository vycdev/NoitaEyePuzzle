"""Small exact replacements for unresolved minimum-cover roles."""
from argparse import ArgumentParser
from itertools import combinations
import time

from decision_runner import OUT, eye, groups_at, menu_paths, read_json, records, save, utc, witness
from followups import OPTIMUM

NEIGHBORHOOD_LIMIT = 5000


def options(labels, pivot, lo, hi):
    rest = tuple(label for label in labels if label != pivot)
    for count in range(lo - 1, hi):
        for other in combinations(rest, count):
            yield tuple(sorted((pivot, *other)))


def replacement(menu, strict, k, e, labels, target):
    assert k in (2, 3) and 1 <= e <= k
    lo = max(2, len(labels) - 5 * (k - 1))
    hi = min(5, len(labels) - (k - 1))
    for exceptional in options(labels, target, lo, hi):
        if exceptional not in menu or exceptional in strict:
            continue
        remaining = tuple(a for a in labels if a not in exceptional)
        if k == 2:
            if remaining in menu and (remaining not in strict) == bool(e - 1):
                return exceptional, remaining
            continue
        lo_second = max(1, len(remaining) - 5)
        for second in options(remaining, remaining[0], lo_second, min(5, len(remaining) - 1)):
            if second not in menu:
                continue
            third = tuple(a for a in remaining if a not in second)
            if third in menu and (second not in strict) + (third not in strict) == e - 1:
                return exceptional, second, third
    return None


def seed_set(arm, role):
    e = OPTIMUM[arm]
    sources = {}
    base = f"{arm}_main_e{e}"
    sources[base] = read_json(OUT / f"{base}.json")["replay_witness"]
    for q in range(38, 51):
        stem = f"{arm}_mass{q}"
        path = OUT / f"{stem}.json"
        if path.exists():
            result = read_json(path)
            if result["decision"] == "YES":
                sources[stem] = result["replay_witness"]
    for name, result in role["queries"].items():
        if result["decision"] == "YES":
            sources[name] = result["replay_witness"]
    return {name: tuple(tuple(r["bag"]) for r in data["witness"]) for name, data in sources.items()}


def run(arm, seconds):
    start = time.process_time()
    roles = read_json(OUT / f"{arm}_roles.json")
    missing = [a for a, status in enumerate(roles["possible"])
               if "1" not in status and "1" not in roles["blocked"][a]]
    seeds = seed_set(arm, roles)
    routes = eye()
    groups = groups_at(routes["csv"], int(arm[-1]))
    broad = set(records(menu_paths(arm, "physical", 2)))
    strict = set(records(menu_paths(arm, "csv", 1)))
    assert strict <= broad and {len(seed) for seed in seeds.values()} == {27}
    witness_by_target = {}
    new_roles, cases = {}, {}
    seen = {a: set() for a in missing}
    for k in (2, 3):
        for a in missing:
            if a in new_roles:
                continue
            for source, seed in sorted(seeds.items()):
                if a in new_roles or len(seen[a]) >= NEIGHBORHOOD_LIMIT:
                    break
                pivot, = (i for i, bag in enumerate(seed) if a in bag)
                for other in combinations([i for i in range(len(seed)) if i != pivot], k - 1):
                    if (len(seen[a]) >= NEIGHBORHOOD_LIMIT or
                            time.process_time() - start >= seconds):
                        break
                    indices = (pivot, *other)
                    release = tuple(seed[i] for i in indices)
                    budget = sum(bag not in strict for bag in release)
                    if budget == 0:
                        continue
                    pool = tuple(sorted(x for bag in release for x in bag))
                    key = (k, budget, pool)
                    if key in seen[a]:
                        continue
                    seen[a].add(key)
                    recovered = replacement(broad, strict, k, budget, pool, a)
                    if recovered is None:
                        continue
                    cover = tuple(bag for i, bag in enumerate(seed) if i not in indices) + recovered
                    checked = witness(routes, groups, cover, strict, 27, OPTIMUM[arm])
                    assert checked["exceptions"] == OPTIMUM[arm]
                    proof = {"basis": source, "old_bags": release, "new_bags": recovered,
                             "full_replay": checked}
                    witness_by_target[a] = proof
                    for row in checked["witness"]:
                        for label in row["bag"]:
                            if label in seen and row["lead"] == 2:
                                new_roles.setdefault(label, a)
                    assert a in new_roles
                    break
            cases[a] = {"tested": len(seen[a]), "last_neighborhood_bags": k}
        if time.process_time() - start >= seconds:
            break
    payload = {"utc": utc(), "endpoint": arm, "original_open_exceptional_roles": missing,
               "newly_witnessed_exceptional_roles": new_roles, "neighborhoods": cases,
               "witnesses": witness_by_target, "cpu_seconds": time.process_time() - start}
    save(f"{arm}_local_roles", payload, compact=True)
    print(arm, "local role witnesses", len(new_roles), "/", len(missing),
          sum(len(x) for x in seen.values()), payload["cpu_seconds"], flush=True)


def main():
    parser = ArgumentParser()
    parser.add_argument("arm", choices=OPTIMUM)
    parser.add_argument("--cpu", type=float, default=90)
    args = parser.parse_args()
    run(args.arm, min(args.cpu, 90))


if __name__ == "__main__":
    main()
