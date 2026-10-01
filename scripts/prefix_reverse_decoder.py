"""A frozen prefix reversal / left-one cipher, actual recovery and bounds.

Default: deterministic stdlib certificates and reversible controls.
Optional: hidden-key QF_BV calibration; timings stay in task temp files.
"""
from __future__ import annotations

import argparse
from itertools import permutations, product
import hashlib
import json
from pathlib import Path
import random
import sys
import tempfile
import time

import adjacent_rotation_bv as registry

ROOT = Path(__file__).resolve().parents[1]
FROZEN_RANKS = {5: [0, 1, 3], 11: [0, 2, 4, 7], 83: [0]+list(range(33, 59))}


def transition(deck, rank):
    current = list(reversed(deck[:rank+1]))+deck[rank+1:]
    return current[1:]+current[:1]


def encode(positions, initial):
    deck, cipher = list(initial), []
    for rank in positions:
        assert 0 <= rank < len(deck)
        cipher.append(deck[rank])
        deck = transition(deck, rank)
    return cipher


def decode(cipher, initial):
    deck, plain = list(initial), []
    for card in cipher:
        rank = deck.index(card)
        plain.append(rank)
        deck = transition(deck, rank)
    return plain


def positions_decode(cipher, initial):
    n = len(initial)
    positions = [initial.index(c) for c in range(n)]
    plain = []
    for card in cipher:
        rank = positions[card]
        plain.append(rank)
        positions = [(n-1 if u == 0 else u-1) for slot in positions
                     for u in [rank-slot if slot <= rank else slot]]
        assert sorted(positions) == list(range(n))
    return plain


def future_live_decode(cipher, initial):
    n = len(initial)
    nodes, paths = registry.make_trie(cipher)
    initial_y = [initial.index(c) for c in range(n)]
    states = [{c: initial_y[c] for c in nodes[0]["live"]}]
    ranks = [None]
    for node in nodes[1:]:
        previous = states[node["parent"]]
        rank = previous[node["card"]]
        ranks.append(rank)
        states.append({c: n-1 if u == 0 else u-1 for c in node["live"]
                       for u in [rank-previous[c] if previous[c] <= rank else previous[c]]})
    return {name: [ranks[node] for node in path] for name, path in paths.items()}


def pattern(seq):
    labels = {}
    return [labels.setdefault(c, len(labels)) for c in seq]


def repeat_pairs(seq):
    previous, pairs = {}, []
    for event, card in enumerate(seq):
        if card in previous:
            pairs.append((previous[card], event, card))
        previous[card] = event
    return pairs


def short_rank_checks(cipher, positions, n):
    two, three = 0, 0
    for i in range(2, len(cipher)):
        if positions[i-1] != n-1:
            assert (cipher[i] == cipher[i-2]) == (positions[i] == n-2)
            two += 1
        if i >= 3 and positions[i-2] != n-1 and positions[i-1] != n-1 and cipher[i-1] != cipher[i-3]:
            assert (cipher[i] == cipher[i-3]) == (positions[i] == n-3)
            three += 1
    return two, three


def model_specs(full_specs, omitted=2):
    assert omitted in (1, 2)
    return [{**s, "reference": [s["reference"][0], s["reference"][1]+omitted],
             "other": [s["other"][0], s["other"][1]+omitted], "length": s["length"]-omitted}
            for s in full_specs if s["length"] > omitted]


def make_plant(n, seed, lengths, specs, source_prefix=None):
    rng = random.Random(seed)
    initial = list(range(n))
    rng.shuffle(initial)
    ranks = FROZEN_RANKS[n]
    parent = {(name, event): (name, event) for name, length in lengths.items() for event in range(length)}
    def find(event):
        if parent[event] != event:
            parent[event] = find(parent[event])
        return parent[event]
    for spec in specs:
        (a, ai), (b, bi) = spec["reference"], spec["other"]
        for k in range(spec["length"]):
            parent[find((a, ai+k))] = find((b, bi+k))
    occurrences, source_nodes = {}, []
    if source_prefix:
        source_nodes, paths = registry.make_trie(source_prefix)
        for name, path in paths.items():
            for event, node in enumerate(path):
                occurrences.setdefault(node, []).append((name, event))
        for events in occurrences.values():
            for event in events[1:]:
                parent[find(events[0])] = find(event)
    classes = {event: find(event) for event in parent}
    assigned = {event: rng.choice(ranks) for event in dict.fromkeys(classes.values())}
    for node in source_nodes:
        branches = [classes[occurrences[child][0]] for child in node["children"].values()]
        if len(branches) > 1:
            assert len(set(branches)) == len(branches)
            assigned.update(zip(branches, rng.sample(ranks, len(branches))))
    plain = {name: [assigned[classes[(name, event)]] for event in range(length)] for name, length in lengths.items()}
    cipher = {name: encode(seq, initial) for name, seq in plain.items()}
    for name in plain:
        assert decode(cipher[name], initial) == positions_decode(cipher[name], initial) == plain[name]
    assert all(a != b for seq in cipher.values() for a, b in zip(seq, seq[1:]))
    assert all(plain[a][ai:ai+s["length"]] == plain[b][bi:bi+s["length"]]
               for s in specs for (a, ai), (b, bi) in [(s["reference"], s["other"])])
    if source_prefix:
        for a in source_prefix:
            for b in source_prefix:
                old = next((i for i, (x, y) in enumerate(zip(source_prefix[a], source_prefix[b])) if x != y), min(len(source_prefix[a]), len(source_prefix[b])))
                new = next((i for i, (x, y) in enumerate(zip(cipher[a], cipher[b])) if x != y), min(len(cipher[a]), len(cipher[b])))
                assert old == new
    return {"size": n, "seed": seed, "frozen_rank_set": ranks, "initial_order": initial,
            "plaintext_positions": plain, "ciphertext": cipher, "specs": specs,
            "prefix_trie_matched": bool(source_prefix)}


def load_case(case, omitted=2):
    if case in ("tiny", "small"):
        n = 5 if case == "tiny" else 11
        lengths = {"train_a": 18 if n == 5 else 34, "train_b": 21 if n == 5 else 39,
                   "train_c": 20 if n == 5 else 37, "train_d": 19 if n == 5 else 36,
                   "withheld": 17 if n == 5 else 31}
        full = [{"family": "word8", "reference": ["train_a", 3], "other": ["train_b", 5], "length": 8},
                {"family": "word4", "reference": ["train_a", 10], "other": ["train_b", 14], "length": 4},
                {"family": "extra6", "reference": ["train_a", 11], "other": ["train_c", 8], "length": 6},
                {"family": "extra5", "reference": ["train_a", 13], "other": ["train_d", 6], "length": 5},
                {"family": "held_word7", "reference": ["train_a", 5], "other": ["withheld", 7], "length": 7}]
        return make_plant(n, 8311000+n, lengths, model_specs(full, omitted)) | {"entry_actions_omitted": omitted}
    bodies, full = registry.original.load_body()
    specs = model_specs(full, omitted)
    if case == "eye":
        return {"size": 83, "ciphertext": bodies, "specs": specs, "frozen_rank_set": FROZEN_RANKS[83],
                "entry_actions_omitted": omitted}
    return make_plant(83, 8311083, {name: len(seq) for name, seq in bodies.items()}, specs, bodies) | {"entry_actions_omitted": omitted}


def satisfies(plain, specs, ranks, n):
    return (all(p in ranks for seq in plain.values() for p in seq) and
            all(n-1 not in seq[1:] for seq in plain.values()) and
            all(plain[a][ai:ai+s["length"]] == plain[b][bi:bi+s["length"]]
                for s in specs for (a, ai), (b, bi) in [(s["reference"], s["other"])]))


def reversible_controls():
    rng = random.Random(8311201)
    rows = []
    for n in (5, 11, 83):
        events, boundary, return_checks, lag_two, lag_three = 0, 0, 0, 0, 0
        for serial in range(30):
            initial = list(range(n))
            rng.shuffle(initial)
            common = [rng.randrange(n) for _ in range(9)]
            if serial == 0:
                common[0] = n-1
            cipher, true = {}, {}
            for name in ("a", "b", "c"):
                positions = common+[rng.randrange(n) for _ in range(40)]
                true[name] = positions
                cipher[name] = encode(positions, initial)
                deck = list(initial)
                for i, p in enumerate(positions):
                    previous_card = cipher[name][i-1] if i else None
                    deck = transition(deck, p)
                    assert deck[-1] == cipher[name][i]
                    if i:
                        assert (cipher[name][i] == previous_card) == (p == n-1)
                        if p != n-1:
                            assert deck[-2] == previous_card
                    boundary += i == 0 and p == n-1
                assert decode(cipher[name], initial) == positions_decode(cipher[name], initial) == positions
                return_checks += len(repeat_pairs(cipher[name]))
                checked_two, checked_three = short_rank_checks(cipher[name], positions, n)
                lag_two += checked_two
                lag_three += checked_three
                events += len(positions)
            assert future_live_decode(cipher, initial) == true
        rows.append({"size": n, "random_keys": 30, "events": events, "first_rank_last_instances": boundary,
                     "consecutive_returns_checked": return_checks, "last_and_previous_slot_proof_replayed": True,
                     "exact_lag2_rank_checks": lag_two, "conditional_lag3_rank_checks": lag_three,
                     "literal_inverse_position_future_live_replays_agree": True})
    return rows


def bound_controls():
    checked, returns, extremal = 0, 0, 0
    for n in range(3, 8):
        initial = list(range(n-1, -1, -1))
        for maximum in range(n-1):
            for word in product(range(maximum+1), repeat=5):
                cipher = encode(word, initial)
                pairs = repeat_pairs(cipher)
                assert all(end-start >= n-maximum for start, end, _ in pairs)
                checked += 1
                returns += len(pairs)
            gap = n-maximum
            cipher = encode([maximum]*(gap+1), initial)
            assert cipher[0] == cipher[gap] and all(c != cipher[0] for c in cipher[1:gap])
            extremal += 1
    # A longer nontrivial true 83-card deck checks the actual frozen prior.
    rng = random.Random(8311301)
    initial = list(range(83))
    rng.shuffle(initial)
    word = [rng.choice(FROZEN_RANKS[83]) for _ in range(700)]
    cipher = encode(word, initial)
    actual = repeat_pairs(cipher)
    assert all(end-start >= 25 for start, end, _ in actual)
    assert positions_decode(cipher, initial) == word
    return {"exhaustive_sizes": list(range(3, 8)), "exhaustive_rank_words_length5": checked,
            "consecutive_returns_checked": returns, "attained_minimum_gap_controls": extremal,
            "random83_events": len(word), "random83_consecutive_returns": len(actual),
            "frozen83_minimum_gap": 25, "all_bounds_pass": True}


def anchor_controls():
    rng = random.Random(8311401)
    passed, external_fail = 0, 0
    for _ in range(100):
        n = 11
        keys = [rng.sample(range(n), n) for _ in range(2)]
        prior = [rng.randrange(n-1), rng.randrange(n-1)]
        common = [rng.randrange(n-1) for _ in range(16)]
        outputs = [encode([prior[0], 0, 2]+common, keys[0]),
                   encode([prior[1], 3, n-2]+common, keys[1])]
        assert pattern(outputs[0][1:]) == pattern(outputs[1][1:])
        assert pattern(outputs[0]) != pattern(outputs[1])
        passed += 1
        external_fail += 1
    return {"independent_entry_deck_controls": passed, "different_first_two_actions": True,
            "whole_window_two_anchor_patterns_match": passed,
            "external_predecessor_patterns_can_differ": external_fail,
            "scope": "Only finalL-2 action codes are equal. These true controls forbid importing the external predecessor into the necessary whole-window mapping."}


def entry_ambiguity_controls():
    rng = random.Random(8311601)
    rows = []
    for n in (11, 83):
        codes = FROZEN_RANKS[n]
        post_two = rng.sample(range(2, n), n-2)+[0, 1]
        tail = [rng.choice(codes) for _ in range(30)]
        expected = [0, 1]+encode(tail, post_two)
        def invert(deck, rank):
            right = deck[-1:]+deck[:-1]
            return list(reversed(right[:rank+1]))+right[rank+1:]
        keys = set()
        for first in codes:
            for second in codes:
                initial = invert(invert(post_two, second), first)
                assert encode([first, second]+tail, initial) == expected
                assert decode(expected, initial) == positions_decode(expected, initial) == [first, second]+tail
                keys.add(tuple(initial))
        assert len(keys) == len(codes)**2
        rows.append({"size": n, "frozen_rank_set": codes, "distinct_initial_keys": len(keys),
                     "same_post_two_output_deck": True, "same_complete_ciphertext": True,
                     "same_tail_ranks": True, "tail_events_checked_per_key": len(tail),
                     "all_first_two_rank_choices_verified": True,
                     "scope": "Constructive entry-key ambiguity given a compatible post-prefix state; no universal coordinate gauge and no compatible Eye state asserted."})
    return rows


def tiny_keyblind():
    fixture = load_case("tiny")
    cipher, specs, withheld = registry.select_training(fixture["ciphertext"], fixture["specs"])
    survivors = []
    for initial in permutations(range(5)):
        plain = {name: decode(seq, initial) for name, seq in cipher.items()}
        if satisfies(plain, specs, fixture["frozen_rank_set"], 5):
            survivors.append(list(initial))
    assert fixture["initial_order"] in survivors
    exact = all(decode(fixture["ciphertext"][name], key) == fixture["plaintext_positions"][name]
                for key in survivors for name in withheld)
    return {"size": 5, "seed": fixture["seed"], "frozen_rank_set": fixture["frozen_rank_set"],
            "all_initial_permutations_checked": 120, "surviving_keys": survivors,
            "true_initial_key": fixture["initial_order"], "true_key_survives": True,
            "all_survivors_predict_wholly_withheld_ranks_exactly": exact,
            "whole_withheld_events": len(fixture["ciphertext"][withheld[0]]),
            "known_plaintext_positions_supplied": False, "initial_order_supplied": False,
            "scope": "Exhaustive key-blind finite enumeration at N5; all survivors need not predict the withheld stream."}


def eye_certificate():
    bodies, full = registry.original.load_body()
    maximum, size = max(FROZEN_RANKS[83]), 83
    gap2 = next({"message": name, "earlier_body_index": i-2, "later_body_index": i,
                 "card": seq[i], "intervening_ciphertext": [seq[i-1]], "observed_gap": 2}
                for name, seq in bodies.items() for i in range(2, len(seq)) if seq[i] == seq[i-2])
    gap3 = next({"message": name, "earlier_body_index": start, "later_body_index": end,
                 "card": card, "intervening_ciphertext": seq[start+1:end], "observed_gap": 3}
                for name, seq in bodies.items() for start, end, card in repeat_pairs(seq) if end-start == 3)
    forced = {81: [], 80: []}
    for name, seq in bodies.items():
        assert all(a != b for a, b in zip(seq, seq[1:]))
        for start, end, _ in repeat_pairs(seq):
            if end-start in (2, 3):
                forced[83-(end-start)].append([name, end])
    return {"status": "EXACT FROZEN ASCII32 RANK-PRIOR EXCLUSION; NO WORD-WINDOW ASSUMPTIONS",
            "size": size, "frozen_rank_set": FROZEN_RANKS[83], "maximum_allowed_rank": maximum,
            "minimum_consecutive_return_gap": size-maximum, "short_return_witness": gap2,
            "gap2_witness_forces_generic_rank81": gap2,
            "gap3_witness_forces_generic_rank80": gap3,
            "generic_forced_position_codes": forced,
            "exact_local_constraints": "For i>=2,p[i]=N-2 iffct[i]=ct[i-2]. For i>=3 withct[i-1]!=ct[i-3],p[i]=N-3 iffct[i]=ct[i-3]. Corpus no-immediate-repeat is required.",
            "generic_rule_scope": "This alphabet-bound certificate does not exclude a broader unknown rank alphabet. A separate prefix_history_probe certificate excludes the registered177-action equality hypothesis independently of the alphabet.",
            "reset_scope": "Independent initial deck permutations and resets between messages are permitted.",
            "proof": "After emission target slot isN-1. While targetslot>M every allowed reversal leaves it untouched and left1 decrements it. At next same-card emission aftergapd, d<N-M would require rankN-d>M."}


def calibrate(fixture, backend, timeout_ms, encoding, solver_path, export_path=None, build_only=False, known_key=False):
    sys.path.insert(0, solver_path or str(Path(tempfile.gettempdir()) / "noita_holdswap_z3"))
    import z3
    assert hasattr(z3, "Solver"), "Existing isolated Z3 unavailable"
    started = time.perf_counter()
    n, bits = fixture["size"], fixture["size"].bit_length()
    cipher, specs, withheld = registry.select_training(fixture["ciphertext"], fixture["specs"])
    solver = z3.SolverFor("QF_BV")
    solver.set(timeout=timeout_ms, random_seed=8311001)
    val = lambda x: z3.BitVecVal(x, bits)
    if known_key:
        initial = [val(fixture["initial_order"].index(c)) for c in range(n)]
    else:
        initial = [z3.BitVec(f"X0_{c}", bits) for c in range(n)]
        solver.add(*(z3.ULT(x, val(n)) for x in initial), z3.Distinct(*initial))
    nodes, paths = registry.make_trie(cipher)
    states = [{c: initial[c] for c in nodes[0]["live"]}]
    ranks, fresh, entries = [None], 0, 0
    for node_id, node in enumerate(nodes[1:], 1):
        previous = states[node["parent"]]
        rank = previous[node["card"]]
        ranks.append(rank)
        solver.add(z3.Or(*(rank == val(p) for p in fixture["frozen_rank_set"])))
        if node["parent"]:
            solver.add(rank != val(n-1))
        expressions = {}
        for card in sorted(node["live"]):
            slot = previous[card]
            reversed_slot = z3.If(z3.ULE(slot, rank), rank-slot, slot)
            expressions[card] = z3.If(reversed_slot == val(0), val(n-1), reversed_slot-val(1))
        entries += len(expressions)
        if known_key:
            following = {card: z3.simplify(expr) for card, expr in expressions.items()}
        elif encoding == "fresh":
            following = {card: z3.BitVec(f"Y_node{node_id}_{card}", bits) for card in expressions}
            solver.add(*(following[card] == expressions[card] for card in expressions))
            fresh += len(following)
        else:
            following = expressions
        states.append(following)
    stream_ranks = {name: [ranks[node] for node in path] for name, path in paths.items()}
    for spec in specs:
        (a, ai), (b, bi) = spec["reference"], spec["other"]
        solver.add(*(stream_ranks[a][ai+k] == stream_ranks[b][bi+k] for k in range(spec["length"])))
    metadata = {"size": n, "training_events": sum(map(len, cipher.values())), "training_messages": list(cipher),
                "wholly_withheld_messages": withheld, "paired_columns": sum(s["length"] for s in specs),
                "comparison_pairs": len(specs), "prefix_edges": len(nodes)-1, "future_live_entries": entries,
                "fresh_position_variables": fresh, "initial_position_variables": 0 if known_key else n,
                "pointer_variables": 0, "array_variables": 0, "gauge_constraints": 0}
    print(json.dumps({"phase": "built", "model": metadata}), flush=True)
    formula = solver.to_smt2()
    if export_path:
        Path(export_path).write_text(formula, encoding="utf-8", newline="\n")
    build_seconds = time.perf_counter()-started
    values, version, reason = None, z3.get_version_string(), None
    if build_only:
        outcome = "not_run"
    elif backend == "z3":
        status = solver.check()
        outcome = str(status)
        if status == z3.sat:
            model = solver.model()
            values = [model.eval(x).as_long() for x in initial]
        elif status == z3.unknown:
            reason = solver.reason_unknown()
    else:
        assert not known_key, "Known-key cvc5 diagnostic can use Z3 instead"
        sys.path.insert(0, str(Path(tempfile.gettempdir()) / "noita_cvc5_backend"))
        import cvc5
        engine = cvc5.Solver()
        for name, value in {"produce-models": "true", "tlimit-per": str(timeout_ms), "incremental": "false", "bitblast": "eager"}.items():
            engine.setOption(name, value)
        engine.setLogic("QF_BV")
        parser = cvc5.InputParser(engine)
        parser.setStringInput(cvc5.InputLanguage.SMT_LIB_2_6, formula, "prefix_reverse")
        manager = parser.getSymbolManager()
        while True:
            command = parser.nextCommand()
            if command.isNull():
                break
            if command.getCommandName() != "check-sat":
                response = command.invoke(engine, manager)
                assert not response.strip(), response
        status = engine.checkSat()
        outcome, version = str(status), cvc5.__version__
        if status.isSat():
            terms = {term.getSymbol(): term for term in manager.getDeclaredTerms()}
            values = [int(engine.getValue(terms[f"X0_{c}"]).getBitVectorValue(10)) for c in range(n)]
        elif status.isUnknown():
            reason = str(status.getUnknownExplanation())
    result = {"outcome": outcome, "reason": reason, "backend": backend, "backend_version": version,
              "timeout_ms": timeout_ms, "build_seconds": round(build_seconds, 3),
              "elapsed_seconds": round(time.perf_counter()-started, 3), "model": metadata,
              "fixture_seed": fixture["seed"], "frozen_rank_set": fixture["frozen_rank_set"],
              "entry_actions_omitted": fixture["entry_actions_omitted"], "encoding": encoding,
              "initial_order_supplied": known_key, "numeric_plaintext_positions_supplied": False,
              "formula_sha256": hashlib.sha256(formula.encode()).hexdigest(),
              "scope": "Timed-out recovery is unknown. Frozen ASCII83 is independently excluded by exact repeat bounds, not by solver outcomes."}
    if values is not None:
        assert sorted(values) == list(range(n))
        key = [None]*n
        for card, slot in enumerate(values):
            key[slot] = card
        decoded = {name: decode(seq, key) for name, seq in cipher.items()}
        assert satisfies(decoded, specs, fixture["frozen_rank_set"], n)
        assert future_live_decode(cipher, key) == decoded
        assert all(positions_decode(cipher[name], key) == seq and encode(seq, key) == cipher[name] for name, seq in decoded.items())
        predictions = {name: decode(fixture["ciphertext"][name], key) for name in withheld}
        result.update(initial_order_candidate=key, initial_positions=values, training_positions=decoded,
                      withheld_predicted_positions=predictions, all_training_replay_checks_passed=True,
                      matches_true_initial_order=key == fixture["initial_order"],
                      all_wholly_withheld_ranks_exact=all(predictions[name] == fixture["plaintext_positions"][name] for name in withheld))
        result["proper_blind_recovery"] = not known_key and result["matches_true_initial_order"] and result["all_wholly_withheld_ranks_exact"]
    return result


def replay_saved_solver(record):
    assert record["outcome"] == "sat"
    n = record["model"]["size"]
    fixture = load_case({5: "tiny", 11: "small", 83: "plant"}[n], record["entry_actions_omitted"])
    assert fixture["seed"] == record["fixture_seed"]
    assert fixture["frozen_rank_set"] == record["frozen_rank_set"]
    key = record["initial_order_candidate"]
    assert sorted(key) == list(range(n))
    assert record["initial_positions"] == [key.index(c) for c in range(n)]
    cipher, specs, withheld = registry.select_training(fixture["ciphertext"], fixture["specs"])
    decoded = {name: decode(seq, key) for name, seq in cipher.items()}
    assert decoded == record["training_positions"]
    assert satisfies(decoded, specs, fixture["frozen_rank_set"], n)
    assert future_live_decode(cipher, key) == decoded
    assert all(positions_decode(cipher[name], key) == seq and encode(seq, key) == cipher[name] for name, seq in decoded.items())
    predictions = {name: decode(fixture["ciphertext"][name], key) for name in withheld}
    assert predictions == record["withheld_predicted_positions"]
    exact_key = key == fixture["initial_order"]
    exact_held = all(predictions[name] == fixture["plaintext_positions"][name] for name in withheld)
    assert exact_key == record["matches_true_initial_order"]
    assert exact_held == record["all_wholly_withheld_ranks_exact"]
    return {"size": n, "training_events_replayed": sum(map(len, cipher.values())),
            "wholly_withheld_events_replayed": sum(len(fixture["ciphertext"][name]) for name in withheld),
            "exact_key": exact_key, "exact_wholly_withheld_ranks": exact_held,
            "initial_order_supplied": record["initial_order_supplied"],
            "numeric_plaintext_positions_supplied": record["numeric_plaintext_positions_supplied"],
            "solver_dependency_needed": False}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--solver-case", choices=("tiny", "small", "plant"))
    parser.add_argument("--backend", choices=("z3", "cvc5"), default="cvc5")
    parser.add_argument("--timeout-ms", type=int, default=30000)
    parser.add_argument("--encoding", choices=("fresh", "dag"), default="fresh")
    parser.add_argument("--entry-actions-omitted", type=int, choices=(1, 2), default=2)
    parser.add_argument("--solver-path")
    parser.add_argument("--known-key", action="store_true")
    parser.add_argument("--export-smt2")
    parser.add_argument("--build-only", action="store_true")
    parser.add_argument("--replay-solver", type=Path)
    args = parser.parse_args()
    if args.replay_solver:
        saved = json.loads(args.replay_solver.read_text(encoding="utf-8"))
        records = saved.get("attempts", [saved])
        checked = [replay_saved_solver(row.get("original_record", row)) for row in records
                   if row.get("original_record", row)["outcome"] == "sat"]
        assert checked
        print(json.dumps({"sat_models_replayed": checked}, indent=2))
        return
    if args.solver_case:
        fixture = load_case(args.solver_case, args.entry_actions_omitted)
        result = calibrate(fixture, args.backend, args.timeout_ms, args.encoding, args.solver_path,
                           args.export_smt2, args.build_only, args.known_key)
        folder = Path(tempfile.gettempdir()) / "noita_prefix_reverse"
        folder.mkdir(exist_ok=True)
        path = folder/f"{args.solver_case}_{args.backend}_{args.encoding}_omit{args.entry_actions_omitted}_{args.timeout_ms}_known{args.known_key}_buildonly{args.build_only}.json"
        path.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8", newline="\n")
        print(json.dumps({key: result[key] for key in ("outcome", "reason", "backend", "timeout_ms", "elapsed_seconds", "model", "proper_blind_recovery", "matches_true_initial_order", "all_wholly_withheld_ranks_exact") if key in result} | {"temporary_evidence_path": str(path)}, indent=2))
        return
    started = time.perf_counter()
    plant = load_case("plant")
    for name, seq in plant["ciphertext"].items():
        assert decode(seq, plant["initial_order"]) == positions_decode(seq, plant["initial_order"]) == plant["plaintext_positions"][name]
    assert future_live_decode(plant["ciphertext"], plant["initial_order"]) == plant["plaintext_positions"]
    result = {"status": "FROZEN ASCII32 RULE UNCONDITIONALLY EXCLUDED; GENERAL RULE CONDITIONALLY EXCLUDED IN SEPARATE PREFIX_HISTORY CERTIFICATE",
              "rule": "Emitselectedcard atp; reverse0..p; cyclicleftrotate1", "authored_eye_cipher_attribution": False,
              "corpus_sha256": hashlib.sha256((ROOT/"data/derived/messages.json").read_bytes()).hexdigest(),
              "marker_policy": "Leading marker separate; zero-based body indices",
              "initial_key": "One full physical position permutation; origin0 is fixed; no cyclic/card0 gauge and no pointer",
              "position_update": "u=p-Y[x] ifY[x]<=p elseY[x]; Ynext[x]=N-1 ifu0 elseu-1; p=Y[emittedlabel]",
              "reversible_controls": reversible_controls(), "maximum_rank_bound_controls": bound_controls(),
              "two_anchor_different_entry_controls": anchor_controls(), "tiny_exact_keyblind_control": tiny_keyblind(),
              "common_prefix_entry_key_ambiguity_controls": entry_ambiguity_controls(),
              "frozen83_matched_graph_materialized_control": {"seed": plant["seed"], "events": sum(map(len, plant["ciphertext"].values())),
                                                            "rank_set_fixed_before_generation": plant["frozen_rank_set"],
                                                            "actual_ciphertext_prefix_topology_matched": True,
                                                            "entry_actions_omitted": 2, "conditional_comparison_pairs": len(plant["specs"]),
                                                            "conditional_paired_action_columns": sum(s["length"] for s in plant["specs"]),
                                                            "scope": "Matches action class graph and pairwise prefix lengths; does not preserve Eye within-stream repeat patterns."},
              "eye_repeat_certificate": eye_certificate(),
              "separate_conditional_certificate": {"script": "scripts/prefix_history_probe.py", "result": "results/prefix_history_probe.json", "note": "notes/PREFIX_HISTORY.md",
                                                     "scope": "Assumes registered equal plaintext ranks only after omitting firsttwo entryactions (177columns); independent initial/reset decks and no alphabet prior."},
              "default_execution": "Stdlib only; no solver, no timing result reads; optionaltelemetry saved in temp.",
              "limits": ["Frozen ASCII32 rankprior excluded independently of motifs, initialkey, or plaintext interpretation.",
                         "Generic unknownrankalphabet must contain81 dueobservedgap2; consecutivegap3requires80.",
                         "Two omitted entryactions permitsdifferent firsttwo; full originalctwindow is the necessary two-anchor mapping.",
                         "No Eye SMT search. Tiny positive does not imply83hiddenkey tractability."]}
    path = ROOT/"results/prefix_reverse_decoder.json"
    path.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8", newline="\n")
    print(json.dumps({"certificate": result["eye_repeat_certificate"]["status"],
                      "gap2_witness": result["eye_repeat_certificate"]["gap2_witness_forces_generic_rank81"],
                      "tiny_survivors": len(result["tiny_exact_keyblind_control"]["surviving_keys"]),
                      "elapsed_seconds": round(time.perf_counter()-started, 3)}, indent=2))


if __name__ == "__main__":
    main()
