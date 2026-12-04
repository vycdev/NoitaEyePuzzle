"""Find the minimum verified chart equalities needed to block one-swap rivals."""

import time
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations

from literal import encrypt
from setup_w266 import (BOUNDARY, RESULTS, WORK, chart_table, load, no_doubles,
                        record, save, tagged, utc)
from source_oracle import (attempt_bind, certificate, joint, legal_variant_rows, script_of,
                           transposition_candidates)


def minimum_cover(threats, visible, deadline):
    @lru_cache(maxsize=None)
    def visit(remaining):
        if time.process_time() >= deadline:
            return False
        if not remaining:
            return ()
        edge = min(remaining, key=lambda pair: len(set(pair) & visible))
        fits = []
        for glyph in sorted(set(edge) & visible):
            updated = tuple(pair for pair in remaining if glyph not in pair)
            suffix = visit(updated)
            if suffix is False:
                return False
            if suffix is not None:
                fits.append(tuple(sorted((glyph, *suffix))))
        return min(fits, default=None, key=lambda row: (len(row), row))

    return visit(tuple(sorted(threats)))


def subset_minimum(edges, visible, deadline):
    usable = sorted(visible & {g for edge in edges for g in edge})
    if any(not (set(edge) & visible) for edge in edges):
        return None, 0
    tested = 0
    for n in range(len(usable) + 1):
        for subset in combinations(usable, n):
            if time.process_time() >= deadline:
                return False, tested
            tested += 1
            if all(g in subset or h in subset for g, h in edges):
                return subset, tested
    raise AssertionError("all nonempty available edges must be hittable")


def library(packet, source, true_script, deadline):
    alpha = packet["alphabet"]
    _, b, c = packet["registered"]
    at_b = packet["crib_cells"][1] - packet["offsets"][1]
    at_c = packet["crib_cells"][2] - packet["offsets"][2]
    word = packet["word"]
    space = {(letter, p): (letter, p) for letter in alpha for p in range(3)}
    c_types = tagged(source)
    c_bindings = attempt_bind(c_types, c)
    literal_c = set(zip(encrypt(source, space), c))
    assert set(c_bindings.items()) == literal_c
    fixed = set(c[:BOUNDARY] + c[at_c:at_c + len(word)])
    eligible = set(range(len(space))) - fixed
    allowed_pairs = list(combinations(sorted(eligible), 2)) if at_b == at_c else []
    threats, shared_wrong, audit = {}, set(), Counter()
    drift_paths, shared_paths = set(), set()
    for edits, variant in legal_variant_rows(source, alpha):
        if time.process_time() >= deadline:
            return None
        audit["variant_checks"] += 1
        path = script_of(edits)
        if path == true_script or variant[at_b:at_b + len(word)] != word or len(variant) < len(b):
            continue
        b_types = tagged(variant)
        if not no_doubles(b_types):
            continue
        b_map = attempt_bind(b_types, b)
        if b_map is None:
            continue
        literal_b = set(zip(encrypt(variant, space), b))
        assert set(b_map.items()) == literal_b
        base = joint(c_bindings, b_map)
        static = literal_c | literal_b
        assert (base is not None) == (len(static) == len({x for x, _ in static}) == len({g for _, g in static}))
        if base is not None:
            shared_wrong.add(path)
            shared_paths.add(path)
            drift_paths.add(path)
            continue
        if not allowed_pairs:
            continue
        active = {}
        for pair in transposition_candidates(c_bindings, b_map, eligible):
            fitted = joint(c_bindings, b_map, pair)
            if fitted is not None:
                active[pair] = fitted
        explicit = []
        for x, y in allowed_pairs:
            swapped_b = {(t, y if g == x else x if g == y else g) for t, g in literal_b}
            anchors = literal_c | swapped_b
            audit["literal_swap_checks"] += 1
            if len(anchors) == len({t for t, _ in anchors}) == len({g for _, g in anchors}):
                explicit.append((x, y))
        assert set(active) == set(explicit)
        for pair, fitted in active.items():
            saved = threats.setdefault(pair, {"paths": set(), "candidate": (edits, variant, fitted, pair)})
            saved["paths"].add(path)
            drift_paths.add(path)
    return threats, shared_wrong, shared_paths, drift_paths, audit


def main():
    start, clock = utc(), time.perf_counter()
    inputs = load(RESULTS / "inputs.json")
    assert inputs["observations"] == record(WORK / "packets.json")
    assert inputs["answers"] == record(WORK / "answers.json")
    oracle = load(RESULTS / "source_oracle.json")["cases"]
    packets, truth = (load(WORK / f"{name}.json") for name in ("packets", "answers"))
    tallies, cases, witnesses = defaultdict(Counter), {}, {}
    global_checks = Counter()
    for ident, packet in packets.items():
        answer = truth[ident]
        if answer["arm"] != "plant":
            continue
        deadline = time.process_time() + 12.0
        correct = script_of(answer["edits"])
        source, c = answer["source"]["text"], packet["registered"][2]
        results = library(packet, source, correct, deadline)
        lang = answer["language"]
        if results is None:
            tallies[lang]["capped"] += 1
            cases[ident] = {"status": "library_capped"}
            continue
        threats, shared_wrong, shared, drift, audit = results
        assert shared | {correct} == {tuple(tuple(op) for op in s) for s in oracle[ident]["ABC"]}
        assert drift | {correct} == {tuple(tuple(op) for op in s) for s in oracle[ident]["ABC_swap"]}
        global_checks.update(audit)
        table = chart_table(answer["charts"][1])
        decoded = {g: slot for slot, g in table.items()}
        fixed = set(c[:BOUNDARY])
        allowed = set(c[BOUNDARY:]) - fixed
        display = {}
        for pair, data in threats.items():
            global_checks["replayed_registered_cells"] += certificate(
                packet, source, "ABC_swap", data["candidate"])[0]
            key = ",".join(map(str, pair))
            witnesses.setdefault(ident, {})[key] = certificate(packet, source, "ABC_swap", data["candidate"])[1]
            display[key] = sorted(data["paths"])
        item = {"language": lang, "wrong_shared": sorted(shared_wrong),
                "threats": display, "available_visible_labels": sorted(allowed)}
        tallies[lang]["cases"] += 1
        if shared_wrong:
            tallies[lang]["shared_rival_survives"] += 1
            item["status"] = "shared_rival_survives"
        else:
            solution = minimum_cover(threats, allowed, deadline)
            independently, checks = subset_minimum(threats, allowed, deadline)
            global_checks["cover_subsets_replayed"] += checks
            if solution is False or independently is False:
                tallies[lang]["capped"] += 1
                item["status"] = "cover_capped"
            else:
                assert solution == independently
                if solution is None:
                    tallies[lang]["unobservable_swap"] += 1
                    item["status"] = "unobservable_swap"
                else:
                    tallies[lang][f"minimum_{len(solution)}"] += 1
                    item["status"] = "minimum_verified"
                    item["bindings"] = [{"glyph": g, "phase_slot": decoded[g],
                                         "c_coordinate": packet["offsets"][2] + c.index(g)}
                                        for g in solution]
                    assert all(record["c_coordinate"] >= packet["offsets"][2] + BOUNDARY
                               for record in item["bindings"])
        cases[ident] = item
    receipt = {"summary": tallies, "cases": cases, "checks": global_checks,
               "witnesses": save(WORK / "binding_witnesses.json", witnesses, compact=True),
               "start_utc": start, "end_utc": utc(), "seconds": time.perf_counter() - clock}
    save(RESULTS / "chart_bindings.json", receipt)
    print({"summary": tallies, "checks": global_checks, "seconds": receipt["seconds"]})


if __name__ == "__main__":
    main()
