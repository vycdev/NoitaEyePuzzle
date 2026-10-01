"""Flat pure bit-vector recovery for a rotate / adjacent-swap cipher.

Only one unknown initial permutation and pointer are keyed. Hidden ranks
are constrained by equality windows and an optional shared support bound.
"""
from __future__ import annotations

from itertools import permutations
from collections import Counter
from pathlib import Path
import argparse
import hashlib
import json
import random
import sys
import tempfile
import time

import adjacent_rotation_search as original

ROOT = Path(__file__).resolve().parents[1]
FROZEN_CODEBOOKS = {"ascii32-upper-space": [0]+list(range(33, 59))}


def encode(ranks, initial):
    n = len(initial)
    order, cipher = list(initial), []
    for event, p in enumerate(ranks):
        assert 0 <= p < n and (event == 0 or p != 1)
        cipher.append(order[p])
        order = order[p:]+order[:p]
        order[0], order[1] = order[1], order[0]
    return cipher


def decode(cipher, initial):
    order, ranks = list(initial), []
    for c in cipher:
        p = order.index(c)
        ranks.append(p)
        order = order[p:]+order[:p]
        order[0], order[1] = order[1], order[0]
    return ranks


def initial_coordinates(initial):
    n = len(initial)
    anchor = initial.index(0)
    return [(initial.index(c)-anchor) % n for c in range(n)], -anchor % n


def canonical_cycle(initial):
    at = initial.index(0)
    return list(initial[at:])+list(initial[:at])


def window_specs(specs, policy="suffix"):
    if policy == "full":
        return [dict(s) for s in specs]
    assert policy == "suffix"
    return [{**s, "reference": [s["reference"][0], s["reference"][1]+1],
             "other": [s["other"][0], s["other"][1]+1], "length": s["length"]-1}
            for s in specs if s["length"] > 1]


def two_gap_check(cipher, ranks, n):
    checked, returns = 0, 0
    for i in range(2, len(cipher)):
        previous = ranks[i-1]
        assert previous != 1
        inverse_position = 0 if previous == 0 else n+1-previous
        repeat = cipher[i] == cipher[i-2]
        assert repeat == (ranks[i] == inverse_position)
        checked += 1
        returns += repeat
    return checked, returns


def consecutive_returns(cipher, max_gap):
    previous = {}
    pairs = []
    for event, card in enumerate(cipher):
        if card in previous and 3 <= event-previous[card] <= max_gap:
            pairs.append((previous[card], event))
        previous[card] = event
    return pairs


def return_gap_check(cipher, ranks, n, max_gap=12):
    pairs = consecutive_returns(cipher, max_gap)
    for start, end in pairs:
        target = 1
        for event in range(start+1, end):
            rank = ranks[event]
            assert rank != target
            rotated = (target-rank) % n
            assert rotated != 0
            target = 0 if rotated == 1 else rotated
        assert ranks[end] == target
    return len(pairs)


def flat_decode(cipher, initial):
    n = len(initial)
    y, pointer = initial_coordinates(initial)
    ranks = []
    for c in cipher:
        r = y[c]
        successor = (r+1) % n
        ranks.append((r-pointer) % n)
        y = [successor if x == c else r if slot == successor else slot for x, slot in enumerate(y)]
        pointer = r
        assert sorted(y) == list(range(n))
    return ranks


def make_trie(cipher, shared=True):
    nodes = [{"children": {}, "parent": None, "card": None}]
    paths = {}
    for name, seq in cipher.items():
        at, path = 0, []
        for event, card in enumerate(seq):
            token = card if shared else (name, event, card)
            if token not in nodes[at]["children"]:
                child = len(nodes)
                nodes[at]["children"][token] = child
                nodes.append({"children": {}, "parent": at, "card": card})
            at = nodes[at]["children"][token]
            path.append(at)
        paths[name] = path
    for at in range(len(nodes)-1, -1, -1):
        nodes[at]["live"] = set()
        for child in nodes[at]["children"].values():
            nodes[at]["live"].add(nodes[child]["card"])
            nodes[at]["live"].update(nodes[child]["live"])
    return nodes, paths


def live_trie_decode(cipher, initial):
    n = len(initial)
    nodes, paths = make_trie(cipher)
    y, pointer = initial_coordinates(initial)
    states = [({c: y[c] for c in nodes[0]["live"]}, pointer)]
    ranks = [None]
    for node in nodes[1:]:
        previous, pointer = states[node["parent"]]
        c = node["card"]
        r, successor = previous[c], (previous[c]+1) % n
        ranks.append((r-pointer) % n)
        states.append(({x: successor if x == c else r if previous[x] == successor else previous[x] for x in node["live"]}, r))
    return {name: [ranks[node] for node in path] for name, path in paths.items()}


def live_state_controls():
    rng = random.Random(8304201)
    rows = []
    for n in (5, 11, 83):
        events, reduced, complete, returns, first_ones = 0, 0, 0, 0, 0
        for serial in range(30):
            initial = list(range(n))
            rng.shuffle(initial)
            prefix = [rng.randrange(n)]
            for _ in range(12):
                prefix.append(rng.choice([c for c in range(n) if c != prefix[-1]]))
            cipher = {}
            for name in ("a", "b", "c"):
                seq = list(prefix)
                for _ in range(35+serial % 7):
                    seq.append(rng.choice([c for c in range(n) if c != seq[-1]]))
                cipher[name] = seq
            decoded = live_trie_decode(cipher, initial)
            assert all(decoded[name] == decode(seq, initial) == flat_decode(seq, initial) for name, seq in cipher.items())
            for name, seq in cipher.items():
                two_gap_check(seq, decoded[name], n)
                returns += return_gap_check(seq, decoded[name], n)
                first_ones += decoded[name][0] == 1
            nodes, _ = make_trie(cipher)
            events += sum(map(len, cipher.values()))
            reduced += sum(len(node["live"]) for node in nodes[1:])
            complete += (len(nodes)-1)*n
        rows.append({"size": n, "random_keys": 30, "body_events_crosschecked": events,
                     "full_trie_state_entries": complete, "future_live_entries": reduced,
                     "shared_prefix_and_dropped_neighbor_crosscheck": True,
                     "two_gap_iff_crosschecked": True, "return_gap_max": 12,
                     "consecutive_return_constraints_crosschecked": returns,
                     "allowed_first_rank1_instances_checked": first_ones})
    return rows


def first_rank1_controls():
    rng = random.Random(8304301)
    rows = []
    for n in (5, 11, 83):
        initial = list(range(n))
        rng.shuffle(initial)
        positions = [1]+[rng.choice([p for p in range(n) if p != 1]) for _ in range(60)]
        cipher = encode(positions, initial)
        assert decode(cipher, initial) == flat_decode(cipher, initial) == positions
        assert live_trie_decode({"a": cipher}, initial)["a"] == positions
        assert all(a != b for a, b in zip(cipher, cipher[1:]))
        two_gap_check(cipher, positions, n)
        return_gap_check(cipher, positions, n)
        rows.append({"size": n, "events": len(cipher), "first_position": 1,
                     "later_rank1_forbidden": True, "no_immediate_cipher_repeat": True,
                     "materialized_flat_future_live_replays_agree": True})
    return rows


def satisfies(plain, specs, max_symbols, allowed_positions=None):
    if any(1 in seq[1:] for seq in plain.values()):
        return False
    if max_symbols is not None and len({p for seq in plain.values() for p in seq}) > max_symbols:
        return False
    if allowed_positions is not None and any(p not in allowed_positions for seq in plain.values() for p in seq):
        return False
    return all(plain[a][ai:ai+s["length"]] == plain[b][bi:bi+s["length"]]
               for s in specs for (a, ai), (b, bi) in [(s["reference"], s["other"])])


def select_training(cipher, specs, all_messages=False):
    names = list(cipher)
    training = names if all_messages else names[:-1]
    train_cipher = {n: cipher[n] for n in training}
    train_specs = [s for s in specs if s["reference"][0] in train_cipher and s["other"][0] in train_cipher]
    return train_cipher, train_specs, [] if all_messages else names[-1:]


def head_alternatives(cipher, specs, cycle, max_symbols, allowed_positions=None):
    alternatives = []
    for pointer in range(len(cycle)):
        key = cycle[pointer:]+cycle[:pointer]
        plain = {name: decode(seq, key) for name, seq in cipher.items()}
        if satisfies(plain, specs, max_symbols, allowed_positions):
            alternatives.append({"initial_pointer_in_card0_frame": pointer,
                                 "first_positions": {name: seq[0] for name, seq in plain.items()},
                                 "support": sorted({p for seq in plain.values() for p in seq})})
    return alternatives


def small_plant(n=11, seed=8304101, head_coverage=False, window_policy="suffix"):
    rng = random.Random(seed)
    initial = list(range(n))
    rng.shuffle(initial)
    count = min(4, n-2)
    codebook = rng.sample([p for p in range(n) if p != 1], count)
    lengths = {"train_a": 34 if n > 5 else 18, "train_b": 39 if n > 5 else 21}
    if head_coverage:
        lengths["train_c"] = 37 if n > 5 else 20
        if count == 4:
            lengths["train_d"] = 36
    lengths["withheld"] = 31 if n > 5 else 17
    specs = [{"family": "small_word8", "reference": ["train_a", 3], "other": ["train_b", 5], "length": 8},
             {"family": "small_word4", "reference": ["train_a", 10], "other": ["train_b", 14], "length": 4},
             {"family": "withheld_word7", "reference": ["train_a", 5], "other": ["withheld", 7], "length": 7}]
    if head_coverage:
        specs.append({"family": "small_extra6", "reference": ["train_a", 11], "other": ["train_c", 8], "length": 6})
        if count == 4:
            specs.append({"family": "small_extra5", "reference": ["train_a", 13], "other": ["train_d", 6], "length": 5})
    specs = window_specs(specs, window_policy)
    parent = {(name, t): (name, t) for name, length in lengths.items() for t in range(length)}
    def find(x):
        if parent[x] != x:
            parent[x] = find(parent[x])
        return parent[x]
    for spec in specs:
        (a, ai), (b, bi) = spec["reference"], spec["other"]
        for k in range(spec["length"]):
            parent[find((a, ai+k))] = find((b, bi+k))
    classes = {event: find(event) for event in parent}
    assigned = {event: rng.choice(codebook) for event in dict.fromkeys(classes.values())}
    if head_coverage:
        for name, p in zip(list(lengths)[:-1], codebook):
            assigned[classes[(name, 0)]] = p
    plain = {name: [assigned[classes[(name, t)]] for t in range(length)] for name, length in lengths.items()}
    cipher = {name: encode(seq, initial) for name, seq in plain.items()}
    assert satisfies(plain, specs, count)
    assert all(decode(cipher[name], initial) == plain[name] == flat_decode(cipher[name], initial) for name in plain)
    return {"size": n, "seed": seed, "initial_order": initial, "codebook": sorted(codebook),
            "plaintext_positions": plain, "ciphertext": cipher, "specs": specs,
            "head_coverage_generation_policy": head_coverage, "window_policy": window_policy}


def tiny_enumeration(head_coverage=False, window_policy="suffix"):
    plant = small_plant(5, 8304005, head_coverage, window_policy)
    cipher, specs, withheld = select_training(plant["ciphertext"], plant["specs"])
    surviving = []
    for key in permutations(range(5)):
        plain = {n: decode(seq, key) for n, seq in cipher.items()}
        for n, seq in cipher.items():
            assert flat_decode(seq, key) == plain[n]
        if satisfies(plain, specs, len(plant["codebook"])):
            surviving.append(list(key))
    assert plant["initial_order"] in surviving
    predictions = [decode(plant["ciphertext"][withheld[0]], key) for key in surviving]
    return {"size": 5, "seed": plant["seed"], "exhaustive_relative_orders": 120,
            "gauge_parameterizations": "(N-1)! card0-normalized coordinate permutations times N free pointers = N! relative orders",
            "training_events": sum(map(len, cipher.values())), "support_bound": len(plant["codebook"]),
            "training_specs": specs, "surviving_orders": surviving,
            "true_order": plant["initial_order"], "true_order_survives": True,
            "head_coverage_generation_policy": head_coverage,
            "window_policy": window_policy,
            "unique_cyclic_order_recovered": len({tuple(canonical_cycle(key)) for key in surviving}) == 1,
            "all_survivors_predict_withheld_after_first_correctly": all(p[1:] == plant["plaintext_positions"][withheld[0]][1:] for p in predictions),
            "wholly_withheld_message": withheld[0], "withheld_ciphertext": plant["ciphertext"][withheld[0]],
            "withheld_expected_positions": plant["plaintext_positions"][withheld[0]],
            "all_survivors_predict_withheld_correctly": all(p == plant["plaintext_positions"][withheld[0]] for p in predictions),
            "full_unknown_key_recovered": len(surviving) == 1,
            "scope": "Key-blind exhaustive finite recovery at N5; not evidence of tractability at N83."}


def arithmetic_check():
    rows = []
    for n in (5, 11, 83):
        bits, checked = n.bit_length(), 0
        mask = (1 << bits)-1
        for r in range(n):
            for pointer in range(n):
                rank = ((r-pointer) if r >= pointer else (r+(n-pointer))) & mask
                assert rank == (r-pointer) % n
                checked += 1
        rows.append({"size": n, "bits": bits, "all_canonical_rank_pairs_checked": checked})
    return rows


def offline_model_size(cipher, specs, n=83, return_gap_max=0):
    nodes, _ = make_trie(cipher)
    pairs = [pair for seq in cipher.values() for pair in consecutive_returns(seq, return_gap_max)]
    return {"training_events": sum(map(len, cipher.values())), "raw_full_card_state_entries": n*sum(map(len, cipher.values())),
            "shared_prefix_edges": len(nodes)-1, "future_live_state_entries": sum(len(node["live"]) for node in nodes[1:]),
            "bits_per_position": n.bit_length(), "initial_position_variables": n, "initial_pointer_variables": 1,
            "codebook_booleans": n, "training_window_pairs": len(specs),
            "training_paired_columns": sum(s["length"] for s in specs),
            "two_gap_iff_constraints": sum(max(0, len(seq)-2) for seq in cipher.values()),
            "return_gap_max": return_gap_max, "consecutive_return_constraints": len(pairs),
            "consecutive_return_intermediate_steps": sum(end-start-1 for start, end in pairs),
            "array_variables": 0}


def declared_codebook_plant(bodies, specs, prior, seed=8305101, match_prefixes=False):
    """A prior is frozen before ciphertext generation, never fitted to Eye."""
    rng = random.Random(seed)
    initial = list(range(83))
    rng.shuffle(initial)
    codes = FROZEN_CODEBOOKS[prior]
    parent = {(name, event): (name, event) for name, seq in bodies.items() for event in range(len(seq))}
    def find(event):
        if parent[event] != event:
            parent[event] = find(parent[event])
        return parent[event]
    for spec in specs:
        (a, ai), (b, bi) = spec["reference"], spec["other"]
        for k in range(spec["length"]):
            parent[find((a, ai+k))] = find((b, bi+k))
    prefix_nodes, prefix_paths = make_trie(bodies)
    occurrences = {}
    for name, path in prefix_paths.items():
        for event, node in enumerate(path):
            occurrences.setdefault(node, []).append((name, event))
    if match_prefixes:
        for events in occurrences.values():
            for event in events[1:]:
                parent[find(events[0])] = find(event)
    classes = {event: find(event) for event in parent}
    assigned = {event: rng.choice(codes) for event in dict.fromkeys(classes.values())}
    if match_prefixes:
        for node in prefix_nodes:
            branches = [classes[occurrences[child][0]] for child in node["children"].values()]
            if len(branches) > 1:
                assert len(set(branches)) == len(branches), "Registered action classes contradict distinct common-prefix branches"
                assigned.update(zip(branches, rng.sample(codes, len(branches))))
    plain = {name: [assigned[classes[(name, i)]] for i in range(len(seq))] for name, seq in bodies.items()}
    cipher = {name: encode(seq, initial) for name, seq in plain.items()}
    assert satisfies(plain, specs, len(codes))
    assert {p for seq in plain.values() for p in seq} == set(codes)
    if match_prefixes:
        for a in bodies:
            for b in bodies:
                source_prefix = next((i for i, (x, y) in enumerate(zip(bodies[a], bodies[b])) if x != y), min(len(bodies[a]), len(bodies[b])))
                planted_prefix = next((i for i, (x, y) in enumerate(zip(cipher[a], cipher[b])) if x != y), min(len(cipher[a]), len(cipher[b])))
                assert source_prefix == planted_prefix
    return {"size": 83, "seed": seed, "initial_order": initial, "plaintext_positions": plain,
            "ciphertext": cipher, "specs": specs, "codebook": codes, "declared_codebook_prior": prior,
            "literal_prefix_trie_matched": match_prefixes,
            "prefix_generation_policy": "Unify plaintext events at the actual ciphertext prefix-trie nodes and require sibling action codes distinct." if match_prefixes else None}


def load_case(case, window_policy="suffix", codebook_prior=None, match_prefixes=False):
    if case in ("tiny", "small"):
        assert codebook_prior is None and not match_prefixes
        return small_plant(5 if case == "tiny" else 11, 8304005 if case == "tiny" else 8304101, True, window_policy)
    bodies, specs = original.load_body()
    specs = window_specs(specs, window_policy)
    if case == "eye":
        return {"size": 83, "ciphertext": bodies, "specs": specs, "window_policy": window_policy,
                "declared_codebook_prior": codebook_prior}
    if codebook_prior:
        return declared_codebook_plant(bodies, specs, codebook_prior, 8305102 if match_prefixes else 8305101, match_prefixes) | {"window_policy": window_policy}
    assert not match_prefixes, "Prefix-matched calibration is declared for the separately frozen codebook plant"
    plant = original.matched_plant(bodies, specs)
    return {"size": 83, "ciphertext": plant["ciphertext"], "specs": specs,
            "initial_order": plant["initial_order"], "plaintext_positions": plant["plaintext_positions"],
            "seed": plant["seed"], "codebook": sorted(plant["position_codebook"]), "window_policy": window_policy}


def solve_case(plant, timeout_ms, encoding, max_symbols, known_order, all_messages, solver_path,
               state_reduction="live", prefix_trie=True, local_recurrence=True, return_gap_max=0,
               export_smt2=None, build_only=False):
    sys.path.insert(0, solver_path or str(Path(tempfile.gettempdir()) / "noita_holdswap_z3"))
    import z3
    if not hasattr(z3, "Solver"):
        raise RuntimeError("Existing isolated Z3 is unreadable; use a permitted identity or accessible --solver-path.")
    started = time.perf_counter()
    n, bits = plant["size"], plant["size"].bit_length()
    cipher, specs, withheld = select_training(plant["ciphertext"], plant["specs"], all_messages)
    value = lambda x: z3.BitVecVal(x, bits)
    bound = lambda x: z3.ULT(x, value(n))
    solver = z3.SolverFor("QF_BV")
    solver.set(timeout=timeout_ms, random_seed=8304101)
    if known_order:
        coords, pointer = initial_coordinates(plant["initial_order"])
        initial_y, initial_t = [value(x) for x in coords], value(pointer)
    else:
        initial_y = [z3.BitVec(f"X0_{c}", bits) for c in range(n)]
        initial_t = z3.BitVec("T0", bits)
        solver.add(*(bound(x) for x in initial_y), z3.Distinct(*initial_y), initial_y[0] == 0, bound(initial_t))
    allowed = None
    prior = plant.get("declared_codebook_prior")
    if prior:
        assert max_symbols is None or max_symbols >= len(FROZEN_CODEBOOKS[prior])
        allowed = [z3.BoolVal(p in FROZEN_CODEBOOKS[prior]) for p in range(n)]
    elif max_symbols is not None:
        allowed = [z3.Bool(f"allowed_{p}") for p in range(n)]
        solver.add(z3.PbLe([(x, 1) for x in allowed], max_symbols))
    def membership(rank):
        if z3.is_bv_value(rank):
            return allowed[rank.as_long()]
        leaves = (allowed or [])+[z3.BoolVal(False)]*((1 << bits)-n)
        for bit in range(bits):
            test = z3.Extract(bit, bit, rank) == z3.BitVecVal(1, 1)
            leaves = [z3.If(test, leaves[i+1], leaves[i]) for i in range(0, len(leaves), 2)]
        assert len(leaves) == 1
        return leaves[0]
    nodes, paths = make_trie(cipher, prefix_trie)
    initial_live = nodes[0]["live"] if state_reduction == "live" else set(range(n))
    states = [({c: initial_y[c] for c in initial_live}, initial_t)]
    edge_ranks = [None]
    fresh_variables = 0
    state_entries = 0
    for node_id, node in enumerate(nodes[1:], 1):
            y, pointer = states[node["parent"]]
            card = node["card"]
            selected = y[card]
            successor = z3.If(selected == value(n-1), value(0), selected+value(1))
            rank = z3.If(z3.UGE(selected, pointer), selected-pointer, selected+(value(n)-pointer))
            if known_order:
                selected, successor, rank = map(z3.simplify, (selected, successor, rank))
            edge_ranks.append(rank)
            if node["parent"]:
                solver.add(rank != value(1))
            if allowed is not None:
                solver.add(membership(rank))
            live = sorted(node["live"] if state_reduction == "live" else range(n))
            expressions = {c: successor if c == card else z3.If(y[c] == successor, selected, y[c]) for c in live}
            state_entries += len(live)
            if known_order:
                next_y = {c: z3.simplify(expr) for c, expr in expressions.items()}
            elif encoding == "fresh":
                next_y = {c: z3.BitVec(f"Y_node{node_id}_{c}", bits) for c in live}
                solver.add(*(next_y[c] == expressions[c] for c in live))
                fresh_variables += len(live)
            else:
                next_y = expressions
            states.append((next_y, selected))
    ranks = {name: [edge_ranks[node] for node in path] for name, path in paths.items()}
    recurrence_constraints = 0
    if local_recurrence:
        for name, seq in cipher.items():
            for i in range(2, len(seq)):
                previous = ranks[name][i-1]
                returning_position = z3.If(previous == value(0), value(0), value(n+1)-previous)
                solver.add((ranks[name][i] == returning_position) == z3.BoolVal(seq[i] == seq[i-2]))
                recurrence_constraints += 1
    return_constraints, return_intermediate_steps = 0, 0
    for name, seq in cipher.items():
        for start, end in consecutive_returns(seq, return_gap_max):
            target = value(1)
            for event in range(start+1, end):
                rank = ranks[name][event]
                solver.add(rank != target)
                rotated = z3.If(z3.UGE(target, rank), target-rank, target+(value(n)-rank))
                solver.add(rotated != value(0))
                target = z3.If(rotated == value(1), value(0), rotated)
                return_intermediate_steps += 1
            solver.add(ranks[name][end] == target)
            return_constraints += 1
    for spec in specs:
        (a, ai), (b, bi) = spec["reference"], spec["other"]
        solver.add(*(ranks[a][ai+k] == ranks[b][bi+k] for k in range(spec["length"])))
    build_elapsed = time.perf_counter()-started
    model_size = {"size": n, "bits_per_position": bits, "training_events": sum(map(len, cipher.values())),
                  "fresh_state_position_variables": fresh_variables,
                  "initial_position_variables": 0 if known_order else n,
                  "initial_pointer_variables": 0 if known_order else 1,
                  "codebook_boolean_variables": 0 if allowed is None or prior else n,
                  "conditional_window_pairs": len(specs), "conditional_paired_columns": sum(s["length"] for s in specs),
                  "logic": "QF_BV", "array_variables": 0,
                  "state_reduction": state_reduction, "prefix_trie": prefix_trie,
                  "distinct_cipher_prefix_edges": len(nodes)-1, "retained_state_entries": state_entries,
                  "two_gap_redundant_constraints": recurrence_constraints,
                  "consecutive_return_gap_max": return_gap_max,
                  "consecutive_return_constraints": return_constraints,
                  "consecutive_return_intermediate_steps": return_intermediate_steps,
                  "gauge": "X0[label0]=0; initial pointer T0 independently free"}
    print(json.dumps({"phase": "built", "encoding": encoding, "build_seconds": round(build_elapsed, 3), "model_size": model_size}), flush=True)
    if export_smt2:
        Path(export_smt2).write_text(solver.to_smt2(), encoding="utf-8", newline="\n")
    outcome = None if build_only else solver.check()
    result = {"outcome": "not_run" if build_only else str(outcome), "solver_version": z3.get_version_string(), "encoding": encoding,
              "timeout_ms": timeout_ms, "build_seconds": round(build_elapsed, 3),
              "total_elapsed_seconds": round(time.perf_counter()-started, 3), "model_size": model_size,
              "initial_order_supplied": known_order, "numeric_plaintext_positions_supplied": False,
              "support_bound": max_symbols, "training_messages": list(cipher), "wholly_withheld_messages": withheld,
              "window_policy": plant.get("window_policy", "unspecified"),
              "declared_codebook_prior": prior,
              "declared_rank_set": FROZEN_CODEBOOKS[prior] if prior else None,
              "literal_prefix_trie_matched": plant.get("literal_prefix_trie_matched", False),
              "plant_seed": plant.get("seed"),
              "smt2_export_path": export_smt2,
              "scope": "No rejection from timeout; candidate capacity alone is not plaintext or a natural-language codebook."}
    if outcome == z3.unknown:
        result["reason"] = solver.reason_unknown()
    elif outcome == z3.sat:
        model = solver.model()
        coordinates = [model.eval(x).as_long() for x in initial_y]
        t = model.eval(initial_t).as_long()
        assert sorted(coordinates) == list(range(n)) and coordinates[0] == 0 and 0 <= t < n
        slots = [None]*n
        for c, slot in enumerate(coordinates):
            slots[slot] = c
        key = [slots[(t+p) % n] for p in range(n)]
        decoded = {name: decode(seq, key) for name, seq in cipher.items()}
        solved = {name: [model.eval(x).as_long() for x in seq] for name, seq in ranks.items()}
        assert solved == decoded and satisfies(decoded, specs, max_symbols, FROZEN_CODEBOOKS[prior] if prior else None)
        assert all(flat_decode(cipher[name], key) == seq and encode(seq, key) == cipher[name] for name, seq in decoded.items())
        held_predictions = {name: decode(plant["ciphertext"][name], key) for name in withheld}
        result.update(initial_order_candidate=key, initial_coordinates=coordinates, initial_pointer=t,
                      training_positions=decoded, training_support=sorted({p for seq in decoded.values() for p in seq}),
                      all_training_replay_checks_passed=True, withheld_predicted_positions=held_predictions)
        cycle = canonical_cycle(key)
        heads = head_alternatives(cipher, specs, cycle, max_symbols, FROZEN_CODEBOOKS[prior] if prior else None)
        result["compatible_initial_pointers_for_recovered_cycle"] = heads
        result["compatible_initial_pointers_scope"] = "Training constraints only; wholly withheld ciphertext was not used to fit the key or head."
        result["withheld_first_position_alternatives"] = {name: sorted({decode(plant["ciphertext"][name], cycle[h["initial_pointer_in_card0_frame"]:]+cycle[:h["initial_pointer_in_card0_frame"]])[0] for h in heads}) for name in withheld}
        result["withheld_first_position_alternatives_scope"] = "Predictions from training-compatible heads; a withheld first rank can invalidate a frozen-prior head without changing its tail."
        if prior:
            result["withheld_declared_rank_prior_satisfied"] = all(p in FROZEN_CODEBOOKS[prior] for seq in held_predictions.values() for p in seq)
            result["withheld_first_alternatives_inside_declared_prior"] = {name: [p for p in choices if p in FROZEN_CODEBOOKS[prior]] for name, choices in result["withheld_first_position_alternatives"].items()}
        if "initial_order" in plant:
            result["matches_true_initial_order"] = key == plant["initial_order"]
            result["matches_true_cyclic_order"] = canonical_cycle(key) == canonical_cycle(plant["initial_order"])
            result["withheld_after_first_exact"] = all(held_predictions[name][1:] == plant["plaintext_positions"][name][1:] for name in withheld)
            result["withheld_exact_positions_recovered"] = all(held_predictions[name] == plant["plaintext_positions"][name] for name in withheld)
            result["full_keyblind_recovery_success"] = not known_order and result["matches_true_initial_order"] and result["withheld_exact_positions_recovered"]
            result["keyblind_cyclic_recovery_success"] = not known_order and result["matches_true_cyclic_order"] and result["withheld_after_first_exact"]
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--solver-case", choices=("tiny", "small", "plant", "eye"))
    parser.add_argument("--encoding", choices=("fresh", "dag"), default="fresh")
    parser.add_argument("--known-order", action="store_true")
    parser.add_argument("--all-messages", action="store_true")
    parser.add_argument("--max-symbols", type=int)
    parser.add_argument("--timeout-ms", type=int, default=30000)
    parser.add_argument("--solver-path")
    parser.add_argument("--state-reduction", choices=("live", "full"), default="live")
    parser.add_argument("--no-prefix-trie", action="store_true")
    parser.add_argument("--window-policy", choices=("suffix", "full"), default="suffix")
    parser.add_argument("--no-local-recurrence", action="store_true")
    parser.add_argument("--return-gap-max", type=int, default=0)
    parser.add_argument("--codebook-prior", choices=tuple(FROZEN_CODEBOOKS))
    parser.add_argument("--match-prefixes", action="store_true")
    parser.add_argument("--export-smt2")
    parser.add_argument("--build-only", action="store_true")
    args = parser.parse_args()
    if args.solver_case:
        plant = load_case(args.solver_case, args.window_policy, args.codebook_prior, args.match_prefixes)
        assert not args.known_order or args.solver_case != "eye"
        bound = args.max_symbols
        if bound is None and args.solver_case != "eye":
            bound = len(plant["codebook"])
        result = solve_case(plant, args.timeout_ms, args.encoding, bound, args.known_order, args.all_messages, args.solver_path,
                            args.state_reduction, not args.no_prefix_trie, not args.no_local_recurrence, args.return_gap_max,
                            args.export_smt2, args.build_only)
        result["case"] = args.solver_case
        folder = Path(tempfile.gettempdir()) / "noita_adjacent_bv"
        folder.mkdir(exist_ok=True)
        path = folder / f"{args.solver_case}_{args.window_policy}_{args.codebook_prior or 'unknowncodes'}_prefixmatch{args.match_prefixes}_{args.encoding}_{args.state_reduction}_{not args.no_prefix_trie}_{not args.no_local_recurrence}_g{args.return_gap_max}_{args.timeout_ms}_{bound}_{args.known_order}_{args.all_messages}_buildonly{args.build_only}.json"
        path.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8", newline="\n")
        summary_fields = ("case", "outcome", "reason", "solver_version", "encoding", "timeout_ms", "build_seconds", "total_elapsed_seconds",
                          "model_size", "initial_order_supplied", "numeric_plaintext_positions_supplied", "support_bound", "window_policy",
                          "declared_codebook_prior", "literal_prefix_trie_matched", "plant_seed", "smt2_export_path",
                          "matches_true_initial_order", "matches_true_cyclic_order", "withheld_after_first_exact", "withheld_exact_positions_recovered",
                          "full_keyblind_recovery_success", "keyblind_cyclic_recovery_success", "scope")
        print(json.dumps({k: result[k] for k in summary_fields if k in result} | {"temporary_evidence_path": str(path)}, indent=2))
        return
    started = time.perf_counter()
    bodies, specs = original.load_body()
    specs = window_specs(specs, args.window_policy)
    matched = original.matched_plant(bodies, specs)
    for name, seq in matched["ciphertext"].items():
        assert flat_decode(seq, matched["initial_order"]) == matched["plaintext_positions"][name]
        two_gap_check(seq, matched["plaintext_positions"][name], 83)
        return_gap_check(seq, matched["plaintext_positions"][name], 83)
    train, train_specs, withheld = select_training(matched["ciphertext"], specs)
    eye_train, eye_specs, _ = select_training(bodies, specs)
    frozen = declared_codebook_plant(bodies, specs, "ascii32-upper-space")
    frozen_prefix = declared_codebook_plant(bodies, specs, "ascii32-upper-space", 8305102, True)
    for name, seq in frozen["ciphertext"].items():
        assert flat_decode(seq, frozen["initial_order"]) == frozen["plaintext_positions"][name]
        two_gap_check(seq, frozen["plaintext_positions"][name], 83)
        return_gap_check(seq, frozen["plaintext_positions"][name], 83)
    for name, seq in frozen_prefix["ciphertext"].items():
        assert flat_decode(seq, frozen_prefix["initial_order"]) == frozen_prefix["plaintext_positions"][name]
        two_gap_check(seq, frozen_prefix["plaintext_positions"][name], 83)
        return_gap_check(seq, frozen_prefix["plaintext_positions"][name], 83)
    frozen_train, frozen_specs, _ = select_training(frozen_prefix["ciphertext"], specs)
    result = {"status": "PURE BV ADJACENT-ROTATION FORMULATION AND EXACT TINY CALIBRATION; NO EYE KEY",
              "corpus_sha256": hashlib.sha256((ROOT / "data/derived/messages.json").read_bytes()).hexdigest(),
              "marker_policy": "Leading marker separate; body indices in constraints",
              "window_policy": args.window_policy,
              "all_registered_window_pairs": len(specs),
              "all_registered_paired_columns": sum(s["length"] for s in specs),
              "plaintext_comparison_policy": "Omit first column of every registered comparison; equal suffix actions permit different entry actions." if args.window_policy == "suffix" else "Archived full-window equal actions, including first column.",
              "registered_training_comparisons": train_specs,
              "two_gap_iff": "For i>=2, c[i]=c[i-2] iff p[i]=F(p[i-1]); F(0)=0, F(q)=N+1-q for 2<=q<N.",
              "return_gap_necessity": "After an emission put target z=1; at each non-target intermediate rank q, q!=z, u=(z-q)%N!=0, then z=0 if u=1 else u; at the next same-card emission p=z.",
              "initial_gauge": "All N shared initial coordinates distinct and canonical, X0[label0]=0, T0 free; initial cyclic frame is not the key's relative head.",
              "flat_update": "r=Y[c]; s=(r+1)%N; Ynext[c]=s; Ynext[x!=c]=If(Y[x]==s,r,Y[x]); Tnext=r",
              "arithmetic_checks": arithmetic_check(), "tiny_keyblind_exact_control": tiny_enumeration(window_policy=args.window_policy),
              "live_state_controls": live_state_controls(),
              "first_rank1_boundary_controls": first_rank1_controls(),
              "tiny_head_covered_exact_control": tiny_enumeration(True, args.window_policy),
              "matched83_materialized_flat_crosscheck": {"seed": matched["seed"], "all_body_events_checked": sum(map(len, bodies.values())),
                                                         "full_true_initial_key_supplied_for_simulation_only": True},
              "frozen_rank_prior_materialized_crosscheck": {"prior": "ascii32-upper-space", "declared_rank_set": frozen["codebook"],
                                                            "seed": frozen["seed"], "events_checked": sum(map(len, bodies.values())),
                                                            "policy": "Rank set fixed before generating ciphertext; not selected from the random-codebook plant or fitted to Eye."},
              "frozen_prefix_matched_materialized_crosscheck": {"prior": "ascii32-upper-space", "seed": frozen_prefix["seed"],
                                                                "events_checked": sum(map(len, bodies.values())),
                                                                "all_pairwise_literal_prefix_lengths_match": True,
                                                                "generation_policy": frozen_prefix["prefix_generation_policy"],
                                                                "first8_model_size": offline_model_size(frozen_train, frozen_specs) | {"codebook_booleans": 0}},
              "full_first8_model_size": offline_model_size(train, train_specs) | {"wholly_withheld_messages": withheld},
              "eye_first8_model_size_only": offline_model_size(eye_train, eye_specs),
              "execution_policy": "Default stdlib checks only, no solver or temp-result reads; optional Z3 timed evidence is outside this deterministic result.",
              "limits": ["Tiny exact recovery does not establish fullN83 solver tractability.",
                         "Rank1 is permitted at first events and in the codebook; no-repeat only forbids it after the first event.",
                         "Hidden positions remain unconstrained except model support/equalities; no true key or p is supplied.",
                         "A mechanism capacity candidate is not a language codebook or Eye solution.",
                         "Timed-out calibration never excludes Eye."]}
    (ROOT / "results/adjacent_rotation_bv.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8", newline="\n")
    print(json.dumps({"tiny_survivors": len(result["tiny_keyblind_exact_control"]["surviving_orders"]),
                      "tiny_full_key_recovered": result["tiny_keyblind_exact_control"]["full_unknown_key_recovered"],
                      "full_first8_model_size": result["full_first8_model_size"],
                      "elapsed_seconds": round(time.perf_counter()-started, 3)}, indent=2))


if __name__ == "__main__":
    main()
