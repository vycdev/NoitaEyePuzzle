"""Exact lazy initial-slot-token search for rotate / adjacent-swap.

Inference receives ciphertext, equality windows, and a declared rank prior
or support bound. Plant keys and plaintext are used only after inference.
The default runs small exhaustive and materialized stdlib controls.
"""
from __future__ import annotations

from collections import deque
from itertools import permutations, product
from pathlib import Path
import argparse
import hashlib
import json
import random
import time

import adjacent_rotation_bv as registry

ROOT = Path(__file__).resolve().parents[1]
FROZEN_ASCII = tuple([0]+list(range(33, 59)))


def rotate_swap(tokens, position):
    moved = tokens[position:]+tokens[:position]
    return (moved[1], moved[0])+moved[2:]


def bits(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length()-1
        mask ^= low


def rank_image(rank, n):
    assert rank != 1
    return 0 if rank == 0 else n+1-rank


class LazySearch:
    """Concrete token states; only bijective card assignment remains keyed."""

    def __init__(self, cipher, specs, n, allowed=None, support_bound=None,
                 normalize_common_first=False, use_two_gap=True,
                 node_limit=100000, time_limit=None, solution_limit=1,
                 hall_filter=True, degree_order=True, return_gap_max=0):
        self.cipher, self.specs, self.n = cipher, specs, n
        self.allowed = None if allowed is None else tuple(sorted(set(allowed)))
        self.support_bound = support_bound
        self.nodes, self.paths = registry.make_trie(cipher)
        self.node_limit, self.time_limit = node_limit, time_limit
        self.solution_limit, self.normalize = solution_limit, normalize_common_first
        self.hall_filter, self.degree_order = hall_filter, degree_order
        self.return_gap_max = return_gap_max
        self.stats = {"search_nodes": 0, "assigned_card_branches": 0,
                      "singleton_card_assignments": 0, "processed_trie_edges": 0,
                      "domain_reductions": 0, "pruned_states": 0,
                      "maximum_assigned_cards": 0, "maximum_frontier": 0,
                      "hall_reductions": 0, "hall_rejections": 0,
                      "ready_class_reductions": 0, "return_domain_reductions": 0,
                      "terminal_permutations_checked": 0}
        self.started = None
        self.stop_reason, self.solutions = None, []
        parent = list(range(len(self.nodes)))

        def find(x):
            while x != parent[x]:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for spec in specs:
            (a, ai), (b, bi) = spec["reference"], spec["other"]
            for k in range(spec["length"]):
                left, right = find(self.paths[a][ai+k]), find(self.paths[b][bi+k])
                parent[left] = right
        roots = sorted({find(i) for i in range(1, len(self.nodes))})
        indices = {root: i for i, root in enumerate(roots)}
        self.classes = [None]+[indices[find(i)] for i in range(1, len(self.nodes))]
        all_mask = (1 << n)-1 if allowed is None else sum(1 << p for p in self.allowed)
        self.domains = [all_mask]*len(roots)
        self.class_nodes = [[] for _ in roots]
        for at in range(1, len(self.nodes)):
            cls = self.classes[at]
            self.class_nodes[cls].append(at)
            if self.nodes[at]["parent"]:
                self.domains[cls] &= ~(1 << 1)
        relation_set = set()
        if use_two_gap:
            for name, seq in cipher.items():
                for event in range(2, len(seq)):
                    previous = self.classes[self.paths[name][event-1]]
                    current = self.classes[self.paths[name][event]]
                    relation_set.add((previous, current, seq[event] == seq[event-2]))
        self.relations = sorted(relation_set)
        self.return_words = []
        if return_gap_max:
            words = set()
            for name, seq in cipher.items():
                for start, end in registry.consecutive_returns(seq, return_gap_max):
                    words.add(tuple(self.classes[self.paths[name][event]] for event in range(start+1, end+1)))
            self.return_words = sorted(words)
        self.incident = [[] for _ in roots]
        for at, (a, b, _) in enumerate(self.relations):
            self.incident[a].append(at)
            if a != b:
                self.incident[b].append(at)
        for at, word in enumerate(self.return_words, len(self.relations)):
            for cls in sorted(set(word)):
                self.incident[cls].append(at)
        self.image_bits = [0 if p == 1 else 1 << rank_image(p, n) for p in range(n)]
        self.card_degree = [0]*n
        for at in range(1, len(self.nodes)):
            cls = self.classes[at]
            self.card_degree[self.nodes[at]["card"]] += 1+len(self.incident[cls])+len(self.class_nodes[cls])-1
        self.anchor = None
        initial = tuple(range(n))
        assigned = [-1]*n
        inverse = [-1]*n
        if normalize_common_first:
            children = list(self.nodes[0]["children"].values())
            assert len(children) == 1, "Common-first normalization requires one observed root edge"
            first = children[0]
            first_class = self.classes[first]
            assert self.class_nodes[first_class] == [first], "Unknown first-rank class must be independent"
            assert not self.incident[first_class]
            assert allowed is not None and support_bound is None, "Use explicit prior for unobserved first rank"
            self.anchor = self.nodes[first]["card"]
            assigned[self.anchor], inverse[0] = 0, self.anchor
            post_first = rotate_swap(initial, 0)
            frontier = {at: post_first for at in self.nodes[first]["children"].values()}
        else:
            frontier = {at: initial for at in self.nodes[0]["children"].values()}
        self.initial_state = (assigned, inverse, frontier, list(self.domains), 0)

    def limit_reached(self):
        if self.stats["search_nodes"] >= self.node_limit:
            self.stop_reason = "node_limit"
            return True
        if self.time_limit is not None and time.perf_counter()-self.started >= self.time_limit:
            self.stop_reason = "time_limit"
            return True
        return False

    def image(self, mask):
        out = 0
        for p in bits(mask):
            out |= self.image_bits[p]
        return out

    def return_supports(self, word, domains):
        """Finite target-position automaton; repeated variables are relaxed.

        Immediately after a card is emitted it sits at rank1. At an
        intermediate q the card is not selected: u=(z-q)%N is nonzero;
        top/successor swap maps u1 to0. Last rank must select the target.
        """
        n, bound = self.n, (1 << self.n)-1
        forward = [2]
        for cls in word[:-1]:
            destination = 0
            for q in bits(domains[cls]):
                rotated = ((forward[-1] >> q)|(forward[-1] << (n-q))) & bound
                destination |= (rotated & ~3)|int(bool(rotated & 2))
            forward.append(destination)
        after = forward[-1] & domains[word[-1]]
        supports = [0]*len(word)
        supports[-1] = after
        for at in range(len(word)-2, -1, -1):
            preimage = (after & ~3)|(2 if after & 1 else 0)
            before = 0
            for q in bits(domains[word[at]]):
                origin = ((preimage << q)|(preimage >> (n-q))) & bound & forward[at]
                if origin:
                    before |= origin
                    supports[at] |= 1 << q
            after = before
        return supports

    def propagate_domains(self, domains, changed=None):
        if any(not mask for mask in domains):
            return False
        queue = deque(range(len(self.relations)+len(self.return_words)) if changed is None else
                      dict.fromkeys(at for cls in changed for at in self.incident[cls]))
        pending = set(queue)
        while queue:
            at = queue.popleft()
            pending.remove(at)
            if at >= len(self.relations):
                word = self.return_words[at-len(self.relations)]
                supports = self.return_supports(word, domains)
                updates = {}
                for cls, mask in zip(word, supports):
                    updates[cls] = updates.get(cls, domains[cls]) & mask
                if any(not mask for mask in updates.values()):
                    return False
                for cls, mask in updates.items():
                    if mask != domains[cls]:
                        self.stats["domain_reductions"] += 1
                        self.stats["return_domain_reductions"] += 1
                        domains[cls] = mask
                        for other in self.incident[cls]:
                            if other not in pending:
                                pending.add(other)
                                queue.append(other)
                continue
            a, b, repeat = self.relations[at]
            da, db = domains[a], domains[b]
            if a == b:
                fixed = sum(1 << p for p in bits(da) if p != 1 and rank_image(p, self.n) == p)
                new_a = da & fixed if repeat else da & ~fixed
                new_b = new_a
            elif repeat:
                new_a = da & self.image(db)
                new_b = db & self.image(da)
            else:
                new_a, new_b = da, db
                if db & (db-1) == 0:
                    new_a &= ~self.image(db)
                if da & (da-1) == 0:
                    new_b &= ~self.image(da)
            if not new_a or not new_b:
                return False
            for cls, mask in dict(((a, new_a), (b, new_b))).items():
                if mask != domains[cls]:
                    self.stats["domain_reductions"] += 1
                    domains[cls] = mask
                    for other in self.incident[cls]:
                        if other not in pending:
                            pending.add(other)
                            queue.append(other)
        return True

    def set_rank(self, domains, cls, rank, used):
        mask = 1 << rank
        if not domains[cls] & mask:
            return None
        new_used = used | mask
        if self.support_bound is not None and new_used.bit_count() > self.support_bound:
            return None
        changed = []
        if domains[cls] != mask:
            domains[cls] = mask
            changed.append(cls)
        if self.support_bound is not None and new_used.bit_count() == self.support_bound:
            for at, domain in enumerate(domains):
                restricted = domain & new_used
                if not restricted:
                    return None
                if restricted != domain:
                    domains[at] = restricted
                    changed.append(at)
        if changed and not self.propagate_domains(domains, changed):
            return None
        return new_used

    def settle(self, assigned, inverse, frontier, domains, used):
        while True:
            ready = next((at for at in sorted(frontier) if assigned[self.nodes[at]["card"]] >= 0), None)
            if ready is None:
                return used
            tokens = frontier.pop(ready)
            rank = tokens.index(assigned[self.nodes[ready]["card"]])
            updated = self.set_rank(domains, self.classes[ready], rank, used)
            if updated is None:
                return None
            used = updated
            tokens = rotate_swap(tokens, rank)
            for child in self.nodes[ready]["children"].values():
                assert child not in frontier
                frontier[child] = tokens
            self.stats["processed_trie_edges"] += 1

    def candidates(self, card, occurrences, inverse, frontier, domains, used):
        candidates = None
        for at in occurrences:
            tokens = frontier[at]
            possible = {tokens[p] for p in bits(domains[self.classes[at]]) if inverse[tokens[p]] < 0}
            candidates = possible if candidates is None else candidates & possible
            if not candidates:
                return []
        retained = []
        for token in sorted(candidates):
            ranks = {}
            new_used = used
            valid = True
            for at in occurrences:
                p = frontier[at].index(token)
                cls = self.classes[at]
                if cls in ranks and ranks[cls] != p:
                    valid = False
                    break
                ranks[cls] = p
                new_used |= 1 << p
            if valid and (self.support_bound is None or new_used.bit_count() <= self.support_bound):
                retained.append(token)
        return retained

    def ready_filter(self, groups, possible, frontier):
        """Equality arc supports and Hall sets concern only exposed frontiers.

        Unexposed cards have all unassigned tokens; they add no Hall pruning.
        Every removed token is impossible, with no plant-key information.
        """
        cards = sorted(groups)
        while True:
            changed = False
            by_class = {}
            for card, occurrences in groups.items():
                for at in occurrences:
                    by_class.setdefault(self.classes[at], []).append((card, at))
            for entries in by_class.values():
                if len(entries) < 2:
                    continue
                supported = None
                for card, at in entries:
                    ranks = {frontier[at].index(token) for token in possible[card]}
                    supported = ranks if supported is None else supported & ranks
                if not supported:
                    return False
                for card, at in entries:
                    old = possible[card]
                    kept = [token for token in old if frontier[at].index(token) in supported]
                    if not kept:
                        return False
                    if kept != old:
                        self.stats["ready_class_reductions"] += len(old)-len(kept)
                        possible[card] = kept
                        changed = True
            if self.hall_filter and len(cards) > 1 and any(len(possible[c]) < len(cards) for c in cards):
                masks = [sum(1 << token for token in possible[c]) for c in cards]
                unions = [0]*(1 << len(cards))
                for subset in range(1, len(unions)):
                    low = subset & -subset
                    unions[subset] = unions[subset ^ low] | masks[low.bit_length()-1]
                    count = subset.bit_count()
                    size = unions[subset].bit_count()
                    if size < count:
                        self.stats["hall_rejections"] += 1
                        return False
                    if size == count and subset != len(unions)-1:
                        reserved = unions[subset]
                        for at, card in enumerate(cards):
                            if subset & (1 << at):
                                continue
                            old = possible[card]
                            kept = [token for token in old if not reserved & (1 << token)]
                            if not kept:
                                self.stats["hall_rejections"] += 1
                                return False
                            if kept != old:
                                self.stats["hall_reductions"] += len(old)-len(kept)
                                possible[card] = kept
                                changed = True
                # Domains may shrink during this loop; stale unions are supersets,
                # so they cannot create an invalid Hall rejection or reservation.
            if not changed:
                return True

    def recurse(self, assigned, inverse, frontier, domains, used):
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
            remaining_cards = [c for c, t in enumerate(assigned) if t < 0]
            remaining_tokens = [t for t, c in enumerate(inverse) if c < 0]
            assert len(remaining_cards) == len(remaining_tokens)
            for tail in permutations(remaining_tokens):
                if self.limit_reached():
                    return False
                if self.stats["terminal_permutations_checked"] >= self.node_limit:
                    self.stop_reason = "terminal_permutation_limit"
                    return False
                self.stats["terminal_permutations_checked"] += 1
                complete = list(inverse)
                for c, token in zip(remaining_cards, tail):
                    complete[token] = c
                self.solutions.append({"initial_token_order": complete, "used_training_ranks": list(bits(used)),
                                       "unobserved_cards_at_completion": remaining_cards,
                                       "completion_fixed_by_bijection": len(remaining_cards) <= 1})
                if self.solution_limit is not None and len(self.solutions) >= self.solution_limit:
                    self.stop_reason = "solution_limit"
                    return False
            return True
        groups = {}
        for at in sorted(frontier):
            groups.setdefault(self.nodes[at]["card"], []).append(at)
        possible_by_card = {}
        for card, occurrences in groups.items():
            possible = self.candidates(card, occurrences, inverse, frontier, domains, used)
            if not possible:
                self.stats["pruned_states"] += 1
                return True
            possible_by_card[card] = possible
        if not self.ready_filter(groups, possible_by_card, frontier):
            self.stats["pruned_states"] += 1
            return True
        options = [(len(possible_by_card[card]), -len(occurrences),
                    -self.card_degree[card] if self.degree_order else 0,
                    card, possible_by_card[card]) for card, occurrences in groups.items()]
        _, _, _, card, possible = min(options)
        if len(possible) == 1:
            self.stats["singleton_card_assignments"] += 1
        else:
            self.stats["assigned_card_branches"] += 1
        for token in possible:
            if self.limit_reached():
                return False
            next_assigned, next_inverse = list(assigned), list(inverse)
            next_assigned[card], next_inverse[token] = token, card
            if not self.recurse(next_assigned, next_inverse, dict(frontier), list(domains), used):
                return False
        return True

    def run(self):
        self.started = time.perf_counter()
        assigned, inverse, frontier, domains, used = self.initial_state
        if self.propagate_domains(domains):
            exhausted = self.recurse(assigned, inverse, frontier, domains, used)
        else:
            exhausted = True
        status = "sat" if self.solutions else "unsat" if exhausted else "unknown"
        return {"status": status, "search_exhausted": exhausted, "stop_reason": self.stop_reason,
                "statistics": dict(self.stats), "solutions": self.solutions,
                "size": self.n, "training_events": sum(map(len, self.cipher.values())),
                "training_trie_edges": len(self.nodes)-1, "rank_classes": len(self.domains),
                "training_message_names": list(self.cipher), "training_window_specs": self.specs,
                "paired_window_columns": sum(s["length"] for s in self.specs),
                "two_gap_relations": len(self.relations), "support_bound": self.support_bound,
                "declared_allowed_ranks": self.allowed,
                "normalized_common_first_card": self.anchor,
                "ready_hall_filter": self.hall_filter,
                "constraint_degree_card_tiebreak": self.degree_order,
                "return_gap_max": self.return_gap_max,
                "consecutive_return_words": len(self.return_words),
                "terminal_permutation_limit": self.node_limit,
                "scope": "Exact initial-token permutation search; a limit is unknown, and SAT alone is capacity."}


def concrete_controls():
    rng = random.Random(8306101)
    rows = []
    for n in (5, 11, 83):
        events = 0
        for _ in range(30):
            key = list(range(n))
            rng.shuffle(key)
            tokens = tuple(range(n))
            relative = list(key)
            for event in range(80):
                p = rng.choice(list(range(n)) if event == 0 else [q for q in range(n) if q != 1])
                c = relative[p]
                assert tokens.index(key.index(c)) == p
                tokens = rotate_swap(tokens, p)
                relative = relative[p:]+relative[:p]
                relative[0], relative[1] = relative[1], relative[0]
                assert list(relative) == [key[token] for token in tokens]
                events += 1
        rows.append({"size": n, "random_initial_keys": 30, "literal_token_events": events,
                     "materialized_tokens_match_every_card": True})
    return rows


def tiny_controls():
    rows = []
    for coverage in (False, True):
        plant = registry.small_plant(5, 8304005, coverage)
        cipher, specs, withheld = registry.select_training(plant["ciphertext"], plant["specs"])
        for prior in ("hidden-support3", "declared-ranks"):
            allowed = None if prior == "hidden-support3" else (0, 2, 3, 4)
            support = 3 if prior == "hidden-support3" else None
            exact = []
            for key in permutations(range(5)):
                plain = {name: registry.decode(seq, key) for name, seq in cipher.items()}
                if registry.satisfies(plain, specs, support, allowed):
                    exact.append(list(key))
            for two_gap, return_gap in ((False, 0), (True, 0), (True, 4), (True, 8)):
                run = LazySearch(cipher, specs, 5, allowed, support, use_two_gap=two_gap,
                                 node_limit=1000000, solution_limit=None, return_gap_max=return_gap).run()
                actual = sorted(solution["initial_token_order"] for solution in run["solutions"])
                assert run["search_exhausted"] and actual == sorted(exact)
                rows.append({"size": 5, "head_coverage_fixture": coverage, "prior": prior,
                             "two_gap_propagation": two_gap, "exhaustive_keys": 120,
                             "return_gap_max": return_gap,
                             "surviving_keys": len(exact), "search_statistics": run["statistics"],
                             "matches_complete_literal_key_enumeration": True})
    # A common-first fixed-prior plant checks normalization and every compatible head.
    key, allowed = [3, 1, 4, 0, 2], (0, 2, 4)
    plain = {"a": [2, 4, 0, 2, 0, 4, 2, 4, 4, 0, 2], "b": [2, 4, 2, 0, 4, 4, 0, 2, 4]}
    cipher = {name: registry.encode(seq, key) for name, seq in plain.items()}
    search = LazySearch(cipher, [], 5, allowed, normalize_common_first=True,
                        node_limit=1000000, solution_limit=None).run()
    anchor = cipher["a"][0]
    expanded = []
    for solution in search["solutions"]:
        cycle = solution["initial_token_order"]
        assert cycle[0] == anchor
        for first_rank in allowed:
            head = (-first_rank) % 5
            expanded.append(cycle[head:]+cycle[:head])
    exact = [list(candidate) for candidate in permutations(range(5))
             if registry.satisfies({name: registry.decode(seq, candidate) for name, seq in cipher.items()}, [], None, allowed)]
    assert sorted(expanded) == sorted(exact)
    rows.append({"size": 5, "normalization_control": True, "anchor": anchor,
                 "full_relative_orders_checked": 120, "cyclic_candidates": len(search["solutions"]),
                 "compatible_head_choices_per_cycle": len(allowed), "expanded_keys": len(expanded),
                 "matches_complete_literal_key_enumeration": True})
    return rows


def pruning_controls():
    # Explicit Hall reservation and contradiction, without planted ranks.
    search = LazySearch({"a": [0], "b": [1], "c": [2]}, [], 5)
    groups = {search.nodes[at]["card"]: [at] for at in search.initial_state[2]}
    possible = {0: [1, 2], 1: [1, 2], 2: [1, 2, 3]}
    assert search.ready_filter(groups, possible, search.initial_state[2])
    assert possible == {0: [1, 2], 1: [1, 2], 2: [3]}
    assert not search.ready_filter(groups, {0: [1, 2], 1: [1, 2], 2: [1, 2]}, search.initial_state[2])
    rng = random.Random(8306102)
    words_checked = 0
    for n in (3, 5, 7):
        solver = LazySearch({"a": [0]}, [], n)
        ranks = [q for q in range(n) if q != 1]
        for serial in range(20):
            gap = 2+serial % 4
            domains = [rng.sample(ranks, rng.randrange(1, min(3, len(ranks))+1)) for _ in range(gap)]
            literal = [set() for _ in domains]
            for values in product(*domains):
                tokens = tuple(range(n))
                valid = True
                for at, q in enumerate(values):
                    selected = tokens[q]
                    if (selected == 1) != (at == len(values)-1):
                        valid = False
                        break
                    tokens = rotate_swap(tokens, q)
                if valid:
                    for at, q in enumerate(values):
                        literal[at].add(q)
                words_checked += 1
            masks = [sum(1 << q for q in d) for d in domains]
            supports = solver.return_supports(tuple(range(gap)), masks)
            assert [set(bits(mask)) for mask in supports] == literal
    return {"Hall_reserved_pair_domain_checked": True,
            "Hall_three_cards_two_tokens_reject_checked": True,
            "return_automaton_domain_cases": 60, "literal_rank_words_checked": words_checked,
            "all_relaxed_occurrence_supports_equal_literal_enumeration": True}


def blind_small_recovery():
    plant = registry.load_case("small")
    cipher, specs, withheld = registry.select_training(plant["ciphertext"], plant["specs"])
    run = LazySearch(cipher, specs, 11, support_bound=4, node_limit=100000,
                     solution_limit=None).run()
    validation = evaluate_plant(run, plant, cipher, specs, withheld)
    assert run["search_exhausted"] and len(run["solutions"]) == 1
    assert validation[0]["true_relative_initial_order_among_heads"]
    assert all(row["all_compatible_heads_predict_full_sequence_correctly"] for row in validation[0]["wholly_withheld"])
    return {"seed": plant["seed"], "inference": run, "validation": validation,
            "heldout_scope": heldout_scope(plant, cipher, withheld),
            "unknown_initial_order": True, "known_numeric_plaintext_supplied": False,
            "true_codebook_values_supplied": False,
            "scope": "Unique hidden-key recovery for a richer N11 fixture; no tractability claim for N83."}


def heldout_scope(plant, training, withheld):
    rows = []
    for name in withheld:
        seq = plant["ciphertext"][name]
        prefixes = {other: next((i for i, (a, b) in enumerate(zip(seq, values)) if a != b),
                                min(len(seq), len(values))) for other, values in training.items()}
        longest = max(prefixes.values(), default=0)
        rows.append({"name": name, "entire_ciphertext_absent_from_inference": True,
                     "events": len(seq), "longest_prefix_shared_with_training": longest,
                     "events_beyond_shared_prefix": len(seq)-longest,
                     "tail_events_beyond_shared_prefix": len(seq)-max(1, longest),
                     "all_comparisons_involving_this_message_omitted_from_inference": True})
    return rows


def evaluate_plant(run, plant, train_cipher, train_specs, withheld):
    """Truth is first inspected here, after inference returns candidate keys."""
    validations = []
    allowed, support = run["declared_allowed_ranks"], run["support_bound"]
    for solution in run["solutions"]:
        cycle = solution["initial_token_order"]
        if run["normalized_common_first_card"] is None:
            heads = [0]
        else:
            heads = [(-p) % len(cycle) for p in allowed]
        keys = [cycle[h:]+cycle[:h] for h in heads]
        predicted = [{name: registry.decode(seq, key) for name, seq in train_cipher.items()} for key in keys]
        assert all(registry.satisfies(plain, train_specs, support, allowed) for plain in predicted)
        assert all(registry.encode(plain[name], key) == seq for key, plain in zip(keys, predicted) for name, seq in train_cipher.items())
        true_cycle = registry.canonical_cycle(plant["initial_order"])
        cycle_match = registry.canonical_cycle(cycle) == true_cycle
        held = []
        for name in withheld:
            predictions = [registry.decode(plant["ciphertext"][name], key) for key in keys]
            truth = plant["plaintext_positions"][name]
            held.append({"name": name, "events": len(truth),
                         "all_compatible_heads_predict_tail_correctly": all(seq[1:] == truth[1:] for seq in predictions),
                         "all_compatible_heads_predict_full_sequence_correctly": all(seq == truth for seq in predictions),
                         "candidate_first_ranks": sorted({seq[0] for seq in predictions}),
                         "true_first_rank": truth[0]})
        validations.append({"training_literal_replay": True, "training_prior_and_equalities_exact": True,
                            "true_cyclic_initial_order_recovered": cycle_match,
                            "true_relative_initial_order_among_heads": plant["initial_order"] in keys,
                            "compatible_initial_heads": heads, "wholly_withheld": held})
    return validations


def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(data, handle, indent=2)
        handle.write("\n")


def replay_archive(path):
    """Read archived telemetry only by explicit CLI, and replay saved SAT keys."""
    archive = json.loads(path.read_text(encoding="utf-8"))
    checked, sat, unknown = 0, 0, 0
    for attempt in archive["attempts"]:
        record = attempt["record"]
        assert record["case"] in ("small", "plant") and not record["eye_attempted"]
        run = record["inference"]
        assert record["unknown_key"] and not record["known_plaintext_sequence_supplied_to_inference"]
        assert not record["true_codebook_values_supplied_to_inference"]
        if record["case"] == "small":
            plant = registry.load_case("small")
            assert run["support_bound"] == 4 and run["declared_allowed_ranks"] is None
        else:
            plant = registry.load_case("plant", codebook_prior="ascii32-upper-space", match_prefixes=True)
            assert run["support_bound"] is None and list(run["declared_allowed_ranks"]) == list(FROZEN_ASCII)
        assert plant["seed"] == record["seed"]
        cipher, specs, withheld = registry.select_training(plant["ciphertext"], plant["specs"])
        assert run["training_events"] == sum(map(len, cipher.values()))
        assert record["wholly_withheld_messages"] == withheld
        validation = evaluate_plant(run, plant, cipher, specs, withheld)
        assert validation == record["validation"]
        if run["status"] == "sat":
            assert run["solutions"]
            sat += 1
        else:
            assert run["status"] == "unknown" and not run["search_exhausted"] and not run["solutions"]
            unknown += 1
        checked += 1
    return {"archived_attempts_checked": checked, "saved_SAT_keys_literally_replayed": sat,
            "unknown_attempts_have_no_candidate_or_negative_claim": unknown,
            "solver_dependencies": [], "archived_search_not_reexecuted": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("offline", "search"), default="offline")
    parser.add_argument("--case", choices=("small", "plant"), default="small")
    parser.add_argument("--node-limit", type=int, default=100000)
    parser.add_argument("--seconds", type=float)
    parser.add_argument("--solution-limit", type=int, default=1)
    parser.add_argument("--no-two-gap", action="store_true")
    parser.add_argument("--no-hall", action="store_true")
    parser.add_argument("--no-degree-order", action="store_true")
    parser.add_argument("--return-gap-max", type=int, default=0)
    parser.add_argument("--replay-result", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT/"results"/"adjacent_lazy_decoder.json")
    args = parser.parse_args()
    if args.replay_result:
        print(json.dumps(replay_archive(args.replay_result)))
        return
    started = time.perf_counter()
    if args.mode == "offline":
        result = {"model": "emit selected rank, rotate selected to top, swap top and its successor",
                  "controls": concrete_controls(), "exhaustive_controls": tiny_controls(),
                  "pruning_controls": pruning_controls(), "blind_N11_recovery": blind_small_recovery(),
                  "solver_dependencies": [], "eye_attempted": False,
                  "status": "Exact small controls; no 83-card recovery demonstrated by the default.",
                  "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    else:
        plant = registry.load_case("small") if args.case == "small" else registry.load_case(
            "plant", codebook_prior="ascii32-upper-space", match_prefixes=True)
        train_cipher, train_specs, withheld = registry.select_training(plant["ciphertext"], plant["specs"])
        allowed, support, normalize = (None, 4, False) if args.case == "small" else (FROZEN_ASCII, None, True)
        inference = LazySearch(train_cipher, train_specs, plant["size"], allowed, support, normalize,
                               not args.no_two_gap, args.node_limit, args.seconds, args.solution_limit,
                               not args.no_hall, not args.no_degree_order, args.return_gap_max)
        run = inference.run()
        result = {"case": args.case, "seed": plant["seed"], "inference": run,
                  "validation": evaluate_plant(run, plant, train_cipher, train_specs, withheld),
                  "unknown_key": True, "known_plaintext_sequence_supplied_to_inference": False,
                  "true_codebook_values_supplied_to_inference": False,
                  "frozen_prior": "ascii32-upper-space" if allowed is not None else None,
                  "wholly_withheld_messages": withheld, "eye_attempted": False,
                  "heldout_scope": heldout_scope(plant, train_cipher, withheld),
                  "recipe": {"node_limit": args.node_limit, "seconds": args.seconds,
                             "solution_limit": args.solution_limit, "two_gap": not args.no_two_gap,
                             "hall_filter": not args.no_hall, "degree_order": not args.no_degree_order,
                             "return_gap_max": args.return_gap_max},
                  "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
        if args.seconds is not None:
            result["elapsed_seconds_optional_telemetry"] = time.perf_counter()-started
    save_json(args.output, result)
    print(json.dumps({"mode": args.mode, "case": args.case if args.mode == "search" else None,
                      "status": result.get("inference", {}).get("status", result.get("status")),
                      "statistics": result.get("inference", {}).get("statistics"),
                      "elapsed_seconds": round(time.perf_counter()-started, 3),
                      "output": str(args.output)}))


if __name__ == "__main__":
    main()
