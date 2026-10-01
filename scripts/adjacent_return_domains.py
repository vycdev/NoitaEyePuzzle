"""Necessary linked-return domain propagation for adjacent-swap decoders.

This is a finite constraint filter, not a hidden-deck search or plaintext
decoder. Frozen rank alphabets and optional suffix correspondences are
declared before any propagation. All surviving domains are overestimates.
"""
from __future__ import annotations

from itertools import product
from pathlib import Path
import hashlib
import json
import random

import adjacent_rotation_bv as model

ROOT = Path(__file__).resolve().parents[1]
BOOKS = {
    "contiguous_english27": list(range(27)),
    "contiguous_finnish30": list(range(30)),
    "ASCII32_uppercase_and_space": [0]+list(range(33, 59)),
    "raw_ASCII_uppercase_and_space_mod83": sorted({32}|{ord(c) % 83 for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"}),
    "arbitrary_unbounded_rank_alphabet": list(range(83)),
}


def target_step(z, q, n):
    if z == q:
        return None
    u = (z-q) % n
    return 0 if u == 1 else u


def return_support(domains, n):
    """Exact individual supports in one return-word relaxation.

    The last variable selects the returning card; intermediates cannot.
    Repeated global variable IDs are deliberately independent here. Their
    supports will subsequently be intersected, preserving necessity.
    """
    mask = (1 << n)-1
    def bits(domain):
        return sum(1 << q for q in domain)
    def rotated(state, q):
        return ((state >> q)|(state << (n-q))) & mask
    def shifted(state, q):
        return ((state << q)|(state >> (n-q))) & mask
    forward = [2]
    for domain in domains[:-1]:
        dest = 0
        for q in domain:
            u = rotated(forward[-1], q)
            dest |= (u & ~3)|int(bool(u & 2))
        forward.append(dest)
    after = forward[-1] & bits(domains[-1])
    supported = [set() for _ in domains]
    supported[-1] = {q for q in domains[-1] if after & (1 << q)}
    for k in range(len(domains)-2, -1, -1):
        before = 0
        preimage = (after & ~3)|(2 if after & 1 else 0)
        for q in domains[k]:
            z = shifted(preimage, q) & forward[k]
            if z:
                before |= z
                supported[k].add(q)
        after = before
    return supported


def inverse_two_gap(q, n):
    assert q != 1
    return 0 if q == 0 else n+1-q


def binary_support(left, right, repeat, n, same_variable=False):
    if same_variable:
        live = {q for q in left & right if (q == inverse_two_gap(q, n)) == repeat}
        return [live, live]
    if repeat:
        a = {q for q in left if inverse_two_gap(q, n) in right}
        b = {inverse_two_gap(q, n) for q in a}
    else:
        a = {q for q in left if right-{inverse_two_gap(q, n)}}
        b = {p for p in right if left-{inverse_two_gap(p, n)}}
    return [a, b]


def build_problem(cipher, specs, n, book, prefixes, max_gap):
    events = [(name, i) for name, seq in cipher.items() for i in range(len(seq))]
    parent = {event: event for event in events}
    def find(e):
        while parent[e] != e:
            parent[e] = parent[parent[e]]
            e = parent[e]
        return e
    def join(a, b):
        a, b = find(a), find(b)
        if a != b:
            parent[max(a, b)] = min(a, b)
    for spec in specs:
        a, ai = spec["reference"]
        b, bi = spec["other"]
        for k in range(spec["length"]):
            join((a, ai+k), (b, bi+k))
    if prefixes:
        _, paths = model.make_trie(cipher)
        first = {}
        for name, path in paths.items():
            for i, node in enumerate(path):
                if node in first:
                    join(first[node], (name, i))
                else:
                    first[node] = (name, i)
    roots = sorted({find(event) for event in events})
    ids = {e: i for i, e in enumerate(roots)}
    classes = {e: ids[find(e)] for e in events}
    members = [[] for _ in roots]
    for e in events:
        members[classes[e]].append(list(e))
    domains = [set(book) for _ in roots]
    for name, i in events:
        if i:
            domains[classes[name, i]].discard(1)
    constraints = []
    for name, seq in cipher.items():
        last = {}
        for i, card in enumerate(seq):
            if i >= 2:
                constraints.append({"kind": "two_gap", "message": name, "indices": [i-1, i],
                                    "variables": [classes[name, i-1], classes[name, i]],
                                    "cipher_return": seq[i] == seq[i-2]})
            if card in last and 3 <= i-last[card] and (not max_gap or i-last[card] <= max_gap):
                start = last[card]
                constraints.append({"kind": "return", "message": name,
                                    "indices": [start, i], "card": card,
                                    "variables": [classes[name, k] for k in range(start+1, i+1)]})
            last[card] = i
    return {"size": n, "rank_alphabet": sorted(book), "members": members,
            "initial_domains": [sorted(d) for d in domains], "constraints": constraints,
            "literal_prefix_classes_assumed": prefixes,
            "paired_suffix_columns_assumed": sum(s["length"] for s in specs)}


def propagate(problem):
    domains = [set(d) for d in problem["initial_domains"]]
    n = problem["size"]
    trace = []
    passes = 0
    while True:
        changed = False
        passes += 1
        for ci, constraint in enumerate(problem["constraints"]):
            variables = constraint["variables"]
            before = [set(domains[v]) for v in variables]
            if constraint["kind"] == "two_gap":
                supports = binary_support(*before, constraint["cipher_return"], n, variables[0] == variables[1])
            else:
                supports = return_support(before, n)
            for occurrence, (v, support) in enumerate(zip(variables, supports)):
                removed = sorted(domains[v]-support)
                if removed:
                    domains[v] &= support
                    trace.append({"pass": passes, "constraint": ci, "occurrence": occurrence,
                                  "variable": v, "removed": removed})
                    changed = True
                    if not domains[v]:
                        return {"outcome": "contradiction", "passes": passes,
                                "reductions": trace, "empty_variable": v,
                                "final_domains": [sorted(d) for d in domains]}
        if not changed:
            return {"outcome": "incomplete_nonempty_domains", "passes": passes,
                    "reductions": trace, "final_domains": [sorted(d) for d in domains]}


def replay(problem, result):
    domains = [set(d) for d in problem["initial_domains"]]
    # A saved support was computed at the start of its constraint application,
    # before any repeated occurrence of that variable was intersected.
    current, before, support = None, None, None
    for reduction in result["reductions"]:
        ci, occurrence = reduction["constraint"], reduction["occurrence"]
        application = reduction["pass"], ci
        if application != current:
            constraint = problem["constraints"][ci]
            variables = constraint["variables"]
            before = [set(domains[v]) for v in variables]
            if constraint["kind"] == "two_gap":
                support = binary_support(*before, constraint["cipher_return"], problem["size"], variables[0] == variables[1])
            else:
                support = return_support(before, problem["size"])
            current = application
        v = variables[occurrence]
        assert v == reduction["variable"]
        assert sorted(domains[v]-support[occurrence]) == reduction["removed"]
        domains[v] &= support[occurrence]
    assert [sorted(d) for d in domains] == result["final_domains"]
    if result["outcome"] == "contradiction":
        assert not domains[result["empty_variable"]]


def controls():
    rng = random.Random(8305401)
    regression = {"size": 5, "initial_domains": [[0, 3], [0, 2, 3], [3], [0, 3]],
                  "constraints": [{"kind": "return", "variables": [1, 0, 2, 1, 1]}]}
    regression_result = propagate(regression)
    replay(regression, regression_result)
    assert regression_result["outcome"] == "contradiction" and regression_result["passes"] == 3
    literal_solutions = 0
    for values in product(*regression["initial_domains"]):
        deck, returned = list(range(5)), None
        word = [values[v] for v in regression["constraints"][0]["variables"]]
        for step, q in enumerate(word):
            card = deck[q]
            deck = deck[q:]+deck[:q]
            deck[0], deck[1] = deck[1], deck[0]
            if card == 1:
                returned = step
                break
        literal_solutions += returned == len(word)-1
    assert not literal_solutions
    exhaustive = 0
    for n in (3, 5, 7):
        allowed = [q for q in range(n) if q != 1]
        for serial in range(40):
            gap = 2+serial % 4
            domains = [set(rng.sample(allowed, rng.randrange(1, min(3, len(allowed))+1))) for _ in range(gap)]
            actual = [set() for _ in range(gap)]
            for word in product(*domains):
                # Materialized deck with target label1 at slot1 after emission.
                deck, returned = list(range(n)), None
                for step, q in enumerate(word):
                    card = deck[q]
                    deck = deck[q:]+deck[:q]
                    deck[0], deck[1] = deck[1], deck[0]
                    if card == 1:
                        returned = step
                        break
                if returned == gap-1:
                    for k, q in enumerate(word):
                        actual[k].add(q)
            assert return_support(domains, n) == actual
            exhaustive += 1
    positive_events, retained = 0, 0
    for n in (5, 11, 83):
        for serial in range(12):
            initial = list(range(n))
            rng.shuffle(initial)
            book = sorted(rng.sample([q for q in range(n) if q != 1], min(n-1, 27)))
            prefix = [rng.choice(book) for _ in range(7)]
            ranks = {name: prefix+[rng.choice(book) for _ in range(53)] for name in ("a", "b", "c")}
            cipher = {name: model.encode(seq, initial) for name, seq in ranks.items()}
            specs = [{"reference": ["a", 1], "other": ["b", 1], "length": 6}]
            problem = build_problem(cipher, specs, n, book, True, 12)
            result = propagate(problem)
            replay(problem, result)
            assert result["outcome"] == "incomplete_nonempty_domains"
            for v, events in enumerate(problem["members"]):
                assert all(ranks[name][i] in result["final_domains"][v] for name, i in events)
                retained += len(events)
            positive_events += sum(map(len, ranks.values()))
    # Real-size frozen prior plant: all unknown-key rank values must survive.
    plant = model.load_case("plant", "suffix", "ascii32-upper-space", True)
    cipher, specs, _ = model.select_training(plant["ciphertext"], plant["specs"])
    problem = build_problem(cipher, specs, 83, plant["codebook"], True, 0)
    result = propagate(problem)
    replay(problem, result)
    assert result["outcome"] == "incomplete_nonempty_domains"
    for v, events in enumerate(problem["members"]):
        assert all(plant["plaintext_positions"][name][i] in result["final_domains"][v] for name, i in events)
    return {"seed": 8305401, "tiny_exhaustive_support_comparisons": exhaustive,
            "repeated_variable_proof_log_regression": {"problem": regression,
                "result": regression_result, "literal_solutions": literal_solutions},
            "literal_random_positive_events": positive_events, "actual_ranks_retained": retained,
            "full_size_prefix_matched_blind_input_check": {"plant_seed": plant["seed"],
                "training_events": sum(map(len, cipher.values())), "unknown_key_and_ranks_supplied_to_filter": False,
                "outcome": result["outcome"], "all_true_ranks_retained_checked_only_after_filter": True}}


def main():
    checks = controls()
    cipher, raw_specs = model.original.load_body()
    specs = model.window_specs(raw_specs, "suffix")
    audits = []
    for policy in ("independent_resets_no_motifs", "common_reset_registered_suffixes"):
        for name, book in BOOKS.items():
            problem = build_problem(cipher, specs if policy.startswith("common") else [], 83, book,
                                    policy.startswith("common"), 0)
            result = propagate(problem)
            replay(problem, result)
            # Store each repeated final domain once. The raw-input hash,
            # policy and frozen alphabet reconstruct the entire problem;
            # a saved contradiction additionally contains its original row.
            pool, ids, domain_ids = [], {}, []
            for domain in result.pop("final_domains"):
                key = tuple(domain)
                if key not in ids:
                    ids[key] = len(pool)
                    pool.append(domain)
                domain_ids.append(ids[key])
            result.update(final_domain_pool=pool, final_domain_ids=domain_ids)
            if result["outcome"] == "contradiction":
                row = problem["constraints"][result["reductions"][-1]["constraint"]]
                result["contradictory_original_constraint"] = row
                result["empty_variable_events"] = problem["members"][result["empty_variable"]]
            audits.append({"policy": policy, "rank_family": name, "allowed_ranks": book,
                           "rank_variables": len(problem["members"]),
                           "constraints": len(problem["constraints"]),
                           "return_constraints": sum(c["kind"] == "return" for c in problem["constraints"]),
                           "original_input_reconstruction": "build_problem(canonical body, registered suffixes iff common policy, N83, allowed_ranks, prefixclasses iff common policy, max_gap0)",
                           "result": result})
    result = {"status": "LINKED ADJACENT RETURN DOMAIN FILTER; no Eye key or plaintext",
              "corpus_sha256": hashlib.sha256((ROOT / "data/derived/messages.json").read_bytes()).hexdigest(),
              "marker_policy": "separate; zero-based body indices",
              "maximum_consecutive_return_gap": "all observed consecutive returns",
              "controls": checks, "audits": audits,
              "limits": ["Nonempty domains are necessary capacity only, not a simultaneous model or decoded plaintext.",
                         "Each long-return relation relaxes repeated rank variables inside its local path; pruning remains sound.",
                         "Frozen numerical alphabets do not exclude unknown shuffled position codes.",
                         "Common-reset/suffix policy is conditional on the listed191 paired actions; independent-reset policy assumes no motifs."]}
    (ROOT / "results/adjacent_return_domains.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8", newline="\n")
    print(json.dumps({"controls": checks, "audits": [{"policy": a["policy"], "family": a["rank_family"],
                      "outcome": a["result"]["outcome"], "reductions": len(a["result"]["reductions"])} for a in audits]}, indent=2))


if __name__ == "__main__":
    main()
