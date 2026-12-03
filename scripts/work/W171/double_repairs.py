"""Exhaust two E4 unlinks that preserve E4:68 in the constructive core."""

import json
import resource
from collections import defaultdict
from hashlib import sha256
from itertools import product
from math import floor
from time import process_time

from audit import ROOT, RECIPES, action_words, build_graph, catalogue, independent_catalogue
from audit import link_routes, replay_incidence, w160
from fold import ObservationFold, needed_operation_links
from returns import consecutive_conflicts, return_check
from verify import replay_certificate, verify_eye_links

CATALOGUE = "constructive_100_2"


def word_conflicts(words, rows):
    """Collect all conflicting local runs through equality of whole words."""
    groups = defaultdict(lambda: ([], []))
    for panel, (word, row) in enumerate(zip(words, rows)):
        for i in range(2, len(word) + 1):
            before = row[i - 2]
            for j in range(i, len(word) + 1):
                group = groups[word[i - 1:j]]
                group[before == row[j - 1]].append((panel, i, j))
    return {
        tuple(sorted((a, b)))
        for unlike, returning in groups.values()
        for a, b in product(unlike, returning)
    }


def intact_mismatches(words, bodies):
    forward = set(consecutive_conflicts(words, bodies))
    independent = word_conflicts(words, bodies)
    assert forward == independent
    return sorted(forward), sorted(independent)


def surviving(intervals, words):
    matches = []
    for (p, i, j), (q, u, v) in intervals:
        if words[p][i - 1:j] == words[q][u - 1:v]:
            matches.append(((p, i, j), (q, u, v)))
    return matches


def verify_w160_premises(graph, framed):
    for partner, e4_start, other_start, width in ((8, 57, 58, 12), (7, 68, 71, 23)):
        for offset in range(width):
            left = (6, e4_start + offset)
            right = (partner, other_start + offset)
            assert graph.edges[left, right] and graph.labels[left] == graph.labels[right]
        a = framed[6][e4_start - 1] == framed[6][e4_start + width - 1]
        b = framed[partner][other_start - 1] == framed[partner][other_start + width - 1]
        assert a != b


def mask_by_index(patterns):
    masks = defaultdict(set)
    for pattern in patterns:
        for panel, start in pattern.starts:
            if panel == 6:
                for column in pattern.core:
                    masks[start + column].add((pattern.signature, (panel, start), column))
    return masks


def graph_case(framed, bodies, primary, alt, omitted, prefix, local, alt_local):
    cuts = [(6, i) for i in omitted]
    for graph in (primary, alt):
        labels = graph.labels
        assert all(labels[cell] == cell for cell in cuts)
        assert all(target not in cuts or cell == target for cell, target in labels.items())
        assert labels[6, 68] == labels[7, 71] == labels[8, 69]
    assert primary.labels == alt.labels
    words = action_words(framed, primary.labels)
    other_words = action_words(framed, alt.labels)
    mismatches = surviving(local, words)
    assert mismatches == surviving(alt_local, other_words)
    if mismatches:
        return {"consecutive_conflicts": len(mismatches), "first": mismatches[0]}, None
    folded = ObservationFold(words, bodies)
    checked = return_check(other_words, bodies)
    assert bool(checked["forced_returns"]) == (folded.first is not None)
    case = {
        "consecutive_conflicts": 0, "folded_conflict": folded.first is not None,
        "forced_returns": checked["forced_returns"], "shortest": checked["shortest"],
    }
    if folded.first is None:
        return case, None
    proof = folded.certificate()
    routes = link_routes(primary, needed_operation_links(proof))
    assert all(tuple(cell) not in cuts for route in routes for cell in route["cells"])
    return case, (proof, routes)


def dump(path, payload):
    encoded = json.dumps(payload, separators=(",", ":")) + "\n"
    assert len(encoded.encode("utf-8")) < 1024 ** 2
    path.write_text(encoded, encoding="utf-8")


def main():
    start = process_time()
    receipt_dir = ROOT / "results/work/W171"
    prior = {
        key: json.loads((receipt_dir / f"{key}.json").read_text())
        for key in ("closure", "repairs", "finite_bound", "short_return")
    }
    limit = floor(2400 - sum(x["cpu_seconds"] for x in prior.values()) - 120)
    assert limit > 45
    resource.setrlimit(resource.RLIMIT_CPU, (limit, limit + 1))

    positive = prior["closure"]["separated"]
    control_words = tuple(map(tuple, positive["operation_words"]))
    control_rows = tuple(map(tuple, positive["collision_rows"]))
    assert intact_mismatches(control_words, control_rows) == ([], [])
    assert ObservationFold(control_words, control_rows).first is not None
    assert return_check(control_words, control_rows)["forced_returns"] > 0

    framed = w160.load_rows()
    bodies = tuple(row[1:] for row in framed)
    patterns, _ = catalogue(framed, RECIPES[CATALOGUE])
    alt, _, _ = independent_catalogue(framed, RECIPES[CATALOGUE])
    assert patterns == alt
    masks = mask_by_index(patterns)
    menu = tuple(product((False, True), range(57, 68), range(69, 91)))
    by_prefix = {}
    for prefix in (False, True):
        graph = build_graph(framed, patterns, "all", prefix=prefix)
        independent = replay_incidence(framed, alt, "all", prefix=prefix)
        assert graph.labels == independent.labels
        verify_w160_premises(graph, framed)
        by_prefix[prefix] = intact_mismatches(action_words(framed, graph.labels), bodies)

    result = {"catalogue": CATALOGUE, "candidate_count": len(menu),
              "intact_mismatch_counts": [len(by_prefix[prefix][0]) for prefix in (False, True)],
              "separated_control": True, "cases": [], "representative_proofs": {},
              "process_cpu_limit": limit}
    path = receipt_dir / "double_repairs.json"
    for prefix, first, last in menu:
        if process_time() - start > limit - 30:
            break
        masks_for_case = masks[first] | masks[last]
        graph = build_graph(framed, patterns, "all", prefix=prefix, mask=masks_for_case)
        other = replay_incidence(framed, alt, "all", prefix=prefix, mask=masks_for_case)
        case, witness = graph_case(framed, bodies, graph, other, (first, last), prefix,
                                   *by_prefix[prefix])
        case.update({"prefix": prefix, "omitted_E4_framed": [first, last]})
        if witness:
            proof, routes = witness
            verified = verify_eye_links(framed, alt, "all", None, prefix, routes)
            assert verified == set(needed_operation_links(proof))
            proof["replayed_primitive_merges"] = replay_certificate(bodies, proof, verified)
            proof["routes"] = routes
            key = sha256(json.dumps(proof, sort_keys=True).encode("utf-8")).hexdigest()
            case["certificate_sha256"] = key
            case["replayed_primitive_merges"] = proof["replayed_primitive_merges"]
            if len(result["representative_proofs"]) < 8:
                result["representative_proofs"][key] = proof
        result["cases"].append(case)
        if len(result["cases"]) % 24 == 0:
            result["cpu_seconds"] = process_time() - start
            dump(path, result)
            print(len(result["cases"]), "of", len(menu), "cuts completed;",
                  sum("folded_conflict" in row for row in result["cases"]), "locally clean;",
                  sum(row.get("folded_conflict", False) for row in result["cases"]),
                  "joint conflicts", flush=True)
    result["cpu_seconds"] = process_time() - start
    result["untested"] = len(menu) - len(result["cases"])
    dump(path, result)


if __name__ == "__main__":
    main()
