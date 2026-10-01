"""Necessary consecutive-return filter for reverse-prefix / right rotate.

Exact position paths are local relaxations: repeated global action variables
inside a return word are independent until occurrence supports intersect.
Nonempty domains establish neither a common deck nor plaintext.
"""
from __future__ import annotations

from collections import Counter
from itertools import product
from pathlib import Path
import hashlib
import json
import random

import prefix_right_probe as prior

ROOT = Path(__file__).resolve().parents[1]


def bits(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length()-1
        mask ^= low


def as_mask(domain):
    return sum(1 << q for q in domain)


class PositionPaths:
    """Byte lookup images of the exact partial position permutations."""

    def __init__(self, n):
        self.n = n
        self.forward, self.backward = [], []
        self.forward_cache, self.backward_cache = {}, {}
        for q in range(n):
            permutation = [((q-z if z <= q else z)+1) % n for z in range(n)]
            assert sorted(permutation) == list(range(n)) and permutation[q] == 1
            inverse = [permutation.index(y) for y in range(n)]
            self.forward.append(self.tables([None if z == q else permutation[z] for z in range(n)]))
            self.backward.append(self.tables([None if y == 1 else inverse[y] for y in range(n)]))

    def tables(self, images):
        blocks = []
        for start in range(0, self.n, 8):
            points = [0 if z >= self.n or images[z] is None else 1 << images[z]
                      for z in range(start, start+8)]
            values = [0]*256
            for mask in range(1, 256):
                low = mask & -mask
                values[mask] = values[mask ^ low] | points[low.bit_length()-1]
            blocks.append(values)
        return blocks

    @staticmethod
    def image(state, tables):
        result = 0
        block = 0
        while state:
            result |= tables[block][state & 255]
            state >>= 8
            block += 1
        return result

    def cached_image(self, state, q, forward):
        cache = self.forward_cache if forward else self.backward_cache
        key = state, q
        if key not in cache:
            if len(cache) >= 32768:
                cache.clear()
            cache[key] = self.image(state, (self.forward if forward else self.backward)[q])
        return cache[key]

    def supports(self, domains):
        """Per-occurrence supports: target starts at1, returns only at end."""
        forward = [2]
        for domain in domains[:-1]:
            destination = 0
            for q in bits(domain):
                destination |= self.cached_image(forward[-1], q, True)
            forward.append(destination)
        after = forward[-1] & domains[-1]
        supports = [0]*len(domains)
        supports[-1] = after
        for k in range(len(domains)-2, -1, -1):
            before = 0
            for q in bits(domains[k]):
                origin = self.cached_image(after, q, False) & forward[k]
                if origin:
                    before |= origin
                    supports[k] |= 1 << q
            after = before
        return supports


def make_problem(cipher, specs, book, prefixes, n=83):
    base = prior.make_problem(cipher, specs, book, prefixes)
    classes = {tuple(e): v for v, members in enumerate(base["members"]) for e in members}
    constraints = [{"kind": "two_gap", **row} for row in base["constraints"]]
    for name, seq in cipher.items():
        previous = {}
        for i, card in enumerate(seq):
            if card in previous:
                start = previous[card]
                constraints.append({"kind": "return", "message": name,
                                    "indices": [start, i], "card": card,
                                    "variables": [classes[name, k] for k in range(start+1, i+1)]})
            previous[card] = i
    return {"size": n, "members": base["members"], "initial_domains": base["initial_domains"],
            "constraints": constraints, "literal_prefix_classes_assumed": prefixes,
            "paired_suffix_columns_assumed": base["suffix_columns"]}


def local_support(constraint, domains, paths):
    before = [domains[v] for v in constraint["variables"]]
    if constraint["kind"] == "return":
        return paths.supports(before)
    a, b = map(lambda m: set(bits(m)), before)
    same = constraint["variables"][0] == constraint["variables"][1]
    return [as_mask(d) for d in prior.supports(a, b, constraint["cipher_return"], same)]


def propagate(problem, paths):
    domains = [as_mask(d) for d in problem["initial_domains"]]
    trace = []
    passes = 0
    if any(not d for d in domains):
        return pack_result(domains, trace, passes, domains.index(0))
    while True:
        passes += 1
        changed = False
        for ci, constraint in enumerate(problem["constraints"]):
            support = local_support(constraint, domains, paths)
            for occurrence, (v, keep) in enumerate(zip(constraint["variables"], support)):
                removed = domains[v] & ~keep
                if removed:
                    domains[v] &= keep
                    trace.append({"pass": passes, "constraint": ci, "occurrence": occurrence,
                                  "variable": v, "removed": list(bits(removed))})
                    changed = True
                if not domains[v]:
                    return pack_result(domains, trace, passes, v)
        if not changed:
            return pack_result(domains, trace, passes)


def pack_result(domains, trace, passes, empty=None):
    pool, ids, outids = [], {}, []
    for mask in domains:
        if mask not in ids:
            ids[mask] = len(pool)
            pool.append(list(bits(mask)))
        outids.append(ids[mask])
    result = {"outcome": "contradiction" if empty is not None else "incomplete_nonempty_domains",
              "passes": passes, "reductions": trace, "final_domain_pool": pool,
              "final_domain_ids": outids,
              "final_domain_size_counts": dict(sorted(Counter(m.bit_count() for m in domains).items()))}
    if empty is not None:
        result["empty_variable"] = empty
    return result


def expanded_domains(result):
    pool = result["final_domain_pool"]
    return [set(pool[i]) for i in result["final_domain_ids"]]


def replay(problem, result, paths):
    domains = [as_mask(d) for d in problem["initial_domains"]]
    application = None
    for reduction in result["reductions"]:
        ci = reduction["constraint"]
        key = reduction["pass"], ci
        if key != application:
            row = problem["constraints"][ci]
            supports = local_support(row, domains, paths)
            application = key
        occurrence = reduction["occurrence"]
        v = row["variables"][occurrence]
        assert v == reduction["variable"]
        assert list(bits(domains[v] & ~supports[occurrence])) == reduction["removed"]
        domains[v] &= supports[occurrence]
    assert [set(bits(d)) for d in domains] == expanded_domains(result)
    if result["outcome"] == "contradiction":
        assert not domains[result["empty_variable"]]


def literal_word_valid(word, n):
    deck = list(range(n))
    for k, q in enumerate(word):
        card = deck[q]
        if (card == 1) != (k == len(word)-1):
            return False
        deck[:q+1] = reversed(deck[:q+1])
        deck = deck[-1:]+deck[:-1]
    return True


def controls():
    rng = random.Random(8311102)
    comparisons = words = global_cases = assignments = retained = 0
    for n in (3, 5, 11, 83):
        paths = PositionPaths(n)
        for serial in range(80):
            variables = rng.randrange(1, 5)
            domains = [rng.sample(range(n), rng.randrange(1, min(3, n)+1)) for _ in range(variables)]
            word = [rng.randrange(variables) for _ in range(1+serial % 6)]
            occurrence_domains = [domains[v] for v in word]
            exact = [set() for _ in word]
            for values in product(*occurrence_domains):
                if literal_word_valid(values, n):
                    for k, q in enumerate(values):
                        exact[k].add(q)
                words += 1
            assert [set(bits(d)) for d in paths.supports([as_mask(d) for d in occurrence_domains])] == exact
            comparisons += 1
    regression = {"size": 5, "initial_domains": [[0, 4], [0, 2], [0, 3, 4], [0, 2, 3, 4]],
                  "constraints": [{"kind": "return", "variables": [3, 3, 1, 0, 1, 1]}]}
    paths5 = PositionPaths(5)
    regression_result = propagate(regression, paths5)
    replay(regression, regression_result, paths5)
    assert regression_result["outcome"] == "contradiction" and regression_result["passes"] == 3
    literal_solutions = sum(literal_word_valid([v[k] for k in regression["constraints"][0]["variables"]], 5)
                            for v in product(*regression["initial_domains"]))
    assert literal_solutions == 0
    for serial in range(180):
        nv = 1+serial % 4
        ds = [rng.sample([0, 2, 3, 4], rng.randrange(1, 5)) for _ in range(nv)]
        rows = [{"kind": "return", "variables": [rng.randrange(nv) for _ in range(1+rng.randrange(6))]}
                for _ in range(1+serial % 3)]
        problem = {"size": 5, "initial_domains": ds, "constraints": rows}
        result = propagate(problem, paths5)
        replay(problem, result, paths5)
        final = expanded_domains(result)
        true = 0
        for values in product(*ds):
            assignments += 1
            if all(literal_word_valid([values[v] for v in row["variables"]], 5) for row in rows):
                assert all(q in final[v] for v, q in enumerate(values))
                true += 1
                retained += 1
        if result["outcome"] == "contradiction":
            assert true == 0
        global_cases += 1
    # Existing immutable plants supply literal decks, all191 suffix equalities,
    # and the two reset policies; truth is used only after propagation.
    plant_path = ROOT / "results/prefix_right_probe.json"
    plant_source = json.loads(plant_path.read_text(encoding="utf-8"))
    _, raw_specs = prior.load_contexts()
    specs = [{**s, "length": s["length"]-1} for s in raw_specs]
    paths83 = PositionPaths(83)
    plants = []
    for plant in plant_source["controls"]["full_nine_message_plants"]:
        cipher, ranks = plant["ciphertext"], plant["plaintext_positions"]
        for name, seq in ranks.items():
            assert prior.encode(seq, plant["initial_decks"][name]) == cipher[name]
            assert prior.decode_positions(cipher[name], plant["initial_decks"][name]) == seq
        problem = make_problem(cipher, specs, prior.BOOKS[plant["rank_family"]], plant["common_reset"])
        result = propagate(problem, paths83)
        replay(problem, result, paths83)
        assert result["outcome"] == "incomplete_nonempty_domains"
        final = expanded_domains(result)
        for v, members in enumerate(problem["members"]):
            assert all(ranks[name][i] in final[v] for name, i in members)
        plants.append({"common_reset": plant["common_reset"], "rank_family": plant["rank_family"],
                       "events": sum(map(len, ranks.values())), "suffix_columns": 191,
                       "consecutive_returns": sum(row["kind"] == "return" for row in problem["constraints"]),
                       "late_window_first_actions_all_distinct": plant["late_window_first_actions_all_distinct"],
                       "all_true_ranks_retained": True, "passes": result["passes"],
                       "domain_reductions": len(result["reductions"]), "known_key_physical_replay": True})
    return {"seed": 8311102, "literal_occurrence_domain_comparisons": comparisons,
            "literal_rank_words_enumerated": words, "repeated_global_variable_problems": global_cases,
            "literal_global_assignments_enumerated": assignments, "literal_global_solutions_retained": retained,
            "multi_pass_repeated_variable_regression": {"problem": regression, "result": regression_result,
                                                        "literal_solutions": literal_solutions},
            "full_nine_planted_control_source": str(plant_path.relative_to(ROOT)).replace("\\", "/"),
            "full_nine_planted_control_source_sha256": hashlib.sha256(plant_path.read_bytes()).hexdigest(),
            "full_nine_plants": plants}


def minimized_certificate(problem, result, paths):
    """Deletion-minimal original row subset for this necessary filter."""
    chosen = sorted({r["constraint"] for r in result["reductions"]})
    def run(indices):
        small = {**problem, "constraints": [problem["constraints"][i] for i in indices]}
        return small, propagate(small, paths)
    small, proof = run(chosen)
    assert proof["outcome"] == "contradiction"
    for ci in list(chosen):
        test = [i for i in chosen if i != ci]
        trial, outcome = run(test)
        if outcome["outcome"] == "contradiction":
            chosen, small, proof = test, trial, outcome
    replay(small, proof, paths)
    assert all(run([i for i in chosen if i != ci])[1]["outcome"] != "contradiction" for ci in chosen)
    return {"minimality": "Deleting any single retained original row prevents this filter's contradiction; action-class assumptions unchanged.",
            "original_constraint_indices": chosen, "original_constraints": small["constraints"],
            "proof": proof, "empty_variable_events": problem["members"][proof["empty_variable"]]}


def main():
    checks = controls()
    raw, raw_specs = prior.load_contexts()
    cipher = {name: seq[1:] for name, seq in raw.items()}
    specs = [{**s, "length": s["length"]-1} for s in raw_specs]
    paths = PositionPaths(83)
    audits = []
    for policy in ("independent_resets_no_motifs", "independent_resets_191_registered_suffixes",
                   "common_reset_191_registered_suffixes"):
        conditional = policy != "independent_resets_no_motifs"
        common = policy.startswith("common")
        for family, book in prior.BOOKS.items():
            problem = make_problem(cipher, specs if conditional else [], book, common)
            result = propagate(problem, paths)
            replay(problem, result, paths)
            audit = {"policy": policy, "rank_family": family, "allowed_ranks": book,
                     "action_classes": len(problem["members"]), "two_gap_relations": 1009,
                     "consecutive_return_relations": sum(c["kind"] == "return" for c in problem["constraints"]),
                     "maximum_return_gap": max(len(c["variables"]) for c in problem["constraints"] if c["kind"] == "return"),
                     "literal_prefix_classes_assumed": common,
                     "paired_suffix_columns_assumed": 191 if conditional else 0,
                     "result": result}
            if result["outcome"] == "contradiction":
                audit["minimized_necessary_certificate"] = minimized_certificate(problem, result, paths)
            audits.append(audit)
            print(json.dumps({"policy": policy, "family": family, "outcome": result["outcome"],
                              "passes": result["passes"], "reductions": len(result["reductions"])}), flush=True)
    result = {"status": "RIGHT PREFIX-REVERSE CONSECUTIVE RETURN NECESSARY FILTER; no Eye key or plaintext",
              "frozen_rule": "emit D[p]; reverse physical positions0..p; cyclic right rotate1",
              "position_recurrence": "z_next=((q-z if z<=q else z)+1)modN; intermediate q!=z; final q=z",
              "return_initial_target_slot": 1, "deck_size": 83, "marker_policy": "separate; zero-based body indices",
              "corpus_sha256": hashlib.sha256((ROOT / "data/derived/messages.json").read_bytes()).hexdigest(),
              "prior_probe_source_sha256": hashlib.sha256(Path(prior.__file__).read_bytes()).hexdigest(),
              "controls": checks, "audits": audits,
              "limits": ["Each return word relaxes repeated global variables; per-occurrence supports are intersected, preserving necessity.",
                         "Nonempty domains do not establish a simultaneous rank assignment, common initial deck, decoder or plaintext.",
                         "The 191 suffix-action equalities are conditional; common ciphertext prefixes are used only for common reset.",
                         "Frozen ASCII prior conclusions do not exclude arbitrary plaintext position codes.",
                         "No initial coordinate gauge, guessed plaintext, codebook search or Eye unknown-key solver is used."]}
    path = ROOT / "results/prefix_right_returns.json"
    path.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
