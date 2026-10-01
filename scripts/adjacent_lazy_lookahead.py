"""Optional exact latent-child consistency experiment; stable decoder unchanged."""
from __future__ import annotations

from collections import Counter, deque
from itertools import permutations, product
from pathlib import Path
import argparse
import hashlib
import json
import random
import time

import adjacent_lazy_decoder as base
import adjacent_rotation_bv as registry

ROOT = Path(__file__).resolve().parents[1]


def perfect_matching(domains):
    """Exact existence of distinct tokens, without selecting a fitted key."""
    cards = sorted(domains, key=lambda c: (domains[c].bit_count(), c))
    owners = {}

    def augment(card, seen):
        for token in base.bits(domains[card]):
            if token in seen:
                continue
            seen.add(token)
            if token not in owners or augment(owners[token], seen):
                owners[token] = card
                return True
        return False

    return all(augment(card, set()) for card in cards)


def rank_runs(mask):
    runs = []
    start = previous = None
    for q in base.bits(mask):
        if start is None:
            start = previous = q
        elif q == previous+1:
            previous = q
        else:
            runs.append((start, previous+1))
            start = previous = q
    if start is not None:
        runs.append((start, previous+1))
    return runs


def token_prefix(tokens):
    prefix = [0]
    for token in tokens+tokens:
        prefix.append(prefix[-1] ^ (1 << token))
    return prefix


def post_rank_tokens(tokens, prefix, selected, ranks, runs):
    """Exact image of rank intervals under rotate then top/successor swap."""
    support = 0
    for a, b in runs:
        support ^= prefix[selected+b] ^ prefix[selected+a]
    if bool(ranks & 1) != bool(ranks & 2):
        support ^= (1 << tokens[selected]) ^ (1 << tokens[(selected+1) % len(tokens)])
    return support


def arc_filter(domains, relations, counters):
    """Each matrix is the conjunction for the same ordered card pair."""
    incident = {c: [] for c in domains}
    rows = sorted(relations)
    for at, (a, b) in enumerate(rows):
        incident[a].append(at)
        if a != b:
            incident[b].append(at)
    queue, pending = deque(range(len(rows))), set(range(len(rows)))
    while queue:
        at = queue.popleft()
        pending.remove(at)
        a, b = rows[at]
        matrix = relations[a, b]
        left, right = domains[a], domains[b]
        counters["arc_applications"] += 1
        keep_left, keep_right = 0, 0
        for token in base.bits(left):
            support = matrix.get(token, 0) & right
            counters["arc_token_tests"] += 1
            if a == b:
                support &= 1 << token
            if support:
                keep_left |= 1 << token
                keep_right |= support
        if not keep_left or not keep_right:
            return False
        for card, mask in ((a, keep_left), (b, keep_right)):
            if mask != domains[card]:
                counters["arc_token_removals"] += (domains[card] & ~mask).bit_count()
                domains[card] = mask
                for other in incident[card]:
                    if other not in pending:
                        queue.append(other)
                        pending.add(other)
    return True


class ChildSearch(base.LazySearch):
    def __init__(self, *args, latent_child=True, matching=True, baseline_mrv=False, **kwargs):
        super().__init__(*args, **kwargs)
        self.latent_child, self.matching = latent_child, matching
        self.baseline_mrv = baseline_mrv
        self.extra = {"consistency_calls": 0, "conditional_token_rank_pairs": 0,
                      "matrices_built": 0, "arc_applications": 0,
                      "arc_token_tests": 0, "arc_token_removals": 0,
                      "matching_calls": 0, "matching_domain_edges": 0,
                      "latent_rejections": 0, "matching_rejections": 0,
                      "exposed_candidate_tokens_removed": 0,
                      "maximum_constraint_cards": 0, "interval_XOR_queries": 0}
        self.failures, self.failure_depths = Counter(), Counter()
        self.active_depth = 0
        self.context_inverse, self.context_domains = None, None
        self.runs_cache = {}
        self.raw_choice_counts = {}

    def recurse(self, assigned, inverse, frontier, domains, used):
        self.active_depth = sum(t >= 0 for t in assigned)
        if not self.baseline_mrv:
            return super().recurse(assigned, inverse, frontier, domains, used)
        if self.limit_reached():
            return False
        self.stats["search_nodes"] += 1
        self.stats["maximum_assigned_cards"] = max(self.stats["maximum_assigned_cards"], self.active_depth)
        self.stats["maximum_frontier"] = max(self.stats["maximum_frontier"], len(frontier))
        used = self.settle(assigned, inverse, frontier, domains, used)
        if used is None:
            self.stats["pruned_states"] += 1
            return True
        if not frontier:
            cards = [c for c, token in enumerate(assigned) if token < 0]
            tokens = [token for token, c in enumerate(inverse) if c < 0]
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
        # Only the old exposed-domain sizes score MRV. The latent filter can
        # delete impossible values but cannot promote a different card here.
        card = min(groups, key=lambda c: (self.raw_choice_counts[c], -len(groups[c]),
                                         -self.card_degree[c] if self.degree_order else 0, c))
        if len(possible[card]) == 1:
            self.stats["singleton_card_assignments"] += 1
        else:
            self.stats["assigned_card_branches"] += 1
        for token in possible[card]:
            if self.limit_reached():
                return False
            next_assigned, next_inverse = list(assigned), list(inverse)
            next_assigned[card], next_inverse[token] = token, card
            if not self.recurse(next_assigned, next_inverse, dict(frontier), list(domains), used):
                return False
        return True

    def set_rank(self, domains, cls, rank, used):
        before = domains[cls]
        value = super().set_rank(domains, cls, rank, used)
        if value is None:
            if not before & (1 << rank):
                if self.allowed is not None and rank not in self.allowed:
                    reason = "known_card_rank_outside_frozen_prior"
                elif before.bit_count() == 1:
                    reason = "known_card_disagrees_with_fixed_rank_class"
                else:
                    reason = "known_card_rank_outside_propagated_domain"
            elif self.support_bound is not None and (used | (1 << rank)).bit_count() > self.support_bound:
                reason = "support_cardinality"
            else:
                reason = "rank_fixing_breaks_domain_relations"
            self.failures[reason] += 1
            self.failure_depths[self.active_depth] += 1
        return value

    def candidates(self, card, occurrences, inverse, frontier, domains, used):
        self.context_inverse, self.context_domains = inverse, domains
        values = super().candidates(card, occurrences, inverse, frontier, domains, used)
        if not values:
            self.failures["ready_card_has_no_initial_token"] += 1
            self.failure_depths[self.active_depth] += 1
        return values

    def ready_filter(self, groups, possible, frontier):
        if not super().ready_filter(groups, possible, frontier):
            self.failures["base_ready_equality_or_Hall"] += 1
            self.failure_depths[self.active_depth] += 1
            return False
        self.raw_choice_counts = {card: len(values) for card, values in possible.items()}
        if not self.latent_child:
            return True
        self.extra["consistency_calls"] += 1
        inverse, rank_domains = self.context_inverse, self.context_domains
        assigned = {card: token for token, card in enumerate(inverse) if card >= 0}
        available = sum(1 << token for token, card in enumerate(inverse) if card < 0)
        domains = {card: sum(1 << token for token in values) for card, values in possible.items()}
        relations = {}
        for a, occurrences in groups.items():
            for at in occurrences:
                tokens = frontier[at]
                positions = {token: rank for rank, token in enumerate(tokens)}
                prefix = token_prefix(tokens)
                children = list(self.nodes[at]["children"].values())
                if not children:
                    continue
                for child in children:
                    b = self.nodes[child]["card"]
                    if b not in domains:
                        domains[b] = (1 << assigned[b]) if b in assigned else available
                    matrix = {}
                    child_ranks = rank_domains[self.classes[child]]
                    if child_ranks not in self.runs_cache:
                        self.runs_cache[child_ranks] = rank_runs(child_ranks)
                    runs = self.runs_cache[child_ranks]
                    for token in possible[a]:
                        rank = positions[token]
                        support = post_rank_tokens(tokens, prefix, rank, child_ranks, runs)
                        self.extra["conditional_token_rank_pairs"] += child_ranks.bit_count()
                        self.extra["interval_XOR_queries"] += len(runs)
                        matrix[token] = support
                    key = a, b
                    if key in relations:
                        matrix = {token: mask & relations[key].get(token, 0) for token, mask in matrix.items()}
                    relations[key] = matrix
                    self.extra["matrices_built"] += 1
        self.extra["maximum_constraint_cards"] = max(self.extra["maximum_constraint_cards"], len(domains))
        if not arc_filter(domains, relations, self.extra):
            self.extra["latent_rejections"] += 1
            self.failures["latent_child_arc_inconsistent"] += 1
            self.failure_depths[self.active_depth] += 1
            return False
        unassigned_domains = {card: mask for card, mask in domains.items() if card not in assigned}
        if self.matching and unassigned_domains and min(mask.bit_count() for mask in unassigned_domains.values()) < len(unassigned_domains):
            self.extra["matching_calls"] += 1
            self.extra["matching_domain_edges"] += sum(mask.bit_count() for mask in unassigned_domains.values())
            if not perfect_matching(unassigned_domains):
                self.extra["matching_rejections"] += 1
                self.failures["latent_initial_token_matching_impossible"] += 1
                self.failure_depths[self.active_depth] += 1
                return False
        for card, before in list(possible.items()):
            kept = [token for token in before if domains[card] & (1 << token)]
            self.extra["exposed_candidate_tokens_removed"] += len(before)-len(kept)
            possible[card] = kept
        return True

    def run(self):
        result = super().run()
        result["latent_child_arc_consistency"] = self.latent_child
        result["latent_injective_matching"] = self.matching
        result["baseline_exposed_MRV_scores_preserved"] = self.baseline_mrv
        result["lookahead_work"] = dict(self.extra)
        result["failure_reasons"] = dict(sorted(self.failures.items()))
        result["failure_assigned_card_depths"] = {str(k): v for k, v in sorted(self.failure_depths.items())}
        return result


def controls():
    rng = random.Random(8306201)
    records = []
    for n in (4, 5):
        for serial in range(10):
            key = list(range(n))
            rng.shuffle(key)
            allowed = tuple(q for q in range(n) if q != (0 if serial % 3 == 0 else 1))
            later = [q for q in allowed if q != 1]
            first = rng.choice(allowed)
            plain = {name: [first if serial % 2 else rng.choice(allowed)]+[rng.choice(later) for _ in range(12+serial % 4)] for name in ("a", "b", "c")}
            # A late action pair, whose rank equality is provided without plaintext.
            plain["b"][5:8] = plain["a"][3:6]
            cipher = {name: registry.encode(values, key) for name, values in plain.items()}
            specs = [{"family": "control", "reference": ["a", 3], "other": ["b", 5], "length": 3}]
            exact = [list(order) for order in permutations(range(n)) if registry.satisfies(
                {name: registry.decode(seq, order) for name, seq in cipher.items()}, specs, None, allowed)]
            normalize = bool(serial % 2)
            for baseline_mrv in (False, True):
                search = ChildSearch(cipher, specs, n, allowed=allowed, normalize_common_first=normalize,
                                     solution_limit=None, node_limit=1000000, baseline_mrv=baseline_mrv)
                result = search.run()
                actual = []
                for solution in result["solutions"]:
                    cycle = solution["initial_token_order"]
                    if normalize:
                        for p in allowed:
                            head = (-p) % n
                            actual.append(cycle[head:]+cycle[:head])
                    else:
                        actual.append(cycle)
                assert result["search_exhausted"] and sorted(actual) == sorted(exact)
                assert key in actual
                records.append({"size": n, "fixture": serial, "normalized_common_first": normalize,
                                "baseline_exposed_MRV_scores_preserved": baseline_mrv,
                                "full_relative_orders_checked": 24 if n == 4 else 120,
                                "literal_survivors": len(exact), "search_nodes": result["statistics"]["search_nodes"],
                                "lookahead_work": result["lookahead_work"],
                                "every_literal_key_survives_and_no_extra_key_returned": True})
    # Matrices and matching are independently checked by full Cartesian assignments.
    projection_cases = 0
    for n in (4, 5):
        for _ in range(30):
            domains = {c: sum(1 << t for t in rng.sample(range(n), rng.randrange(1, n+1))) for c in range(3)}
            relations = {}
            for a, b in ((0, 1), (0, 2), (1, 2)):
                matrix = {t: sum(1 << u for u in range(n) if rng.randrange(3)) for t in range(n)}
                relations[a, b] = matrix
            true_assignments = [choice for choice in product(*(list(base.bits(domains[c])) for c in range(3)))
                                if len(set(choice)) == 3 and all(relations[a, b][choice[a]] & (1 << choice[b]) for a, b in relations)]
            filtered = dict(domains)
            counters = Counter()
            consistent = arc_filter(filtered, relations, counters)
            if consistent:
                consistent = perfect_matching(filtered)
            if not consistent:
                assert not true_assignments
            else:
                assert all(all(filtered[c] & (1 << choice[c]) for c in range(3)) for choice in true_assignments)
            projection_cases += 1
    image_cases = 0
    for n in (4, 5):
        for tokens in permutations(range(n)):
            prefix = token_prefix(tokens)
            for selected in range(n):
                after = base.rotate_swap(tokens, selected)
                for mask in range(1 << n):
                    expected = sum(1 << after[q] for q in base.bits(mask))
                    assert post_rank_tokens(tokens, prefix, selected, mask, rank_runs(mask)) == expected
                    image_cases += 1
    for _ in range(100):
        tokens = list(range(83))
        rng.shuffle(tokens)
        tokens = tuple(tokens)
        selected = rng.randrange(83)
        mask = sum(1 << q for q in rng.sample(range(83), rng.randrange(84)))
        after = base.rotate_swap(tokens, selected)
        assert post_rank_tokens(tokens, token_prefix(tokens), selected, mask, rank_runs(mask)) == sum(1 << after[q] for q in base.bits(mask))
        image_cases += 1
    return {"complete_key_cases": records, "arbitrary_binary_projection_cases": projection_cases,
            "interval_token_mask_image_checks": image_cases,
            "all_complete_literal_keys_preserved": True}


def replay_archive(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    sat, unknown = 0, 0
    for attempt in data["attempts"]:
        record = attempt["record"]
        assert record["case"] in ("small", "plant") and not record["eye_attempted"]
        assert not record["known_plaintext_or_true_key_supplied"]
        plant = registry.load_case("small") if record["case"] == "small" else registry.load_case(
            "plant", codebook_prior="ascii32-upper-space", match_prefixes=True)
        assert plant["seed"] == record["seed"]
        cipher, specs, withheld = registry.select_training(plant["ciphertext"], plant["specs"])
        run = record["inference"]
        assert run["training_events"] == sum(map(len, cipher.values()))
        assert run["training_window_specs"] == specs
        assert base.evaluate_plant(run, plant, cipher, specs, withheld) == record["validation"]
        if run["status"] == "sat":
            assert run["search_exhausted"] and len(run["solutions"]) == 1
            assert record["validation"][0]["true_relative_initial_order_among_heads"]
            sat += 1
        else:
            assert run["status"] == "unknown" and not run["search_exhausted"] and not run["solutions"]
            unknown += 1
    return {"archived_attempts": len(data["attempts"]), "saved_unique_SAT_keys_replayed": sat,
            "unknown_records_without_candidate_or_negative_claim": unknown,
            "solver_dependencies": [], "search_measurements_not_regenerated": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("controls", "search"), default="controls")
    parser.add_argument("--case", choices=("small", "plant"), default="plant")
    parser.add_argument("--node-limit", type=int, default=100000)
    parser.add_argument("--no-lookahead", action="store_true")
    parser.add_argument("--no-matching", action="store_true")
    parser.add_argument("--baseline-mrv", action="store_true")
    parser.add_argument("--seconds", type=float)
    parser.add_argument("--replay-result", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT/"results"/"adjacent_lazy_lookahead.json")
    args = parser.parse_args()
    if args.replay_result:
        print(json.dumps(replay_archive(args.replay_result)))
        return
    started = time.perf_counter()
    if args.mode == "controls":
        result = {"controls": controls(), "eye_attempted": False,
                  "status": "Sound small projection controls; no N83 recovery claimed."}
    else:
        plant = registry.load_case("small") if args.case == "small" else registry.load_case(
            "plant", codebook_prior="ascii32-upper-space", match_prefixes=True)
        cipher, specs, withheld = registry.select_training(plant["ciphertext"], plant["specs"])
        allowed, support, normalize = (None, 4, False) if args.case == "small" else (base.FROZEN_ASCII, None, True)
        search = ChildSearch(cipher, specs, plant["size"], allowed=allowed, support_bound=support,
                             normalize_common_first=normalize, node_limit=args.node_limit,
                             time_limit=args.seconds, solution_limit=None if args.case == "small" else 1,
                             latent_child=not args.no_lookahead, matching=not args.no_matching,
                             baseline_mrv=args.baseline_mrv)
        run = search.run()
        result = {"case": args.case, "seed": plant["seed"], "inference": run,
                  "validation": base.evaluate_plant(run, plant, cipher, specs, withheld),
                  "heldout_scope": base.heldout_scope(plant, cipher, withheld),
                  "known_plaintext_or_true_key_supplied": False, "eye_attempted": False}
    result["source_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    result["base_source_sha256"] = hashlib.sha256(Path(base.__file__).read_bytes()).hexdigest()
    if args.seconds is not None:
        result["elapsed_seconds_optional_telemetry"] = time.perf_counter()-started
    base.save_json(args.output, result)
    print(json.dumps({"mode": args.mode, "case": args.case if args.mode == "search" else None,
                      "status": result.get("inference", {}).get("status", result.get("status")),
                      "statistics": result.get("inference", {}).get("statistics"),
                      "lookahead_work": result.get("inference", {}).get("lookahead_work"),
                      "elapsed_seconds": round(time.perf_counter()-started, 3), "output": str(args.output)}))


if __name__ == "__main__":
    main()
