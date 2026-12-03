"""Reproduce the W160 rules and check fixed-top consistency across all arms."""

import argparse
import json
import resource
import sys
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
from pathlib import Path
from time import process_time

from controls import exhaustive, separated
from fold import ObservationFold, needed_operation_links
from returns import return_check
from verify import replay_certificate, verify_eye_links

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W160"))
from catalogues import RECIPES, catalogue, independent_catalogue
from relations import build_graph, replay_incidence

# W160's audit script has the exact physical reconstruction and input paths.
loader_spec = spec_from_file_location("w160_audit", ROOT / "scripts/work/W160/audit.py")
w160 = module_from_spec(loader_spec)
loader_spec.loader.exec_module(w160)


def action_words(framed, labels):
    indices = {root: i for i, root in enumerate(sorted(set(labels.values())), 1)}
    return tuple(tuple(indices[labels[p, i]] for i in range(1, len(row)))
                 for p, row in enumerate(framed))


def link_routes(graph, links):
    routes = []
    for left, right in links:
        chain = graph.route(left, right)
        assert len(chain) >= 2
        origins = [min(graph.edges[tuple(sorted(pair))]) for pair in zip(chain, chain[1:])]
        routes.append({"cells": chain, "origins": origins})
    return routes


def check_arm(framed, bodies, patterns, alt_patterns, scope, omit, prefix, *, literal=False):
    primary = build_graph(framed, patterns, scope, omit, prefix, literal=literal)
    independent = replay_incidence(framed, alt_patterns, scope, omit, prefix, literal=literal)
    assert primary.labels == independent.labels
    if omit:
        assert primary.components[omit] == (omit,)
    words = action_words(framed, primary.labels)
    folded = ObservationFold(words, bodies)
    returns = return_check(action_words(framed, independent.labels), bodies)
    assert bool(returns["forced_returns"]) == (folded.first is not None)
    # Verify every whole-core intact arm recovers the already-known sensitivity.
    if scope == "all" and not omit:
        assert folded.first is not None
    proof = None
    if folded.first is not None:
        proof = folded.certificate()
        routes = link_routes(primary, needed_operation_links(proof))
        verified = verify_eye_links(framed, alt_patterns, scope, omit, prefix, routes,
                                    literal=literal)
        assert verified == set(needed_operation_links(proof))
        proof.update({"routes": routes,
                      "replayed_primitive_merges": replay_certificate(bodies, proof, verified)})
    return {
        "operation_classes": len(set().union(*words)), "linked_pairs": len(primary.pairs),
        "edges": len(primary.edges),
        "path_vertices": folded.node_count, "folded_vertices": folded.class_count,
        "distinct_glyph_pairs_merged": folded.pair_count,
        "conflict": folded.first is not None, "return_check": returns, "proof": proof,
    }


def eye_arms():
    framed = w160.load_rows()
    bodies = tuple(row[1:] for row in framed)
    assert len(set().union(*bodies)) == 83
    protocols = {}
    arms = []
    for label, recipe in RECIPES.items():
        patterns, tab = catalogue(framed, recipe)
        alt, alt_tab, removed = independent_catalogue(framed, recipe)
        assert patterns == alt and set(tab["removed_signatures"]) == removed
        assert all(tab[key] == alt_tab[key] for key in alt_tab)
        protocols[label] = {key: value for key, value in tab.items() if not isinstance(value, dict)}
        if label == "january_50_5":
            assert (tab["patterns"], tab["instances"]) == (18, 39)
            for scope, groups in (("all", 100), ("anchor", 42)):
                baseline = build_graph(framed, patterns, scope)
                assert sum(len(group) > 1 for group in baseline.components.values()) == groups
        for scope, unlinked, prefix in product(("all", "anchor"), (False, True), (False, True)):
            arm = check_arm(framed, bodies, patterns, alt, scope,
                            w160.TARGET if unlinked else None, prefix)
            arm.update({"catalogue": label, "scope": scope, "unlinked": unlinked, "prefix": prefix})
            arms.append(arm)
            print(label, scope, f"unlinked={unlinked}", f"prefix={prefix}",
                  f"conflict={arm['conflict']}", flush=True)
    return {"body_lengths": list(map(len, bodies)), "catalogues": protocols, "arms": arms}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--controls-only", action="store_true")
    parser.add_argument("--cpu-seconds", type=int, default=2400)
    args = parser.parse_args()
    assert 0 < args.cpu_seconds <= 2400
    resource.setrlimit(resource.RLIMIT_CPU, (args.cpu_seconds, args.cpu_seconds + 1))
    start = process_time()
    results = {"exhaustive": exhaustive(), "separated": separated()}
    print("qualified controls", results["exhaustive"],
          f"separated layout={results['separated']['layouts_examined']}", flush=True)
    results["control_cpu_seconds"] = process_time() - start
    if args.controls_only:
        return
    results["eye"] = eye_arms()
    output = ROOT / "results/work/W171/closure.json"
    results["cpu_seconds"] = process_time() - start
    output.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
