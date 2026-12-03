"""Audit the lookup-table fitter by independent equation masks and direct parses."""

from collections import Counter
from functools import lru_cache
import hashlib
from itertools import combinations, product
import json
import sys
import time

from common import CASES, GENERATED, LABELS, LENGTHS, OUTPUT, case_directory, dump, load, sha
from law import ARMS, RULES, TABLES, allowed_tables, predict_path, train_path
from replay import RUN, normalized_runes, pair_arrows, reduced, replay_encoding


@lru_cache(maxsize=None)
def equation_mask(coefficients, target):
    bits = 0
    for i, law in enumerate(TABLES):
        if sum(coefficients[k] * law[k] for k in range(4)) == target:
            bits |= 1 << i
    return bits


def candidate_equations(panel, pool):
    possible = (1 << len(TABLES)) - 1
    for body in panel:
        if body["span"] is None:
            continue
        first, last = body["span"]
        mask = bytes(glyph in pool for glyph in body["glyphs"])
        sizes = [len(match[0]) for match in RUN.finditer(mask) if first <= match.start() < last]
        if any(size > 4 for size in sizes):
            return 0
        counts = tuple(sizes.count(k) for k in range(1, 5))
        possible &= equation_mask(counts, last - first - body["width"] - sum(sizes))
        if not possible:
            break
    return possible


def feasible_decodes(panel, pool):
    mask = candidate_equations(panel, set(pool))
    while mask:
        low = mask & -mask
        law = TABLES[low.bit_length() - 1]
        mask ^= low
        decoded = [reduced(body, pool, law) for body in panel]
        if None not in decoded and all(len(code["positions"]) == body["width"]
                                       for code, body in zip(decoded, panel)):
            yield law, decoded


def independent_shortlist(panel):
    targets = []
    for body in panel[:6]:
        first, last = body["span"]
        piece = body["glyphs"][first:last]
        length = last - first - body["width"]
        accepted = {n for n in range(len(piece) + 1) if n + (n + 3) // 4 <= length <= 5 * n}
        targets.append(([piece.count(glyph) for glyph in LABELS], accepted))
    for pool in combinations(LABELS, 3):
        a, b, c = pool
        for counts, accepted in targets:
            if counts[a] + counts[b] + counts[c] not in accepted:
                break
        else:
            yield pool


def inspect_training(panel, expected):
    pools = list(independent_shortlist(panel))
    assert len(pools) == expected["shortlist"]
    model_count = 0
    geometry_choice = None
    best, tops = (0, 0), []
    digest = hashlib.sha256()
    for pool in pools:
        for law, decoded in feasible_decodes(panel, pool):
            model_count += 1
            geometry_choice = [list(pool), list(law)] if model_count == 1 else None
            arrows = [pair_arrows(decoded[i], decoded[i + 1], panel[i]["width"]) for i in (0, 2, 4)]
            score = tuple([sum(arrow != 0 for arrow in arrows), sum(arrows)])
            if score > best:
                best, tops = score, [[list(pool), list(law)]]
            elif score == best and score[0]:
                tops.append([list(pool), list(law)])
            digest.update((",".join(map(str, (*pool, *law, *score))) + "\n").encode())
    assert model_count == expected["model_count"]
    assert geometry_choice == expected["geometry_winner"]
    assert list(best) == expected["copies_best"]
    assert tops == expected["copies_top"]
    assert (tops[0] if len(tops) == 1 else None) == expected["copies_winner"]
    assert digest.hexdigest() == expected["models_sha256"]


def tiny_lookup_controls():
    cases = table_checks = 0
    for length in range(7):
        for glyphs in product(range(3), repeat=length):
            if any(a == b for a, b in zip(glyphs, glyphs[1:])):
                continue
            for cardinality in (1, 2):
                for pool in combinations(range(3), cardinality):
                    span = [1, length - 1] if length >= 3 else None
                    for width in range((length - 2 if span else 0) + 1):
                        body = {"glyphs": list(glyphs), "span": span, "width": width}
                        reported = list(allowed_tables([body], set(pool)))
                        expected = []
                        for law in TABLES:
                            observed = reduced(body, pool, law)
                            if observed is not None and len(observed["positions"]) == width:
                                expected.append(law)
                        assert reported == expected
                        table_checks += len(TABLES)
                        cases += 1
    return {"tiny_equation_cases": cases, "tiny_direct_table_checks": table_checks}


def audit_experiment(experiment):
    t0 = time.monotonic()
    path = GENERATED / experiment
    manifest = load(path / "manifest.json")
    for item, digest in manifest["files_sha256"].items():
        assert sha(path / item) == digest
    fits, prediction = load(train_path(experiment)), load(predict_path(experiment))
    assert prediction["training_sha256"] == sha(train_path(experiment))
    runes = normalized_runes()
    reference_law = manifest.get("filler_law", [1, 2, 3, 4])
    assert tuple(reference_law) == RULES[experiment][1]
    result = []
    for case in range(CASES):
        raw = load(case_directory(experiment, "truth", case) / "key.json")
        pool = raw["pool"]
        truth = [pool, reference_law]
        row = {"pool": pool}
        case_counts = Counter(marker["gap"] and len(marker["control"])
                              for body in raw["bodies"][:6] for marker in body["bursts"])
        row["observed_run_classes"] = sorted(case_counts)
        for arm in ARMS:
            training, withheld = [load(case_directory(experiment, split, case) / f"{arm}.json")
                                  for split in ("training", "withheld")]
            restored = []
            for i, (body, key) in enumerate(zip(training + withheld, raw["bodies"])):
                proof = replay_encoding(body, key, arm, {"body": i, "pool": pool}, runes, manifest)
                if i >= 7:
                    restored.append({"positions": proof[0], "glyphs": proof[1]})
            train = fits[case][arm]
            inspect_training(training, train)
            row[arm] = {"geometry_models": train["model_count"], "copies_ties": len(train["copies_top"]),
                        "true_in_top": truth in train["copies_top"], "score": train["copies_best"],
                        "shortlist": train["shortlist"]}
            for mode in ("copies", "geometry"):
                selected = train[f"{mode}_winner"]
                decoded = [reduced(body, selected[0], selected[1]) if selected else None for body in withheld]
                arrows = pair_arrows(*decoded, withheld[0]["width"])
                assert prediction["case"][case][arm][mode] == {
                    "model": selected, "reductions": decoded, "arrows": arrows,
                }
                row[arm][mode] = {"right_table_and_pool": selected == truth,
                                  "right_pool": selected is not None and selected[0] == pool,
                                  "anonymous": bool(arrows),
                                  "exact": selected == truth and decoded == restored and bool(arrows)}
        result.append(row)
    summary = {}
    for arm in ARMS:
        summary[arm] = {}
        for mode in ("copies", "geometry"):
            summary[arm][mode] = {field: sum(row[arm][mode][field] for row in result)
                                  for field in ("right_table_and_pool", "right_pool", "anonymous", "exact")}
        summary[arm]["training_ties"] = sum(row[arm]["copies_ties"] > 1 for row in result)
        summary[arm]["truth_tied"] = sum(row[arm]["copies_ties"] > 1 and row[arm]["true_in_top"]
                                         for row in result)
    summary["complete_run_class_coverage"] = sum(len(row["observed_run_classes"]) == 4 for row in result)
    summary["cohort_qualified"] = summary["linked"]["copies"]["exact"] >= 18 and summary["permuted"]["copies"]["anonymous"] <= 2
    receipt = {"summary": summary, "rows": result, "independent_encoding_cells": CASES * len(ARMS) * sum(LENGTHS),
               "law": reference_law, "fragments": manifest["fragments"],
               "model_menu_per_packet": 91881 * len(TABLES), "seconds": time.monotonic() - t0,
               "training_sha256": sha(train_path(experiment)), "predicted_sha256": sha(predict_path(experiment)),
               "manifest_sha256": sha(path / "manifest.json")}
    dump(OUTPUT / f"{experiment}.json", receipt)
    print(json.dumps({**summary, "seconds": receipt["seconds"]}, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in (*RULES, "tiny"):
        raise SystemExit("usage: law_audit.py tiny|law_identity|law_reverse")
    if sys.argv[1] == "tiny":
        before = time.monotonic()
        result = tiny_lookup_controls()
        result["seconds"] = time.monotonic() - before
        dump(OUTPUT / "law_tiny.json", result)
        print(json.dumps(result, sort_keys=True))
    else:
        audit_experiment(sys.argv[1])
