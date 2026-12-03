"""Census of exact offset-signature aliases under the primary histogram and reset law."""

from collections import Counter
from itertools import combinations, permutations
from math import factorial
from pathlib import Path
from time import perf_counter
import json

from replay import grouped_menu, primitive
from primary import OUT, MODULUS, file_hash, groups, seed, utc, word, write


ROOT_SEED = "W186|aliases-v1"


def pairs(key):
    seen = {}
    repeated = set()
    for i, label in enumerate(key):
        if label in seen:
            repeated.add((seen[label], i))
        else:
            seen[label] = i
    return repeated


def pair_constraints(sites, indices, period):
    return {tuple(sorted(((a + k) % period, (b + k) % period)))
            for i in indices for a, b, w, _ in (sites[i],)
            for k in range(w) if (a - b) % period}


def matching_count(phases, doubled, forced):
    forced_vertices = {phase for pair in forced for phase in pair}
    assert len(forced_vertices) == 2 * len(forced)
    remaining = phases - len(forced_vertices)
    free_edges = doubled - len(forced)
    singleton = phases - 2 * doubled
    relations = factorial(remaining) // (factorial(singleton) * 2 ** free_edges * factorial(free_edges))
    return {"forced_pairs": len(forced), "relations": relations,
            "keys": relations * factorial(doubled) * factorial(singleton)}


def finite_check():
    histogram = (0, 0, 1, 1, 2, 3, 4)
    distinct = set(permutations(histogram))
    report = []
    for constraints in (set(), {(0, 1)}, {(0, 1), (2, 3)}):
        legal = [key for key in distinct if all(key[a] == key[b] for a, b in constraints)]
        counted = matching_count(len(histogram), 2, constraints)
        assert len(legal) == counted["keys"]
        assert len({frozenset(pairs(key)) for key in legal}) == counted["relations"]
        report.append(counted)
    return report


def census(key, sites):
    strict, weak, same_menu = [], [], []
    original_pairs = pairs(key)
    for a, b in combinations(range(len(key)), 2):
        if key[a] == key[b]:
            continue
        swapped = key.copy()
        swapped[a], swapped[b] = swapped[b], swapped[a]
        successes = sum(word(swapped, x, width) == word(swapped, y, width)
                        for x, y, width, _ in sites)
        if successes >= 10:
            weak.append([a, b])
        if successes == len(sites):
            strict.append([a, b])
        if pairs(swapped) == original_pairs:
            same_menu.append([a, b])
    assert strict == weak == same_menu and strict
    return {"trials": len(key) * (len(key) - 1) // 2 - len(original_pairs),
            "all_positive": len(strict), "floor_positive": len(weak),
            "full_menu_identical": len(same_menu), "witness": strict[0]}


def verify_witness(key, sites, spans, swap):
    a, b = swap
    alternate = key.copy()
    alternate[a], alternate[b] = alternate[b], alternate[a]
    assert alternate != key and Counter(alternate) == Counter(key)
    assert primitive(alternate) == len(key)
    for width in range(1, 10):
        assert grouped_menu(key, width) == grouped_menu(alternate, width)
    for (x, y, width, _), (left, right) in zip(sites, spans):
        for i in range(width):
            a, b = (x + i) % len(key), (y + i) % len(key)
            alt_left = (left[i] + alternate[a] - key[a]) % MODULUS
            alt_right = (right[i] + alternate[b] - key[b]) % MODULUS
            assert (right[i] - left[i]) % MODULUS == (alt_right - alt_left) % MODULUS == 0


def zero_runs(key):
    period = len(key)
    matrix = []
    for displacement in range(period):
        equalities = [x == key[(i + displacement) % period] for i, x in enumerate(key)]
        extended = equalities * 2
        length = 0
        counts = []
        for flag in reversed(extended):
            length = min(period, length + 1) if flag else 0
            counts.append(length)
        matrix.append(list(reversed(counts))[:period])
    return matrix


def viable_origins(key, sites, subsets):
    period = len(key)
    counts = zero_runs(key)
    result = {}
    for name, indices in subsets.items():
        rows = [sites[i] for i in indices]
        result[name] = {}
        for regime, common in (("common", True), ("receiver_only", False)):
            direct, via_runs = [], []
            for offset in range(period):
                left = offset if common else 0
                if all(word(key, a + left, w) == word(key, b + offset, w) for a, b, w, _ in rows):
                    direct.append(offset)
                if all(counts[(b + offset - a - left) % period][(a + left) % period] >= w
                       for a, b, w, _ in rows):
                    via_runs.append(offset)
            assert direct == via_runs
            result[name][regime] = direct
    return result


def phase_only_cases():
    records = []
    period = 34
    for topology in ("antipodal", "nonantipodal"):
        for index in range(16):
            rng = seed(ROOT_SEED, topology, period, index)
            separation = 17 if topology == "antipodal" else rng.choice([d for d in range(8, 27) if d != 17])
            first = rng.randrange(period)
            second = (first + separation) % period
            distinct = rng.sample(range(MODULUS), period - 7)
            key = [-1] * period
            for i, label in enumerate(distinct[:7]):
                key[(first + i) % period] = key[(second + i) % period] = label
            filler = iter(distinct[7:])
            key = [label if label != -1 else next(filler) for label in key]
            assert primitive(key) == period
            exceptional = [(a + j, b + j, w, True) for a, b in ((first, second), (second, first))
                           for w in (6, 7) for j in range(8 - w)]
            sites = exceptional + [(a, a, w, False) for a, _, w, _ in exceptional]
            origins = viable_origins(key, sites, groups(sites))
            common = [0, 17] if topology == "antipodal" else [0]
            assert origins["all"] == {"common": common, "receiver_only": common}
            assert origins["off"] == {"common": common, "receiver_only": common}
            singleton = next(i for i, label in enumerate(key) if key.count(label) == 1)
            augmented = sites + [(singleton, singleton, 7, False)]
            external = viable_origins(key, augmented, {"all": list(range(len(augmented)))})["all"]
            assert external == {"common": common, "receiver_only": [0]}
            records.append({"topology": topology, "index": index, "key": key,
                            "separation": separation, "sites": augmented, "origins": origins,
                            "with_singleton_pair": external})
    return records


def main():
    start, clock = utc(), perf_counter()
    plan_path, report_path = OUT / "plan.json", OUT / "primary.json"
    plan = json.loads(plan_path.read_text())
    primary = json.loads(report_path.read_text())
    assert primary["plan_sha256"] == file_hash(plan_path)
    reports = []
    for case, observed in zip(plan["cases"], primary["cases"]):
        period, index, key, sites = (case[field] for field in ("period", "index", "key", "sites"))
        row_groups = groups(sites)
        counterexamples = census(key, sites)
        verify_witness(key, sites, observed["arms"]["nominal"]["cipher_spans"], counterexamples["witness"])
        compatible = {}
        for name, indices in row_groups.items():
            required = pair_constraints(sites, indices, period)
            assert required <= pairs(key)
            compatible[name] = matching_count(period, 7, required)
        reports.append({"period": period, "index": index, "transpositions": counterexamples,
                        "compatible_histogram": compatible, "origins": viable_origins(key, sites, row_groups)})
    new_controls = phase_only_cases()
    tiny = finite_check()
    report = {"start_utc": start, "end_utc": utc(), "seconds": perf_counter() - clock,
              "seed_root": ROOT_SEED, "primary_sha256": file_hash(report_path),
              "program_sha256": file_hash(Path(__file__)), "primary_cases": reports,
              "fresh_topology_controls": new_controls, "tiny_enumeration": tiny}
    write(OUT / "aliases.json", report)
    for period in (17, 34):
        cohort = [case for case in reports if case["period"] == period]
        print(period, "transpositions", sum(case["transpositions"]["trials"] for case in cohort),
              "passing", sum(case["transpositions"]["all_positive"] for case in cohort))
        for name in cohort[0]["origins"]:
            print(name, "equal-origin fits",
                  dict(Counter(len(case["origins"][name]["common"]) for case in cohort)),
                  "receiver-only fits",
                  dict(Counter(len(case["origins"][name]["receiver_only"]) for case in cohort)),
                  "distinct equality relations",
                  dict(Counter(case["compatible_histogram"][name]["relations"] for case in cohort)))
        print("all-compatible key counts", {case["compatible_histogram"]["all"]["keys"] for case in cohort})
    print("seconds", report["seconds"])


if __name__ == "__main__":
    main()
