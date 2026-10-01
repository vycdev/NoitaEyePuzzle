"""Equivalent second-output framing for the rotate/adjacent-swap cipher.

The original first event is omitted, and the second output is the new virtual
anchor. Its omitted selector is represented by one card-to-token unary domain.
Default controls are deterministic; one bounded frozen-plant attempt is an
explicit optional mode. No Eye search, native change, or hidden state input.
"""
from __future__ import annotations

from itertools import permutations, product
from pathlib import Path
import argparse
import hashlib
import json
import math
import random
import time

import adjacent_lazy_decoder as base
import adjacent_rotation_bv as registry

ROOT = Path(__file__).resolve().parents[1]
NODE_LIMIT = 100000
FROZEN_Q = base.FROZEN_ASCII


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rotate(sequence, offset):
    offset %= len(sequence)
    return list(sequence[offset:]) + list(sequence[:offset])


def swap_top(sequence):
    result = list(sequence)
    result[0], result[1] = result[1], result[0]
    return result


def public_recipe(cipher, specs, n, allowed):
    """Only public ciphertext, equality columns, and the frozen rank prior."""
    allowed = sorted(set(allowed))
    assert 2 <= n <= 83 and allowed and all(0 <= p < n for p in allowed)
    assert cipher and all(len(seq) >= 2 for seq in cipher.values())
    first_pairs = {tuple(seq[:2]) for seq in cipher.values()}
    assert len(first_pairs) == 1
    c0, c1 = next(iter(first_pairs))
    assert c0 != c1
    assert all(0 <= c < n for seq in cipher.values() for c in seq)
    # This actual card must be assigned before the base terminal completion.
    assert any(c0 in seq[2:] for seq in cipher.values())
    windows = []
    for spec in specs:
        a, ai = spec["reference"]
        b, bi = spec["other"]
        length = spec["length"]
        assert ai >= 2 and bi >= 2 and length > 0
        assert ai+length <= len(cipher[a]) and bi+length <= len(cipher[b])
        windows.append({"reference": [a, ai], "other": [b, bi], "length": length})
    rebased = [{"reference": [s["reference"][0], s["reference"][1]-1],
                "other": [s["other"][0], s["other"][1]-1],
                "length": s["length"]} for s in windows]
    domain = sorted({(1-p) % n for p in allowed})
    # A rank1 second emission would repeat c0 and is already impossible.
    domain.remove(0) if 0 in domain else None
    assert domain
    return {"size": n, "declared_allowed_ranks": allowed,
            "original_training_ciphertext": {name: list(seq) for name, seq in cipher.items()},
            "original_training_windows": windows,
            "rebased_training_ciphertext": {name: list(seq[1:]) for name, seq in cipher.items()},
            "rebased_training_windows": rebased,
            "public_first_outputs": [c0, c1],
            "c0_initial_token_domain": domain,
            "normalization": "Before virtual c1 emission; c1 assigned initial token0",
            "c0_occurs_later_in_rebased_training": True,
            "all_original_window_columns_retained": True,
            "support_bound": None}


class SecondAnchorSearch(base.LazySearch):
    """The unchanged base traversal plus an actual initial-token unary domain."""

    def __init__(self, cipher, specs, n, allowed, *, node_limit=NODE_LIMIT,
                 solution_limit=1):
        self.recipe = public_recipe(cipher, specs, n, allowed)
        self.c0, c1 = self.recipe["public_first_outputs"]
        self.c0_domain = frozenset(self.recipe["c0_initial_token_domain"])
        self.context_inverse = None
        self.unary_work = {"c0_candidate_tokens_removed": 0,
                           "unexposed_c0_unary_frontiers_added": 0,
                           "empty_c0_unary_rejections": 0}
        super().__init__(self.recipe["rebased_training_ciphertext"],
                         self.recipe["rebased_training_windows"], n, allowed=allowed,
                         normalize_common_first=True, node_limit=node_limit,
                         solution_limit=solution_limit, return_gap_max=0)
        assert self.anchor == c1 and self.initial_state[0][c1] == 0

    def settle(self, assigned, inverse, frontier, domains, used):
        # ready_filter follows settle on this same recursion state. No state or
        # domain from a sibling branch is carried into its unary constraint.
        self.context_inverse = inverse
        result = super().settle(assigned, inverse, frontier, domains, used)
        if not frontier and result is not None:
            assert assigned[self.c0] >= 0
        return result

    def candidates(self, card, occurrences, inverse, frontier, domains, used):
        possible = super().candidates(card, occurrences, inverse, frontier, domains, used)
        if card == self.c0:
            kept = [token for token in possible if token in self.c0_domain]
            self.unary_work["c0_candidate_tokens_removed"] += len(possible)-len(kept)
            return kept
        return possible

    def ready_filter(self, groups, possible, frontier):
        inverse = self.context_inverse
        assert inverse is not None
        c0_assigned = any(card == self.c0 for card in inverse)
        if not c0_assigned and self.c0 not in groups:
            # This is a real global card variable, with no fake event, selector,
            # equality class, or state transition. Base Hall and MRV can see it.
            groups[self.c0] = []
            possible[self.c0] = [token for token in sorted(self.c0_domain) if inverse[token] < 0]
            self.unary_work["unexposed_c0_unary_frontiers_added"] += 1
            if not possible[self.c0]:
                self.unary_work["empty_c0_unary_rejections"] += 1
                return False
        return super().ready_filter(groups, possible, frontier)

    def run(self):
        result = super().run()
        result.update(second_anchor_unary_statistics=dict(self.unary_work),
                      c0_initial_token_domain=sorted(self.c0_domain),
                      public_original_first_outputs=self.recipe["public_first_outputs"],
                      framing="Equivalent second-output anchor, not an additional model condition",
                      hit_budget_filter_enabled=False, native_attempted=False)
        return result


def inverse_cycle(new_cycle, c0, c1):
    """Ciphertext-only inverse from the c1-anchored cycle to the c0 cycle."""
    assert new_cycle[0] == c1
    second_rank = (1-new_cycle.index(c0)) % len(new_cycle)
    old_cycle = swap_top(rotate(new_cycle, -second_rank))
    assert old_cycle[0] == c0
    return old_cycle, second_rank


def public_validate(run, recipe):
    """Restore and validate original first8 before any truth or ninth access."""
    n = recipe["size"]
    c0, c1 = recipe["public_first_outputs"]
    allowed = recipe["declared_allowed_ranks"]
    cipher, specs = recipe["original_training_ciphertext"], recipe["original_training_windows"]
    rows = []
    for solution in run["solutions"]:
        new_cycle = solution["initial_token_order"]
        assert sorted(new_cycle) == list(range(n)) and new_cycle[0] == c1
        assert new_cycle.index(c0) in recipe["c0_initial_token_domain"]
        new_plain = {name: registry.decode(seq, new_cycle)
                     for name, seq in recipe["rebased_training_ciphertext"].items()}
        # The first new rank0 is virtual and is omitted from Q checking.
        assert all(seq[0] == 0 and all(p in allowed for p in seq[1:]) for seq in new_plain.values())
        for spec in recipe["rebased_training_windows"]:
            (a, ai), (b, bi) = spec["reference"], spec["other"]
            assert new_plain[a][ai:ai+spec["length"]] == new_plain[b][bi:bi+spec["length"]]
        old_cycle, second_rank = inverse_cycle(new_cycle, c0, c1)
        assert second_rank in allowed and second_rank != 1
        keys = [rotate(old_cycle, -first_rank) for first_rank in allowed]
        for first_rank, key in zip(allowed, keys):
            plain = {name: registry.decode(seq, key) for name, seq in cipher.items()}
            assert all(seq[:2] == [first_rank, second_rank] for seq in plain.values())
            assert registry.satisfies(plain, specs, None, allowed)
            assert all(plain[name][2:] == new_plain[name][1:] for name in cipher)
            assert all(registry.encode(plain[name], key) == seq for name, seq in cipher.items())
        rows.append({"original_normalized_cycle": old_cycle,
                     "omitted_second_selector_from_public_inverse": second_rank,
                     "compatible_original_first_selectors": allowed,
                     "original_physical_keys": keys,
                     "original_training_prior_equalities_and_literal_replay_pass": True,
                     "all_retained_tail_selectors_agree": True,
                     "scope": "One candidate cycle and all compatible heads; no uniqueness claim"})
    return rows


def truth_after_public_validation(public_rows, plant, withheld):
    """No private key, numeric plaintext, or ninth input is used to infer."""
    rows = []
    for public in public_rows:
        assert public["original_training_prior_equalities_and_literal_replay_pass"]
        keys = public["original_physical_keys"]
        rows.append({"true_original_cycle_recovered": registry.canonical_cycle(public["original_normalized_cycle"]) == registry.canonical_cycle(plant["initial_order"]),
                     "true_original_head_among_public_alternatives": plant["initial_order"] in keys,
                     "wholly_withheld": [{"name": name, "events": len(plant["ciphertext"][name]),
                       "all_heads_predict_after_first_correctly": all(registry.decode(plant["ciphertext"][name], key)[1:] == plant["plaintext_positions"][name][1:] for key in keys),
                       "at_least_one_head_predicts_full_sequence_correctly": any(registry.decode(plant["ciphertext"][name], key) == plant["plaintext_positions"][name] for key in keys)} for name in withheld]})
    return rows


def literal(key, values, encode=False):
    """Independent control oracle in absolute circular slots."""
    slots, pointer, output = list(key), 0, []
    for value in values:
        at = (pointer+value) % len(slots) if encode else slots.index(value)
        output.append(slots[at] if encode else (at-pointer) % len(slots))
        successor = (at+1) % len(slots)
        slots[at], slots[successor] = slots[successor], slots[at]
        pointer = at
    return output


def literal_valid(cipher, specs, key, allowed):
    plain = {name: literal(key, seq) for name, seq in cipher.items()}
    if any(p not in allowed or (i > 0 and p == 1) for seq in plain.values() for i, p in enumerate(seq)):
        return False
    return all(plain[s["reference"][0]][s["reference"][1]:s["reference"][1]+s["length"]] ==
               plain[s["other"][0]][s["other"][1]:s["other"][1]+s["length"]] for s in specs)


def all_cycle_controls():
    cases = head_tail = 0
    for n, allowed in ((3, (0, 1, 2)), (4, (0, 2, 3)),
                       (5, (2, 4)), (6, (0, 1, 2, 4, 5))):
        seen = set()
        for tail in permutations(range(1, n)):
            old = [0]+list(tail)
            after_first = swap_top(old)
            q = after_first.index(1)
            if q not in allowed or q == 1:
                continue
            new = rotate(after_first, q)
            assert new.index(0) == (1-q) % n
            assert inverse_cycle(new, 0, 1) == (old, q)
            seen.add(tuple(new)); cases += 1
            for p0 in allowed:
                key = rotate(old, -p0)
                for rest in product([p for p in allowed if p != 1], repeat=2):
                    assert literal(key, [p0, q]+list(rest), True)[1:] == literal(new, [0]+list(rest), True)
                    head_tail += 1
        domain = {(1-q) % n for q in allowed}
        expected = {(1,)+tail for tail in permutations([c for c in range(n) if c != 1]) if tail.index(0)+1 in domain}
        assert seen == expected
        assert len(seen) == math.factorial(n-2)*len(set(allowed)-{1})
    return {"all_tiny_cycle_bijections": cases, "all_first_head_and_tail_replays": head_tail,
            "first_rank1_and_priors_without_rank0_included": True}


def complete_key_controls():
    rng = random.Random(8306801)
    rows = []
    for n, allowed in ((4, (0, 1, 2)), (5, (0, 2, 3)), (6, (2, 3, 4))):
        for serial in range(12):
            key = list(range(n)); rng.shuffle(key)
            later = tuple(p for p in allowed if p != 1)
            p0 = 1 if serial % 2 and 1 in allowed else rng.choice(allowed)
            p1 = rng.choice(later)
            plain = {name: [p0, p1]+[rng.choice(later) for _ in range(15)] for name in ("a", "b", "c")}
            plain["b"][9:12] = plain["a"][5:8]
            cipher = {name: literal(key, seq, True) for name, seq in plain.items()}
            c0 = cipher["a"][0]
            # The public engine requires this real variable to be observed
            # later. Extend a calibration stream only when the random fixture
            # has not yet exposed it; all registered columns are already fixed.
            for _ in range(200):
                if any(c0 in seq[2:] for seq in cipher.values()):
                    break
                plain["a"].append(rng.choice(later))
                cipher["a"] = literal(key, plain["a"], True)
            assert any(c0 in seq[2:] for seq in cipher.values())
            specs = [{"reference": ["a", 5], "other": ["b", 9], "length": 3}]
            exact = sorted(list(order) for order in permutations(range(n)) if literal_valid(cipher, specs, order, allowed))
            old = base.LazySearch(cipher, specs, n, allowed=allowed, normalize_common_first=True,
                                  node_limit=NODE_LIMIT, solution_limit=None).run()
            new_engine = SecondAnchorSearch(cipher, specs, n, allowed, solution_limit=None)
            new = new_engine.run()
            assert old["search_exhausted"] and new["search_exhausted"]
            old_keys = sorted(rotate(solution["initial_token_order"], -q) for solution in old["solutions"] for q in allowed)
            restored = public_validate(new, new_engine.recipe)
            new_keys = sorted(key for row in restored for key in row["original_physical_keys"])
            assert old_keys == new_keys == exact and key in exact
            rows.append({"size": n, "fixture": serial, "declared_allowed_ranks": list(allowed),
                         "literal_physical_keys_enumerated": math.factorial(n),
                         "surviving_original_physical_keys": len(exact),
                         "old_and_new_complete_key_sets_equal_literal_enumeration": True,
                         "new_search_exhausted": True,
                         "all_public_inverses_and_original_training_replay_pass": True,
                         "second_anchor_unary_statistics": new["second_anchor_unary_statistics"]})
    return rows


def known83_control():
    plant = registry.load_case("plant", codebook_prior="ascii32-upper-space", match_prefixes=True)
    cipher, specs, _ = registry.select_training(plant["ciphertext"], plant["specs"])
    recipe = public_recipe(cipher, specs, 83, FROZEN_Q)
    c0, c1 = recipe["public_first_outputs"]
    old = rotate(plant["initial_order"], plant["initial_order"].index(c0))
    second_rank = swap_top(old).index(c1)
    new = rotate(swap_top(old), second_rank)
    supplied = {"solutions": [{"initial_token_order": new}]}
    restored = public_validate(supplied, recipe)
    assert inverse_cycle(new, c0, c1) == (old, second_rank)
    assert plant["initial_order"] in restored[0]["original_physical_keys"]
    assert sum(map(len, cipher.values())) == 914
    assert sum(map(len, recipe["rebased_training_ciphertext"].values())) == 906
    assert sum(s["length"] for s in recipe["rebased_training_windows"]) == 122
    return {"seed": plant["seed"], "public_first_outputs": [c0, c1],
            "known_state_supplied_for_control_only": True,
            "original_events": 914, "rebased_events": 906, "retained_paired_columns": 122,
            "second_selector": second_rank, "c0_initial_token": new.index(c0),
            "all_27_original_heads_and_exact_inverse_verified": True,
            "ninth_not_evaluated": True, "unknown_key_search_run": False}


def offline():
    return {"source_sha256": sha(Path(__file__)), "baseline_source_sha256": sha(Path(base.__file__)),
            "operation": "Emit selected rank, rotate left to selected, swap top/successor",
            "derivation": {"old_cycle": "K anchors original c0 at0",
                           "new_cycle": "R=rotate_left(swap01(K),p1), anchors c1 at0",
                           "omitted_selector": "p1=(1-token_R(c0)) modN",
                           "inverse": "K=swap01(rotate_right(R,p1))",
                           "original_head": "Any p0 in frozen Q; physical key=rotate_right(K,p0)"},
            "all_cycle_controls": all_cycle_controls(),
            "complete_key_controls": complete_key_controls(),
            "known83_inverse_control": known83_control(),
            "unary_scope": "Actual global card variable c0; no fake event or selector",
            "traversal_scope": "Base MRV/Hall/degree scores and ascending token order; c0 unary can be exposed early",
            "model_scope": "Equivalent frozen-Q framing; no stronger model assumption or decoder claim",
            "support_cardinality_scope": "Explicit Q only; unknown-support palette would need omitted p1 counted",
            "two_gap_scope": "Original event2 redundant arc is absent; exact concrete decks still impose it",
            "hit_budget_filter_enabled": False, "native_attempted": False, "eye_attempted": False,
            "optional_search_reexecuted": False, "timing_fields": False}


def benchmark(output):
    plant = registry.load_case("plant", codebook_prior="ascii32-upper-space", match_prefixes=True)
    cipher, specs, withheld = registry.select_training(plant["ciphertext"], plant["specs"])
    engine = SecondAnchorSearch(cipher, specs, 83, FROZEN_Q)
    # The public recipe and frozen default controls exist before this one run.
    baseline_path = ROOT/"results"/"adjacent_hit_budget_attempts.json"
    prior = json.loads(baseline_path.read_text(encoding="utf-8"))
    baseline = next(row["inference"] for row in prior["attempts"] if not row["filter_enabled"])
    assert prior["public_inference_inputs"]["training_ciphertext"] == cipher
    assert prior["public_inference_inputs"]["training_windows"] == engine.recipe["original_training_windows"]
    started = time.perf_counter()
    run = engine.run()
    elapsed = time.perf_counter()-started
    public = public_validate(run, engine.recipe)
    validation = truth_after_public_validation(public, plant, withheld)
    result = {"source_sha256": sha(Path(__file__)), "baseline_source_sha256": sha(Path(base.__file__)),
              "case": "Frozen prefix-matched N83 plant8305102, original first8 only",
              "public_inference_recipe": engine.recipe,
              "node_limit": NODE_LIMIT, "solution_limit": 1,
              "inference": run, "elapsed_seconds_optional_telemetry": elapsed,
              "public_original_training_validation": public,
              "truth_and_ninth_validation_after_public_validation": validation,
              "heldout_scope": base.heldout_scope(plant, cipher, withheld),
              "candidate_validation_order": "New unary/deck, public inverse, original first8/Q/122 columns, then truth/ninth",
              "known_state_or_numeric_plaintext_supplied_to_inference": False,
              "frozen_rank_prior_supplied": True,
              "comparison": {"previous_baseline_archive": str(baseline_path.relative_to(ROOT)),
                             "previous_baseline_archive_sha256": sha(baseline_path),
                             "baseline_training_events": baseline["training_events"],
                             "alternate_training_events": run["training_events"],
                             "baseline_status": baseline["status"],
                             "baseline_statistics": baseline["statistics"],
                             "baseline_rerun": False,
                             "comparison_scope": "Equal100k visited-node cap; different equivalent framing. Separately measured telemetry is not an isolated speed ratio."},
              "attempt_count": 1, "baseline_rerun": False, "budget_extended": False,
              "hit_budget_filter_enabled": False, "native_attempted": False, "eye_attempted": False,
              "scope": "A limit is unknown. One returned candidate cannot establish uniqueness or plaintext."}
    base.save_json(output, result)
    print(json.dumps({"status": run["status"], "statistics": run["statistics"],
                      "unary_work": run["second_anchor_unary_statistics"], "seconds": elapsed,
                      "output": str(output)}), flush=True)


def replay_archive(path):
    archived = json.loads(path.read_text(encoding="utf-8"))
    assert archived["source_sha256"] == sha(Path(__file__))
    assert archived["baseline_source_sha256"] == sha(Path(base.__file__))
    assert archived["attempt_count"] == 1 and archived["node_limit"] == NODE_LIMIT
    assert not archived["baseline_rerun"] and not archived["budget_extended"]
    assert not archived["native_attempted"] and not archived["eye_attempted"]
    assert not archived["hit_budget_filter_enabled"]
    assert not archived["known_state_or_numeric_plaintext_supplied_to_inference"]
    plant = registry.load_case("plant", codebook_prior="ascii32-upper-space", match_prefixes=True)
    cipher, specs, withheld = registry.select_training(plant["ciphertext"], plant["specs"])
    recipe = public_recipe(cipher, specs, 83, FROZEN_Q)
    assert recipe == archived["public_inference_recipe"]
    run = archived["inference"]
    assert run["training_events"] == 906 and run["paired_window_columns"] == 122
    public = public_validate(run, recipe)
    assert public == archived["public_original_training_validation"]
    assert truth_after_public_validation(public, plant, withheld) == archived["truth_and_ninth_validation_after_public_validation"]
    if run["status"] == "unknown":
        assert not run["solutions"] and not run["search_exhausted"]
        assert run["statistics"]["search_nodes"] == NODE_LIMIT and run["stop_reason"] == "node_limit"
    assert base.heldout_scope(plant, cipher, withheld) == archived["heldout_scope"]
    return {"archived_attempts": 1, "saved_candidate_cycles_publicly_replayed": len(public),
            "optional_search_not_reexecuted": True, "solver_or_compiler_required": False,
            "eye_attempted": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("offline", "benchmark"), default="offline")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--replay-result", type=Path)
    args = parser.parse_args()
    if args.replay_result:
        print(json.dumps(replay_archive(args.replay_result))); return
    if args.mode == "benchmark":
        benchmark(args.output or ROOT/"results"/"adjacent_second_anchor_attempts.json")
    else:
        result = offline()
        output = args.output or ROOT/"results"/"adjacent_second_anchor.json"
        base.save_json(output, result)
        print(json.dumps({"complete_tiny_cases": len(result["complete_key_controls"]),
                          "physical_keys_enumerated": sum(row["literal_physical_keys_enumerated"] for row in result["complete_key_controls"]),
                          "output": str(output)}))


if __name__ == "__main__":
    main()
