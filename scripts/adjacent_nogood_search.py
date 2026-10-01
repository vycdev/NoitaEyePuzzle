"""Online fixed-prior path-nogood candidate filtering; no archive input."""
from __future__ import annotations

from itertools import permutations
from pathlib import Path
import argparse
import hashlib
import json
import random
import time

import adjacent_lazy_decoder as base
import adjacent_nogood_support as support
import adjacent_rotation_bv as registry

ROOT = Path(__file__).resolve().parents[1]
N11_FROZEN_Q = (0, 2, 4, 7)


class LearnedSearch(support.SupportSearch):
    def __init__(self, *args, learn=True, capture_all=False, **kwargs):
        super().__init__(*args, **kwargs)
        assert self.support_bound is None, "Unknown-support/domain failures cannot use local frozen-Q nogoods"
        self.learn, self.capture_all = learn, capture_all
        self.groups, self.group_indices = {}, {}
        self.card_groups = [[] for _ in range(self.n)]
        self.work = {"frozen_rank_failures": 0, "unique_learned_vectors": 0,
                     "repeated_learned_vectors": 0, "learned_support_sets": 0,
                     "path_certificates_replayed": 0, "selected_card_filter_calls": 0,
                     "support_groups_considered": 0, "fully_bound_group_queries": 0,
                     "vector_lookup_queries": 0, "literal_bytes_constructed": 0,
                     "candidate_assignments_skipped": 0, "all_candidates_cached_bad": 0}
        self.saved_certificates = []

    def record_failure(self, at, rank, assigned):
        self.work["frozen_rank_failures"] += 1
        if not self.learn:
            return
        cards = tuple(self.path_cards[at])
        assert all(assigned[c] >= 0 for c in cards)
        vector = bytes(assigned[c] for c in cards)
        if cards not in self.groups:
            self.groups[cards] = set()
            self.group_indices[cards] = {c: i for i, c in enumerate(cards)}
            for c in cards:
                self.card_groups[c].append(cards)
            self.work["learned_support_sets"] += 1
        if vector in self.groups[cards]:
            self.work["repeated_learned_vectors"] += 1
            return
        certificate = {"size": self.n, "frozen_allowed_ranks": list(self.allowed),
                       "fixed_common_first_anchor": self.anchor,
                       "failed_location": self.locations[at],
                       "ciphertext_prefix": list(self.path_cipher[at]),
                       "failed_rank": rank, "support_literals": [[c, assigned[c]] for c in cards],
                       "support_is_sufficient_not_proven_minimal": True}
        support.verify_certificate(certificate)
        self.work["path_certificates_replayed"] += 1
        self.groups[cards].add(vector)
        self.work["unique_learned_vectors"] += 1
        if self.capture_all or len(self.saved_certificates) < 4:
            self.saved_certificates.append(certificate)

    def filter_selected(self, card, values, assigned):
        if not self.learn:
            return values
        self.work["selected_card_filter_calls"] += 1
        retained = list(values)
        for cards in self.card_groups[card]:
            self.work["support_groups_considered"] += 1
            if any(assigned[c] < 0 for c in cards if c != card):
                continue
            self.work["fully_bound_group_queries"] += 1
            at = self.group_indices[cards][card]
            query = bytearray(assigned[c] if c != card else 0 for c in cards)
            filtered = []
            for token in retained:
                query[at] = token
                self.work["vector_lookup_queries"] += 1
                self.work["literal_bytes_constructed"] += len(query)
                if bytes(query) in self.groups[cards]:
                    self.work["candidate_assignments_skipped"] += 1
                else:
                    filtered.append(token)
            retained = filtered
            if not retained:
                self.work["all_candidates_cached_bad"] += 1
                break
        return retained

    def recurse(self, assigned, inverse, frontier, domains, used):
        if self.frames:
            old, order = self.frames[-1]
            added = [c for c, token in enumerate(assigned) if token >= 0 and old[c] < 0]
            assert len(added) == 1
            order = order+added
        else:
            order = []
        self.frames.append((assigned, order))
        try:
            return self.walk(assigned, inverse, frontier, domains, used)
        finally:
            self.frames.pop()

    def walk(self, assigned, inverse, frontier, domains, used):
        if self.limit_reached():
            return False
        self.stats["search_nodes"] += 1
        self.stats["maximum_assigned_cards"] = max(self.stats["maximum_assigned_cards"], sum(t >= 0 for t in assigned))
        self.stats["maximum_frontier"] = max(self.stats["maximum_frontier"], len(frontier))
        used = self.settle(assigned, inverse, frontier, domains, used)
        if used is None:
            self.stats["pruned_states"] += 1
            return True
        if not frontier:
            cards = [c for c, t in enumerate(assigned) if t < 0]
            tokens = [t for t, c in enumerate(inverse) if c < 0]
            for tail in permutations(tokens):
                if self.limit_reached():
                    return False
                if self.stats["terminal_permutations_checked"] >= self.node_limit:
                    self.stop_reason = "terminal_permutation_limit"
                    return False
                self.stats["terminal_permutations_checked"] += 1
                complete = list(inverse)
                for c, token in zip(cards, tail):
                    complete[token] = c
                self.solutions.append({"initial_token_order": complete, "used_training_ranks": list(base.bits(used)),
                                       "unobserved_cards_at_completion": cards,
                                       "completion_fixed_by_bijection": len(cards) <= 1})
                if self.solution_limit is not None and len(self.solutions) >= self.solution_limit:
                    self.stop_reason = "solution_limit"
                    return False
            return True
        groups = {}
        for at in sorted(frontier):
            groups.setdefault(self.nodes[at]["card"], []).append(at)
        possible = {}
        for card, occurrences in groups.items():
            possible[card] = self.candidates(card, occurrences, inverse, frontier, domains, used)
            if not possible[card]:
                self.stats["pruned_states"] += 1
                return True
        if not self.ready_filter(groups, possible, frontier):
            self.stats["pruned_states"] += 1
            return True
        # Baseline scores are evaluated before cache filtering. Clauses do not
        # prioritize cards or alter token order; they only omit disproved values.
        card = min(groups, key=lambda c: (len(possible[c]), -len(groups[c]),
                                         -self.card_degree[c] if self.degree_order else 0, c))
        values = self.filter_selected(card, possible[card], assigned)
        if not values:
            self.stats["pruned_states"] += 1
            return True
        if len(values) == 1:
            self.stats["singleton_card_assignments"] += 1
        else:
            self.stats["assigned_card_branches"] += 1
        for token in values:
            if self.limit_reached():
                return False
            next_assigned, next_inverse = list(assigned), list(inverse)
            next_assigned[card], next_inverse[token] = token, card
            if not self.recurse(next_assigned, next_inverse, dict(frontier), list(domains), used):
                return False
        return True

    def run(self):
        result = base.LazySearch.run(self)
        result["fixed_prior_online_learning"] = self.learn
        result["baseline_card_scores_and_token_order_preserved"] = True
        result["nogood_work"] = dict(self.work)
        result["example_certificates"] = self.saved_certificates
        result["archive_or_frequency_prior_used"] = False
        return result


def frozen_small():
    # Freeze Q before producing new ciphertext. The template contributes only
    # a key and temporal equality/head-coverage pattern, never inference input.
    template = registry.load_case("small")
    rename = dict(zip(template["codebook"], N11_FROZEN_Q))
    plain = {name: [rename[q] for q in values] for name, values in template["plaintext_positions"].items()}
    cipher = {name: registry.encode(values, template["initial_order"]) for name, values in plain.items()}
    return {"size": 11, "seed": "fixedQ-template8304101", "initial_order": template["initial_order"],
            "plaintext_positions": plain, "ciphertext": cipher, "specs": template["specs"],
            "declared_frozen_prior": list(N11_FROZEN_Q)}


def controls():
    rng = random.Random(8306401)
    rows, clauses_checked, matching_completions = [], 0, 0
    for n in (4, 5):
        for serial in range(12):
            allowed = tuple(q for q in range(n) if q != (0 if serial % 3 == 0 else 1))
            later = [q for q in allowed if q != 1]
            key = list(range(n)); rng.shuffle(key)
            first = rng.choice(allowed)
            plain = {name: [first if serial % 2 else rng.choice(allowed)]+[rng.choice(later) for _ in range(15)] for name in ("a", "b", "c")}
            plain["b"][7:10] = plain["a"][4:7]
            cipher = {name: registry.encode(values, key) for name, values in plain.items()}
            specs = [{"family": "control_word", "reference": ["a", 4], "other": ["b", 7], "length": 3}]
            exact = [list(order) for order in permutations(range(n)) if registry.satisfies(
                {name: registry.decode(seq, order) for name, seq in cipher.items()}, specs, None, allowed)]
            for learn in (False, True):
                search = LearnedSearch(cipher, specs, n, allowed=allowed, normalize_common_first=bool(serial % 2),
                                       solution_limit=None, node_limit=1000000, learn=learn, capture_all=True)
                result = search.run()
                actual = []
                for solution in result["solutions"]:
                    cycle = solution["initial_token_order"]
                    if serial % 2:
                        for p in allowed:
                            head = (-p) % n
                            actual.append(cycle[head:]+cycle[:head])
                    else:
                        actual.append(cycle)
                assert result["search_exhausted"] and sorted(actual) == sorted(exact)
                for cert in result["example_certificates"]:
                    support.verify_certificate(cert)
                    clauses_checked += 1
                    literals = dict(cert["support_literals"])
                    anchor = cert["fixed_common_first_anchor"]
                    for order in permutations(range(n)):
                        token_order = list(order)
                        if anchor is not None:
                            at = token_order.index(anchor)
                            token_order = token_order[at:]+token_order[:at]
                        if all(token_order.index(c) == token for c, token in literals.items()):
                            assert registry.decode(cert["ciphertext_prefix"], list(order))[-1] not in allowed
                            matching_completions += 1
                rows.append({"size": n, "fixture": serial, "learning": learn,
                             "normalized": bool(serial % 2), "literal_survivors": len(exact),
                             "every_literal_key_set_matches": True, "search_nodes": result["statistics"]["search_nodes"],
                             "nogood_work": result["nogood_work"]})
    rejected_unknown = False
    try:
        LearnedSearch({"a": [0]}, [], 4, allowed=(0, 2), support_bound=2)
    except AssertionError:
        rejected_unknown = True
    assert rejected_unknown
    return {"complete_key_cases": rows, "all_learned_clauses_individually_checked": clauses_checked,
            "all_matching_outside_path_completions_rejected": matching_completions,
            "unknown_support_bound_learning_rejected": True}


def exact_inputs(plant, node_limit):
    cipher, specs, _ = registry.select_training(plant["ciphertext"], plant["specs"])
    small = plant["size"] == 11
    return {"size": plant["size"], "training_ciphertext": cipher,
            "rank_equality_windows": specs,
            "frozen_allowed_ranks": list(N11_FROZEN_Q if small else base.FROZEN_ASCII),
            "normalize_common_first": not small, "node_limit": node_limit,
            "solution_limit": None if small else 1,
            "known_plaintext_or_true_key": None, "unknown_support_bound": None}


def replay_archive(path):
    archive = json.loads(path.read_text(encoding="utf-8"))
    sat, unknown, saved_certificates, originally_verified = 0, 0, 0, 0
    for attempt in archive["attempts"]:
        record = attempt["record"]
        assert not record["eye_attempted"] and not record["true_key_or_numeric_plaintext_supplied"]
        plant = frozen_small() if record["case"] == "small" else registry.load_case(
            "plant", codebook_prior="ascii32-upper-space", match_prefixes=True)
        assert record["seed"] == plant["seed"]
        inference = record["inference"]
        expected = exact_inputs(plant, inference["terminal_permutation_limit"])
        assert attempt["regenerated_truth_free_inputs"] == expected
        assert inference["support_bound"] is None and list(inference["declared_allowed_ranks"]) == expected["frozen_allowed_ranks"]
        assert not inference["archive_or_frequency_prior_used"]
        work = inference["nogood_work"]
        assert work["path_certificates_replayed"] == work["unique_learned_vectors"]
        originally_verified += work["path_certificates_replayed"]
        for certificate in inference["example_certificates"]:
            support.verify_certificate(certificate)
            saved_certificates += 1
        cipher, specs, withheld = registry.select_training(plant["ciphertext"], plant["specs"])
        assert base.evaluate_plant(inference, plant, cipher, specs, withheld) == record["validation"]
        if inference["status"] == "sat":
            assert inference["search_exhausted"] and len(inference["solutions"]) == 1
            assert record["validation"][0]["true_relative_initial_order_among_heads"]
            assert all(row["all_compatible_heads_predict_full_sequence_correctly"] for row in record["validation"][0]["wholly_withheld"])
            sat += 1
        else:
            assert inference["status"] == "unknown" and not inference["solutions"] and not inference["search_exhausted"]
            unknown += 1
    return {"archived_attempts": len(archive["attempts"]), "saved_unique_SAT_keys_replayed": sat,
            "unknown_records_without_negative_claim": unknown, "saved_path_certificates_replayed": saved_certificates,
            "reported_original_unique_clause_replays": originally_verified,
            "full_original_clause_sets_exported": False, "search_not_regenerated": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("controls", "search"), default="controls")
    parser.add_argument("--case", choices=("small", "plant"), default="plant")
    parser.add_argument("--node-limit", type=int, default=100000)
    parser.add_argument("--no-learning", action="store_true")
    parser.add_argument("--replay-result", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT/"results"/"adjacent_nogood_search.json")
    args = parser.parse_args()
    if args.replay_result:
        print(json.dumps(replay_archive(args.replay_result)))
        return
    started = time.perf_counter()
    if args.mode == "controls":
        result = {"controls": controls(), "eye_attempted": False,
                  "status": "Exact fixed-prior tiny learned-key projection controls."}
    else:
        plant = frozen_small() if args.case == "small" else registry.load_case(
            "plant", codebook_prior="ascii32-upper-space", match_prefixes=True)
        cipher, specs, withheld = registry.select_training(plant["ciphertext"], plant["specs"])
        inputs = exact_inputs(plant, args.node_limit)
        search = LearnedSearch(inputs["training_ciphertext"], inputs["rank_equality_windows"], inputs["size"],
                               allowed=inputs["frozen_allowed_ranks"], normalize_common_first=inputs["normalize_common_first"],
                               node_limit=inputs["node_limit"], solution_limit=inputs["solution_limit"], learn=not args.no_learning)
        inference = search.run()
        result = {"case": args.case, "seed": plant["seed"], "inference": inference,
                  "validation": base.evaluate_plant(inference, plant, cipher, specs, withheld),
                  "heldout_scope": base.heldout_scope(plant, cipher, withheld),
                  "truth_free_inference_inputs": inputs,
                  "true_key_or_numeric_plaintext_supplied": False, "eye_attempted": False}
    result["source_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    result["base_source_sha256"] = hashlib.sha256(Path(base.__file__).read_bytes()).hexdigest()
    result["support_source_sha256"] = hashlib.sha256(Path(support.__file__).read_bytes()).hexdigest()
    base.save_json(args.output, result)
    print(json.dumps({"mode": args.mode, "case": args.case if args.mode == "search" else None,
                      "status": result.get("inference", {}).get("status", result.get("status")),
                      "statistics": result.get("inference", {}).get("statistics"),
                      "nogood_work": result.get("inference", {}).get("nogood_work"),
                      "elapsed_seconds": round(time.perf_counter()-started, 3), "output": str(args.output)}))


if __name__ == "__main__":
    main()
