"""Future known-card displacement bounds with an exact shared hit budget.

The horizon is frozen at pre-event index24 (selectors0..24). Each trie path
gets its own budget. No Eye input, native change, solver, or fitted state table.
Default output is deterministic stdlib proof/complete-key controls; bounded
plant timing is an explicit optional mode.
"""
from __future__ import annotations

from collections import Counter
from itertools import permutations
from pathlib import Path
import argparse
import hashlib
import json
import random
import time

import adjacent_lazy_decoder as base
import adjacent_rotation_bv as registry

ROOT = Path(__file__).resolve().parents[1]
HORIZON = 24
FROZEN_Q = base.FROZEN_ASCII
WORK_NAMES = ("filter_calls", "frontiers_checked", "future_words_checked",
              "future_events_examined", "known_coordinate_pairs", "zero_correction_pairs",
              "ambiguous_direction_pairs_skipped", "forced_threshold_pairs",
              "forced_threshold_updates", "individual_bound_rejections",
              "global_budget_rejections", "coordinate_index_queries",
              "rank_domain_queries", "domain_distance_cache_misses")


def correction_table(n, allowed):
    # All these events follow an already completed emission, so rank1 cannot
    # occur in the declared no-immediate-repeat family, even if first Q allowed1.
    future = tuple(sorted(set(allowed)-{1}))
    rows = []
    for value in range(n):
        if value in future:
            rows.append((0, 0))
        elif future:
            rows.append((min((value-p) % n for p in future),
                         min((p-value) % n for p in future)))
        else:
            rows.append((n+HORIZON+1, n+HORIZON+1))
    return future, rows


def check_future(word, previous, n, coordinates, future, table,
                 work=None, horizon=HORIZON, rank_domains=None, distance_cache=None):
    """Necessary lower bounds only: unknown coordinates never get invented.

    E counts ALL emitted labels, including unknown-coordinate pairs. An earlier
    forced H_i(c)>=a implies H_j(c)>=a for every later j; therefore max demands
    can be added across distinct cards. Ambiguous ORs are relaxed in generic
    controls. For bases outside frozen Q they cannot occur at i<=24 when rank
    N-1 is forbidden. Current domains can have internal Q holes: retain both
    directions there rather than assuming uniqueness.
    """
    assert coordinates.get(previous) == 1
    work = Counter() if work is None else work
    full_mask = sum(1 << p for p in future)
    distance_cache = {} if distance_cache is None else distance_cache
    no_consecutive_hits = n-1 not in future
    emissions = Counter()
    lower = {}
    required = 0
    for i, c in enumerate(word[:horizon+1]):
        work["future_events_examined"] += 1
        if c in coordinates and previous in coordinates:
            work["known_coordinate_pairs"] += 1
            value = (1+coordinates[c]-coordinates[previous]+emissions[c]-emissions[previous]) % n
            mask = full_mask if rank_domains is None else rank_domains[i] & full_mask
            work["rank_domain_queries"] += 1
            if mask & (1 << value):
                work["zero_correction_pairs"] += 1
            else:
                if mask == full_mask:
                    a, b = table[value]
                else:
                    key = (mask, value)
                    if key not in distance_cache:
                        values = list(base.bits(mask))
                        distance_cache[key] = (min(((value-p) % n for p in values), default=n+HORIZON+1),
                                               min(((p-value) % n for p in values), default=n+HORIZON+1))
                        work["domain_distance_cache_misses"] += 1
                    a, b = distance_cache[key]
                cap_c, cap_d = i-emissions[c], i-emissions[previous]
                if no_consecutive_hits:
                    cap_c, cap_d = min(cap_c, (i+1)//2), min(cap_d, (i+1)//2)
                current_ok = a <= cap_c and c != previous
                previous_ok = b <= cap_d and c != previous
                if not current_ok and not previous_ok:
                    work["individual_bound_rejections"] += 1
                    return {"passes": False, "reason": "individual_displacement_bound",
                            "failed_pre_event_index": i, "required_hits": None,
                            "hit_budget": i, "forced_card_lower_bounds": [list(p) for p in sorted(lower.items())]}
                if current_ok and previous_ok:
                    work["ambiguous_direction_pairs_skipped"] += 1
                    assert not (n == 83 and tuple(future) == FROZEN_Q and i <= 24 and value not in FROZEN_Q)
                else:
                    work["forced_threshold_pairs"] += 1
                    card, demand = (c, a) if current_ok else (previous, b)
                    if demand > lower.get(card, 0):
                        required += demand-lower.get(card, 0)
                        lower[card] = demand
                        work["forced_threshold_updates"] += 1
                    if required > i:
                        work["global_budget_rejections"] += 1
                        return {"passes": False, "reason": "global_successor_hit_budget",
                                "failed_pre_event_index": i, "required_hits": required,
                                "hit_budget": i, "forced_card_lower_bounds": [list(p) for p in sorted(lower.items())]}
        # Skipped pairs still contribute both their emission and predecessor.
        emissions[c] += 1
        previous = c
    return {"passes": True, "reason": None, "failed_pre_event_index": None,
            "required_hits": required, "hit_budget": max(0, min(len(word), horizon+1)-1),
            "forced_card_lower_bounds": [list(p) for p in sorted(lower.items())]}


def verify_certificate(certificate):
    n = certificate["size"]
    coordinates = {int(c): x for c, x in certificate["known_coordinates"].items()}
    assert len(set(coordinates.values())) == len(coordinates)
    assert all(0 <= c < n and 0 <= x < n for c, x in coordinates.items())
    future, table = correction_table(n, certificate["declared_allowed_ranks"])
    result = check_future(certificate["future_ciphertext"], certificate["previous_card"],
                          n, coordinates, future, table,
                          rank_domains=certificate.get("future_rank_domains"))
    assert result == certificate["necessary_test"] and not result["passes"]
    return True


class FutureHitSearch(base.LazySearch):
    """Same base traversal; entire states may fail the new necessary test."""

    def __init__(self, *args, use_future_filter=True, capture_examples=True, **kwargs):
        super().__init__(*args, **kwargs)
        assert self.allowed is not None and self.support_bound is None
        self.use_future_filter = use_future_filter
        self.capture_examples = capture_examples
        self.future, self.corrections = correction_table(self.n, self.allowed)
        self.distance_cache = {}
        self.work = Counter({name: 0 for name in WORK_NAMES})
        self.examples = {"individual_displacement_bound": [], "global_successor_hit_budget": []}
        self.future_words = [[] for _ in self.nodes]
        for name, path in self.paths.items():
            seq = self.cipher[name]
            for event, at in enumerate(path):
                word = (tuple(seq[event:event+HORIZON+1]),
                        tuple(self.classes[node] for node in path[event:event+HORIZON+1]))
                if word not in self.future_words[at]:
                    self.future_words[at].append(word)

    def settle(self, assigned, inverse, frontier, domains, used):
        used = super().settle(assigned, inverse, frontier, domains, used)
        if used is None or not frontier or not self.use_future_filter:
            return used
        self.work["filter_calls"] += 1
        for at in sorted(frontier):
            parent = self.nodes[at]["parent"]
            if parent == 0:
                # Before an ordinary first emission there is no fixed slot1
                # predecessor. Wait for an actual post-emission checkpoint.
                continue
            previous = self.nodes[parent]["card"]
            assert assigned[previous] >= 0
            tokens = frontier[at]
            assert tokens[1] == assigned[previous]
            self.work["frontiers_checked"] += 1
            coordinates = {previous: 1}
            for word, rank_classes in self.future_words[at]:
                self.work["future_words_checked"] += 1
                # Coordinates are obtained only from the current exact token
                # deck and the current candidate's assigned card literals.
                for c in word:
                    if assigned[c] >= 0 and c not in coordinates:
                        coordinates[c] = tokens.index(assigned[c])
                        self.work["coordinate_index_queries"] += 1
                result = check_future(word, previous, self.n, coordinates,
                                      self.future, self.corrections, self.work,
                                      rank_domains=[domains[cls] for cls in rank_classes],
                                      distance_cache=self.distance_cache)
                if not result["passes"]:
                    examples = self.examples[result["reason"]]
                    if self.capture_examples and len(examples) < 3:
                        certificate = {"size": self.n, "declared_allowed_ranks": list(self.allowed),
                                       "maximum_pre_event_index": HORIZON,
                                       "previous_card": previous, "future_ciphertext": list(word),
                                       "future_rank_domains": [domains[cls] for cls in rank_classes],
                                       "known_coordinates": dict(sorted(coordinates.items())),
                                       "necessary_test": result,
                                       "scope": "One restart/path and this partial coordinate assignment only"}
                        verify_certificate(certificate)
                        examples.append(certificate)
                    return None
        return used

    def run(self):
        result = super().run()
        result.update(future_filter_enabled=self.use_future_filter,
                      maximum_future_pre_event_index=HORIZON,
                      rank_domain_policy="Current propagated domains; two feasible directions are relaxed",
                      no_consecutive_hit_upper_enabled=self.n-1 not in self.future,
                      future_filter_statistics=dict(self.work),
                      future_rejection_examples=self.examples)
        return result


def geometry_proof():
    future, table = correction_table(83, FROZEN_Q)
    nonzero = [(value, a, b) for value, (a, b) in enumerate(table) if a]
    assert Counter(a+b for _, a, b in nonzero) == {33: 32, 25: 24}
    checks = 0
    for _, a, b in nonzero:
        for i in range(HORIZON+1):
            assert not (a <= (i+1)//2 and b <= (i+1)//2)
            checks += 1
    return {"frozen_Q": list(future), "nonzero_base_count": len(nonzero),
            "opposite_threshold_sum_histogram": {"25": 24, "33": 32},
            "maximum_pre_event_index": HORIZON, "selectors_examined": HORIZON+1,
            "unique_direction_cases_checked": checks,
            "minimum_opposite_sum_exceeds_twice_maximum_per_card_hit_upper": True}


def count_controls():
    rng = random.Random(8306702)
    cases = event_count = 0
    for n in (3, 5, 7, 11, 83):
        allowed = FROZEN_Q if n == 83 else tuple(p for p in range(n) if p != 1)
        future, table = correction_table(n, allowed)
        for _ in range(30):
            deck = list(range(n)); rng.shuffle(deck)
            initial = list(deck)
            x = {c: deck.index(c) for c in range(n)}
            previous, first_previous = deck[1], deck[1]
            E, H, pointer, cipher = Counter(), Counter(), 0, []
            known = {previous, *rng.sample(range(n), rng.randrange(1, n+1))}
            coordinates = {c: x[c] for c in known}
            for i in range(25):
                rank = rng.choice(allowed)
                c, hit = deck[rank], deck[(rank+1) % n]
                assert c != hit
                assert rank == (1+x[c]-x[previous]+E[c]-E[previous]-H[c]+H[previous]) % n
                for card in range(n):
                    assert deck.index(card) == (x[card]+E[card]-H[card]-pointer) % n
                cipher.append(c)
                E[c] += 1; H[hit] += 1
                assert sum(E.values()) == sum(H.values()) == i+1
                assert all(H[card] <= i+1-E[card] for card in range(n))
                if n-1 not in future:
                    assert all(H[card] <= (i+2)//2 for card in range(n))
                pointer = (pointer+rank) % n
                deck = list(base.rotate_swap(tuple(deck), rank))
                previous = c; event_count += 1
            assert check_future(cipher, first_previous, n, coordinates, future, table)["passes"]
            cases += 1
    return {"literal_random_post_emission_states": cases,
            "literal_emission_hit_and_coordinate_events": event_count,
            "arbitrary_known_coordinate_subsets_retained": True,
            "selected_card_never_hit_at_own_event": True,
            "all_events_have_exactly_one_successor_hit": True}


def domain_hole_control():
    coordinates = {0: 1, 2: 5, 3: 45}
    future, table = correction_table(83, FROZEN_Q)
    full = sum(1 << p for p in future)
    masks = [full, full, full & ~(1 << 40)]
    work = Counter()
    result = check_future([1, 2, 3], 0, 83, coordinates, future, table,
                          work, rank_domains=masks)
    assert result["passes"] and work["ambiguous_direction_pairs_skipped"] == 1
    key = [None]*83
    for c, x in {**coordinates, 1: 44}.items():
        key[x] = c
    remaining = [c for c in range(83) if c not in (*coordinates, 1)]
    for i in range(83):
        if key[i] is None:
            key[i] = remaining.pop(0)
    ranks = registry.decode([1, 2, 3], key)
    assert ranks == [44, 44, 39]
    assert all(mask & (1 << p) for p, mask in zip(ranks, masks))
    return {"base_at_event2": 40, "current_domain_excludes_Q_internal_code": 40,
            "downward_distance": 1, "upward_distance": 1,
            "two_feasible_directions_remain_unforced": True,
            "literal_rank_witness": ranks, "literal_key_retained": True}


def strict_controls():
    rows = []
    for n, allowed, coordinates, witness in (
        (11, (0, 6, 7, 8), {0: 1, 2: 5, 3: 7, 4: 9, 5: 0}, {1: 6, 6: 2}),
        (83, FROZEN_Q, {0: 1, 2: 66, 3: 68, 4: 70, 5: 72}, {1: 0, 6: 33})):
        word = [1, 6, 2, 3, 4, 5]
        future, table = correction_table(n, allowed)
        result = check_future(word, 0, n, coordinates, future, table)
        assert result["reason"] == "global_successor_hit_budget"
        assert result["failed_pre_event_index"] == 5 and result["required_hits"] == 6
        assert result["forced_card_lower_bounds"] == [[3, 2], [4, 2], [5, 2]]
        certificate = {"size": n, "declared_allowed_ranks": list(allowed),
                       "maximum_pre_event_index": HORIZON, "previous_card": 0,
                       "future_ciphertext": word, "known_coordinates": coordinates,
                       "necessary_test": result}
        verify_certificate(certificate)
        key = [None]*n
        for c, x in {**coordinates, **witness}.items():
            assert key[x] is None; key[x] = c
        remaining = [c for c in range(n) if c not in coordinates and c not in witness]
        for i in range(n):
            if key[i] is None:
                key[i] = remaining.pop(0)
        assert all(p in future for p in registry.decode(word[:2], key))
        completion_count = 0
        if n == 11:
            cards = [c for c in range(n) if c not in coordinates]
            slots = [i for i in range(n) if i not in coordinates.values()]
            for labels in permutations(cards):
                complete = [None]*n
                for c, x in coordinates.items():
                    complete[x] = c
                for x, c in zip(slots, labels):
                    complete[x] = c
                assert not all(p in future for p in registry.decode(word, complete))
                completion_count += 1
            assert completion_count == 720
        rows.append({"certificate": certificate, "one_child_support_coordinates": witness,
                     "physical_one_child_support_materialized": True,
                     "all_individual_displacement_bounds_pass_before_joint_rejection": True,
                     "all_outside_completions_checked": completion_count})
    return rows


def restart_scope_controls():
    # Two real paths from one reset have separate hit budgets. They must not
    # pool different forced labels into a fictitious shared prefix.
    coordinates = dict(enumerate(range(83)))
    future, table = correction_table(83, FROZEN_Q)
    rows = []
    for ranks in ([33, 33, 49, 33, 49, 0], [34, 34, 48, 34, 48, 0]):
        cipher = registry.encode(ranks, list(range(83)))
        result = check_future(cipher, 1, 83, coordinates, future, table)
        assert result["passes"] and result["required_hits"] == 3 and result["hit_budget"] == 5
        rows.append({"ranks": ranks, "ciphertext": cipher, "necessary_test": result})
    assert rows[0]["necessary_test"]["forced_card_lower_bounds"] == [[34, 3]]
    assert rows[1]["necessary_test"]["forced_card_lower_bounds"] == [[35, 3]]
    # RankN-1 allows consecutive hits; this actual path requires3 on one card
    # before event3, so an unconditional ceil(3/2) cap would be false.
    allowed = (0, 82)
    future, table = correction_table(83, allowed)
    ranks = [0, 82, 82, 0]
    cipher = registry.encode(ranks, list(range(83)))
    result = check_future(cipher, 1, 83, coordinates, future, table)
    assert result["passes"] and result["forced_card_lower_bounds"] == [[1, 3]]
    return {"two_separate_path_controls": rows,
            "pooled_demand_would_exceed_budget_but_is_not_used": True,
            "rankN_minus1_exception": {"Q": list(allowed), "ranks": ranks,
                                      "ciphertext": cipher, "necessary_test": result,
                                      "no_consecutive_hit_upper_disabled": True}}


def expanded_keys(run, allowed, normalize):
    keys = []
    for solution in run["solutions"]:
        cycle = solution["initial_token_order"]
        heads = [(-p) % len(cycle) for p in allowed] if normalize else [0]
        keys.extend(cycle[h:]+cycle[:h] for h in heads)
    return sorted(keys)


def tiny_complete_controls():
    rng = random.Random(8306703)
    rows = []
    for n in (4, 5, 6):
        for serial in range(12):
            allowed = tuple(q for q in range(n) if q != (0 if serial % 3 == 0 else 1))
            later = tuple(q for q in allowed if q != 1)
            key = list(range(n)); rng.shuffle(key)
            normalize = bool(serial % 2)
            first = 1 if 1 in allowed and normalize else rng.choice(allowed)
            plain = {name: [first if normalize else rng.choice(allowed)]+
                     [rng.choice(later) for _ in range(12)] for name in ("a", "b", "c")}
            plain["b"][7:10] = plain["a"][4:7]
            cipher = {name: registry.encode(seq, key) for name, seq in plain.items()}
            specs = [{"reference": ["a", 4], "other": ["b", 7], "length": 3}]
            literal = [list(order) for order in permutations(range(n)) if registry.satisfies(
                {name: registry.decode(seq, order) for name, seq in cipher.items()}, specs, None, allowed)]
            initial = base.LazySearch(cipher, specs, n, allowed=allowed, normalize_common_first=normalize,
                                      node_limit=100000, solution_limit=None).run()
            filtered = FutureHitSearch(cipher, specs, n, allowed=allowed, normalize_common_first=normalize,
                                       node_limit=100000, solution_limit=None).run()
            assert initial["search_exhausted"] and filtered["search_exhausted"]
            assert initial["solutions"] == filtered["solutions"]
            assert expanded_keys(filtered, allowed, normalize) == sorted(literal)
            for examples in filtered["future_rejection_examples"].values():
                for certificate in examples:
                    verify_certificate(certificate)
            rows.append({"size": n, "fixture": serial, "normalize_common_first": normalize,
                         "declared_ranks": list(allowed), "literal_initial_keys_enumerated":
                         sum(1 for _ in permutations(range(n))), "surviving_physical_keys": len(literal),
                         "all_literal_key_sets_and_base_solution_order_match": True,
                         "baseline_statistics": initial["statistics"],
                         "filtered_statistics": filtered["statistics"],
                         "filter_work": filtered["future_filter_statistics"]})
    return rows


def offline():
    return {"operation": "emit selected, rotate selected to top, swap top and successor",
            "formula": "p_i=1+x_c-x_d+E_i(c)-E_i(d)-H_i(c)+H_i(d) modN",
            "origin": "Exact post-emission frontier; previous card has coordinate1",
            "count_scope": "E/H count every future event strictly beforei; one total successor hit per event",
            "geometry": geometry_proof(), "literal_count_controls": count_controls(),
            "strict_global_controls": strict_controls(),
            "current_domain_internal_hole_control": domain_hole_control(),
            "restart_and_rankN_minus1_scope_controls": restart_scope_controls(),
            "complete_key_controls": tiny_complete_controls(),
            "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "horizon_scope": "Maximum pre-event index24; examine up to25 selectors, i0..24",
            "per_card_hit_upper": "min(i-E_i(c),ceil(i/2)) only when global future prior forbids rankN-1; otherwise i-E_i(c)",
            "unknown_coordinates": "Skip their pair constraints, retain ALL emission counts",
            "parallel_path_scope": "Every future message suffix has its own lower-bound map and hit budget",
            "rank_domain_scope": "Use current propagated domains; internal Q holes can allow both directions and are relaxed",
            "generic_control_scope": "When both correction directions are feasible, relax that OR by skipping it",
            "eye_attempted": False, "search_dependencies": [],
            "scope": "A proved necessary filter; no 83-card recovery or plaintext from these controls"}


def public_inputs(cipher, specs):
    return {"size": 83, "declared_allowed_ranks": list(FROZEN_Q),
            "training_ciphertext": cipher,
            "training_windows": [{"reference": list(s["reference"]), "other": list(s["other"]),
                                  "length": s["length"]} for s in specs],
            "normalize_common_first": True, "node_limit": 100000, "solution_limit": 1,
            "future_maximum_pre_event_index": HORIZON}


def benchmark(output):
    plant = registry.load_case("plant", codebook_prior="ascii32-upper-space", match_prefixes=True)
    cipher, specs, withheld = registry.select_training(plant["ciphertext"], plant["specs"])
    inputs = public_inputs(cipher, specs)
    attempts = []
    # Run sequentially; seed/prior/key are not adapted after either outcome.
    for enabled in (False, True):
        search = FutureHitSearch(cipher, specs, 83, allowed=FROZEN_Q, normalize_common_first=True,
                                 node_limit=100000, solution_limit=1, use_future_filter=enabled)
        started = time.perf_counter()
        run = search.run()
        elapsed = time.perf_counter()-started
        validation = base.evaluate_plant(run, plant, cipher, specs, withheld)
        attempts.append({"filter_enabled": enabled, "inference": run,
                         "elapsed_seconds_optional_telemetry": elapsed,
                         "post_inference_validation": validation})
        print(json.dumps({"filter_enabled": enabled, "status": run["status"],
                          "statistics": run["statistics"], "filter_work": run["future_filter_statistics"],
                          "seconds": elapsed}), flush=True)
    result = {"source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "baseline_source_sha256": hashlib.sha256(Path(base.__file__).read_bytes()).hexdigest(),
              "case": "frozen prefix-matched N83 plant8305102, original first8 streams",
              "public_inference_inputs": inputs, "attempts": attempts,
              "heldout_scope": base.heldout_scope(plant, cipher, withheld),
              "measurement_order": "Isolated baseline then filter, sequential in one process",
              "traversal_scope": "Same MRV/occurrence/degree/card scores and ascending tokens; whole states may be rejected before choosing",
              "comparability": "Same visited-node cap, different explored traversal extent; future-filter work is additional and separately counted",
              "node_or_wall_budget_extended": False, "native_attempted": False, "eye_attempted": False,
              "known_numeric_plaintext_or_initial_key_supplied_to_inference": False,
              "frozen_rank_prior_supplied": True,
              "scope": "Optional bounded calibration; limits are unknown and pruning alone does not recover the key"}
    original = ROOT/"scratch"/"adjacent_hit_budget_original.json"
    base.save_json(original, result)
    result["original_optional_record"] = {"path": str(original.relative_to(ROOT)),
                                          "sha256": hashlib.sha256(original.read_bytes()).hexdigest()}
    base.save_json(output, result)


def replay_archive(path):
    archive = json.loads(path.read_text(encoding="utf-8"))
    assert archive["source_sha256"] == hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    assert not archive["eye_attempted"] and not archive["native_attempted"]
    assert not archive["known_numeric_plaintext_or_initial_key_supplied_to_inference"]
    plant = registry.load_case("plant", codebook_prior="ascii32-upper-space", match_prefixes=True)
    cipher, specs, withheld = registry.select_training(plant["ciphertext"], plant["specs"])
    assert archive["public_inference_inputs"] == public_inputs(cipher, specs)
    checked = 0
    for attempt in archive["attempts"]:
        run = attempt["inference"]
        for examples in run["future_rejection_examples"].values():
            for certificate in examples:
                verify_certificate(certificate); checked += 1
        validation = base.evaluate_plant(run, plant, cipher, specs, withheld)
        assert validation == attempt["post_inference_validation"]
        if run["status"] == "unknown":
            assert not run["solutions"] and not run["search_exhausted"]
            assert run["statistics"]["search_nodes"] == 100000 and run["stop_reason"] == "node_limit"
    return {"archived_attempts": len(archive["attempts"]), "saved_rejection_certificates_replayed": checked,
            "public_fixture_inputs_match": True, "archived_search_not_reexecuted": True,
            "compiler_or_solver_required": False, "eye_attempted": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("offline", "benchmark"), default="offline")
    parser.add_argument("--replay-result", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.replay_result:
        print(json.dumps(replay_archive(args.replay_result))); return
    if args.mode == "benchmark":
        benchmark(args.output or ROOT/"results"/"adjacent_hit_budget_attempts.json")
    else:
        output = args.output or ROOT/"results"/"adjacent_hit_budget.json"
        started = time.perf_counter()
        result = offline(); base.save_json(output, result)
        print(json.dumps({"tiny_complete_cases": len(result["complete_key_controls"]),
                          "strict_global_controls": len(result["strict_global_controls"]),
                          "seconds": time.perf_counter()-started, "output": str(output)}))


if __name__ == "__main__":
    main()
