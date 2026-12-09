"""Test the shared-coordinate necessary condition with private charts removed."""

import argparse
from collections import defaultdict
from hashlib import sha256
from itertools import product
import resource
from time import process_time

from bank import (CAP, GENERATED, PRIME, RESULTS, ROOT, Columns, Independent, chart_seed, difference,
                  glyph_pairs, independent_projection, load, projected, save, value)
from branch import search, verify
from companions import shared_variables
from run_bank import json_bytes, setup_case


def restriction(glyphs, actions, replay_glyphs, prime):
    shared = shared_variables(glyphs)
    buckets = defaultdict(list)
    for (panel, glyph), row in glyphs.items():
        private = tuple(sorted((v, c) for v, c in row.items() if v not in shared))
        buckets[panel, private].append((panel, glyph))
    projection, literal, named = {}, {}, {}
    for group, cards in enumerate(sorted(set(tuple(sorted(cards)) for cards in buckets.values()))):
        if len(cards) < 2:
            continue
        for panel, glyph in cards:
            named[group, glyph] = panel, glyph
            projection[group, glyph] = {v: c for v, c in glyphs[panel, glyph].items() if v in shared}
            literal[group, glyph] = replay_glyphs[panel, glyph]
    restricted = {a: row for a, row in actions.items() if row.keys() <= shared}
    pairs = {(named[a], named[b]) for a, b in glyph_pairs(projection)}
    checked = {(a, b) for a, b in glyph_pairs(glyphs)
               if difference(glyphs[a], glyphs[b], prime).keys() <= shared}
    assert pairs == checked
    return shared, projection, restricted, literal, named, len(checked)


def controls():
    began = process_time()
    history = load(RESULTS / "controls.json")["tiny"]["extra_tie_examples"]
    cases = []
    for kind, example in sorted(history.items()):
        p = example["prime"]
        rows = tuple(map(tuple, example["rows"]))
        columns = {i: tuple(map(tuple, cells)) for i, cells in enumerate(example["ties"])}
        audit = Independent(rows, columns, ())
        menu = Columns(rows, columns, ())
        for arm in (0, 1):
            kept = set(range(len(columns) - 1 + arm))
            deadline = process_time() + 10
            specific = projected(menu, kept, p, deadline)
            _, glyphs, actions, _, _ = specific
            _, literal_glyphs, literal_actions = independent_projection(menu, audit, kept, p, specific, deadline)
            shared, g, a, original, _, pair_count = restriction(glyphs, actions, literal_glyphs, p)
            full_pairs = [pair for pair in glyph_pairs(glyphs)
                          if not difference(glyphs[pair[0]], glyphs[pair[1]], p).keys() - shared]
            verified_counts = set()
            keys = sorted(shared)
            for candidate in product(range(p), repeat=len(keys)):
                params = dict(zip(keys, candidate))
                if all(value(glyphs[m], params, p) != value(glyphs[n], params, p) for m, n in full_pairs):
                    verified_counts.add(len({value(r, params, p) for key, r in actions.items() if key in a}))
            for cap in range(1, p + 1):
                result = search(g, a, p, cap, {}, deadline)
                expected = any(number <= cap for number in verified_counts)
                assert result["status"] == ("FEASIBLE" if expected else "EXHAUSTED")
                if not expected:
                    verify(result["proof"], original, {action: literal_actions[action] for action in a},
                           p, cap, deadline)
            cases.append({"kind": kind, "arm": arm, "prime": p, "shared": len(shared),
                          "retained_pairs": pair_count, "distinct_counts": sorted(verified_counts)})
    save(RESULTS / "core_controls.json", {"cases": cases, "cpu": process_time() - began})


def target(ordinal, seconds):
    assert ordinal in (0, 3)
    began = process_time()
    menu, audit, mask, kept, _ = setup_case(ordinal)
    specific = projected(menu, kept, PRIME, process_time() + 15)
    _, glyphs, actions, _, _ = specific
    _, fg, fa = independent_projection(menu, audit, kept, PRIME, specific, process_time() + 15)
    shared, g, a, literal, named, pairs = restriction(glyphs, actions, fg, PRIME)
    label = min((load(RESULTS / f"{side}{ordinal}.json")["repertoire"], side)
                for side in ("chart", "coupled"))[1]
    witness = load(RESULTS / f"{label}{ordinal}.json")["witness"]
    warm = chart_seed(menu, witness, actions, PRIME)
    seed = {v: warm[v] for v in shared}
    bound = load(RESULTS / "frontier.json")["cases"][ordinal]["clique"]
    proof = search(g, a, PRIME, CAP, seed, began + seconds, max_nodes=200_000,
                   priority=set(bound) & a.keys())
    elapsed = process_time() - began
    result = {"ordinal": ordinal, "mask": mask, "variables": len(shared), "action_classes": len(a),
              "pair_constraints": pairs, "status": proof["status"], "nodes": proof["nodes"],
              "depth": proof["depth"], "search_cpu": elapsed}
    check_at = process_time()
    if proof["status"] == "EXHAUSTED":
        result["verified_nodes"] = verify(proof["proof"], literal, {key: fa[key] for key in a},
                                          PRIME, CAP, check_at + 55)
        contents = {"groups": [[*names, *card] for names, card in sorted(named.items())],
                    "proof": proof["proof"]}
        directory = RESULTS if len(json_bytes(contents)) < 900_000 else GENERATED
        path = directory / f"core_proof{ordinal}.json"
        save(path, contents)
        result["proof"] = str(path.relative_to(ROOT))
        result["proof_sha256"] = sha256(path.read_bytes()).hexdigest()
    elif proof["status"] == "FEASIBLE":
        parameters = proof["parameters"]
        restricted = {key: value(form, parameters, PRIME) for key, form in a.items()}
        assert len(set(restricted.values())) <= CAP
        assert all(value(g[left], parameters, PRIME) != value(g[right], parameters, PRIME)
                   for left, right in glyph_pairs(g))
        result.update(parameters=parameters, distinct_residues=sorted(set(restricted.values())))
    result["replay_cpu"] = process_time() - check_at
    save(RESULTS / f"core{ordinal}.json", result)
    print(ordinal, result["status"], result["nodes"], elapsed, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ordinal", type=int)
    parser.add_argument("--seconds", type=int, default=74)
    args = parser.parse_args()
    if args.ordinal is None:
        controls()
    else:
        assert len(load(RESULTS / "core_controls.json")["cases"]) == 6
        resource.setrlimit(resource.RLIMIT_CPU, (args.seconds + 60, args.seconds + 60))
        target(args.ordinal, args.seconds)
