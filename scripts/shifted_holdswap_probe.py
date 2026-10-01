"""Exact suffix-action reanalysis of conditional fixed-hold Eye windows.

The first cipher of an L-window is a predecessor anchor for only L-1 shared
plaintext actions. No isomorph alone establishes those shared actions.
"""
from __future__ import annotations

from collections import defaultdict, deque
from itertools import permutations
from pathlib import Path
import hashlib
import json
import math
import random

ROOT = Path(__file__).resolve().parents[1]
SIZE = 83


def signature(values):
    seen = {}
    return [seen.setdefault(value, len(seen)) for value in values]


def load():
    corpus = (ROOT / "data/derived/messages.json").read_bytes()
    seqs = {n: m["values"] for n, m in json.loads(corpus)["messages"].items()}
    registered = json.loads((ROOT / "results/nonlinear_feedback.json").read_text("utf-8"))["registered_contexts"]
    specs = []
    for family, windows in registered.items():
        first = windows[0]
        for other in windows[1:]:
            specs.append({"family": family, "reference": [first["message"], first["start"]],
                          "other": [other["message"], other["start"]], "length": len(first["values"])})
        for window in windows:
            assert seqs[window["message"]][window["start"]:window["start"]+len(window["values"])] == window["values"]
    assert len(specs) == 14
    return seqs, specs, hashlib.sha256(corpus).hexdigest()


def predecessor_audit(seqs, specs):
    records = []
    for index, spec in enumerate(specs):
        a, ai = spec["reference"]
        b, bi = spec["other"]
        length = spec["length"]
        left, right = seqs[a][ai-1:ai+length], seqs[b][bi-1:bi+length]
        assert len(left) == len(right) == length + 1
        assert signature(left[1:]) == signature(right[1:])
        conflicts = [[i, j] for i in range(length+1) for j in range(i+1, length+1)
                     if (left[i] == left[j]) != (right[i] == right[j])]
        assert all(i == 0 for i, _ in conflicts)
        records.append({"map_index": index, "spec": spec, "external_predecessor_cards": [left[0], right[0]],
                        "window_isomorph": True, "augmented_pattern_equal": not conflicts,
                        "augmented_zero_based_conflict_pairs": conflicts,
                        "conflicting_window_relative_columns": [j-1 for _, j in conflicts],
                        "predecessor_occurrences_in_reference_window": [j for j, c in enumerate(left[1:]) if c == left[0]],
                        "predecessor_occurrences_in_other_window": [j for j, c in enumerate(right[1:]) if c == right[0]]})
    assert [r["map_index"] for r in records if not r["augmented_pattern_equal"]] == [12, 13]
    return records


def suffix_pairs(specs, indexes):
    # Body time removes the visible marker; relative0 emits the anchor and its
    # action is not constrained. Only relative1..L-1 plaintext actions match.
    return [((a, ai+k-1), (b, bi+k-1)) for index in indexes for spec in [specs[index]]
            for a, ai in [spec["reference"]] for b, bi in [spec["other"]]
            for k in range(1, spec["length"])]


def holdout_overlap(specs, training):
    withheld = suffix_pairs(specs, [13])
    parent = {event: event for pair in training + withheld for event in pair}
    def find(event):
        while parent[event] != event:
            event = parent[event]
        return event
    for a, b in training:
        parent[find(a)] = find(b)
    implied = [column for column, (a, b) in enumerate(withheld, start=1) if find(a) == find(b)]
    return {"withheld_suffix_columns": 29, "training_implied_columns": implied,
            "new_withheld_columns": [column for column in range(1, 30) if column not in implied]}


def literal_frame(cipher, hold, size):
    deck, out = list(range(size)), []
    for card in cipher:
        selected = deck.index(card)
        out.append(selected)
        deck[selected], deck[hold] = deck[hold], deck[selected]
    return out


def literal_encode(plain, base, hold, initial):
    deck, out = list(initial), []
    for selected in plain:
        assert selected != hold
        out.append(deck[selected])
        deck[selected], deck[hold] = deck[hold], deck[selected]
        new = [None] * len(deck)
        for old, card in enumerate(deck):
            new[base[old]] = card
        deck = new
    return out


def post_action_trace(plain, base, hold, initial):
    """Independent action-first fixed-slot emission implementation."""
    deck, out = list(initial), [initial[hold]]
    for selected in plain:
        new = [None] * len(deck)
        for old, card in enumerate(deck):
            swapped = selected if old == hold else hold if old == selected else old
            new[base[swapped]] = card
        deck = new
        out.append(deck[hold])
    return out


def orbit_edges(hold, frames, pairs):
    edges = [[hold, hold, 1, -1]]
    for index, (left, right) in enumerate(pairs):
        if left[1] < right[1]:
            left, right = right, left
        a, b = frames[left[0]][left[1]], frames[right[0]][right[1]]
        edges.append([a, b, left[1]-right[1], index])
    return edges


def orbit_case(hold, sequences, pairs, size):
    if any(seq[0] == hold for seq in sequences.values()):
        return {"hold": hold, "status": "rejected", "certificate": {"kind": "forbidden_initial_hold"}}
    frames = {name: literal_frame(seq, hold, size) for name, seq in sequences.items()}
    edges = orbit_edges(hold, frames, pairs)
    adjacency = defaultdict(list)
    for index, (a, b, distance, _) in enumerate(edges):
        adjacency[a].append((b, distance, index))
        adjacency[b].append((a, -distance, index))
    seen, forced = set(), {}
    for start in range(size):
        if start in seen:
            continue
        potentials, todo, divisor = {start: 0}, deque([start]), 0
        while todo:
            a = todo.popleft()
            seen.add(a)
            for b, distance, _ in adjacency[a]:
                if b in potentials:
                    divisor = math.gcd(divisor, potentials[a]+distance-potentials[b])
                else:
                    potentials[b] = potentials[a]+distance
                    todo.append(b)
        occupied = {}
        for vertex in sorted(potentials):
            residue = potentials[vertex] % divisor if divisor else potentials[vertex]
            if residue in occupied:
                return {"hold": hold, "status": "rejected", "certificate": {
                    "kind": "forced_distinct_label_collision", "distinct_labels": [occupied[residue], vertex],
                    "integer_potentials": {str(k): v for k, v in sorted(potentials.items())},
                    "residual_gcd": divisor,
                    "original_edges": [edge for edge in edges if edge[0] in potentials]}}
            occupied[residue] = vertex
        for residue, vertex in occupied.items():
            successor = (residue+1) % divisor if divisor else residue+1
            if successor in occupied:
                forced[vertex] = occupied[successor]
    return {"hold": hold, "status": "necessary_orbit_conditions_pass_only",
            "forced_base_entries": {str(k): v for k, v in sorted(forced.items())}}


def verify_orbit_certificate(case, sequences, pairs, size):
    hold, cert = case["hold"], case["certificate"]
    if cert["kind"] == "forbidden_initial_hold":
        assert any(seq[0] == hold for seq in sequences.values())
        return
    # Verification reconstructs each literal ciphertext edge, checks a
    # connected zero-residual tree, then recomputes the cycle gcd.
    frames = {name: literal_frame(seq, hold, size) for name, seq in sequences.items()}
    originals = orbit_edges(hold, frames, pairs)
    potentials = {int(k): v for k, v in cert["integer_potentials"].items()}
    zero, residuals = defaultdict(set), []
    for edge in cert["original_edges"]:
        a, b, distance, pair_index = edge
        assert edge == originals[pair_index+1]
        residual = potentials[a]+distance-potentials[b]
        residuals.append(residual)
        if residual == 0:
            zero[a].add(b)
            zero[b].add(a)
    reached, todo = {min(potentials)}, [min(potentials)]
    while todo:
        for peer in zero[todo.pop()]:
            if peer not in reached:
                reached.add(peer)
                todo.append(peer)
    assert reached == set(potentials)
    divisor = math.gcd(*residuals)
    assert divisor == cert["residual_gcd"]
    a, b = cert["distinct_labels"]
    assert a != b and a in potentials and b in potentials
    assert (potentials[a]-potentials[b]) % divisor == 0 if divisor else potentials[a] == potentials[b]


def graph(sequences, pairs, size):
    cases = [orbit_case(hold, sequences, pairs, size) for hold in range(size)]
    verified = 0
    for case in cases:
        if case["status"] == "rejected":
            verify_orbit_certificate(case, sequences, pairs, size)
            verified += 1
    return {"cases": cases, "rejection_certificates_verified": verified,
            "all_holds_rejected": verified == size,
            "surviving_holds": [case["hold"] for case in cases if case["status"] != "rejected"]}


def planted_matched(body, specs, pairs):
    rng = random.Random(8305001)
    events = [(name, i) for name, seq in body.items() for i in range(len(seq))]
    parent = {event: event for event in events}
    def find(event):
        if parent[event] != event:
            parent[event] = find(parent[event])
        return parent[event]
    all_pairs = suffix_pairs(specs, range(14))
    for a, b in all_pairs:
        parent[find(a)] = find(b)
    classes = {event: find(event) for event in events}
    assigned = {classes[event]: rng.randrange(26) for event in events}
    # Exercise the exact correction: the late30 first plaintext actions differ.
    firsts = [classes[(name, time)] for name, time in [("east4", 67), ("west4", 70), ("east5", 68)]]
    assert len(set(firsts)) == 3
    for code, root in enumerate(firsts):
        assigned[root] = code
    labels = {name: [assigned[classes[(name, i)]] for i in range(len(seq))] for name, seq in body.items()}
    hold = rng.randrange(SIZE)
    nonhold = [p for p in range(SIZE) if p != hold]
    images = nonhold.copy()
    rng.shuffle(images)
    base = list(range(SIZE))
    for old, new in zip(nonhold, images):
        base[old] = new
    initial = list(range(SIZE))
    rng.shuffle(initial)
    codes = rng.sample(nonhold, 26)
    plain = {name: [codes[label] for label in seq] for name, seq in labels.items()}
    cipher = {name: literal_encode(seq, base, hold, initial) for name, seq in plain.items()}
    for name, seq in plain.items():
        assert cipher[name] == post_action_trace(seq, base, hold, initial)[1:]
    gauged = [None] * SIZE
    for old, new in enumerate(base):
        gauged[initial[old]] = initial[new]
    true_hold = initial[hold]
    frames = {name: literal_frame(seq, true_hold, SIZE) for name, seq in cipher.items()}
    for name, seq in plain.items():
        for i, selected in enumerate(seq):
            x = frames[name][i]
            for _ in range(i):
                x = gauged[x]
            assert x == initial[selected]
    result = graph(cipher, pairs, SIZE)
    assert true_hold in result["surviving_holds"]
    true_case = result["cases"][true_hold]
    assert all(gauged[int(old)] == new for old, new in true_case["forced_base_entries"].items())
    for spec in specs:
        a, ai = spec["reference"]
        b, bi = spec["other"]
        length = spec["length"]
        assert signature(cipher[a][ai-1:ai-1+length]) == signature(cipher[b][bi-1:bi-1+length])
        assert all(plain[a][ai-1+k] == plain[b][bi-1+k] for k in range(1, length))
    return {"seed": 8305001, "body_output_count": sum(map(len, body.values())),
            "plaintext_support": 26, "common_shuffled_reset": True, "arbitrary_fixed_hold_base": True,
            "all14_full_cipher_window_patterns_match": True,
            "late30_first_plaintext_actions_forced_distinct": [plain["east4"][67], plain["west4"][70], plain["east5"][68]],
            "all191_suffix_plaintext_equalities_verified": True,
            "true_gauged_hold": true_hold, "true_key_not_rejected": True,
            "true_forced_entries_verified": len(true_case["forced_base_entries"]),
            "inference_surviving_holds": result["surviving_holds"],
            "known_key_full_output_replay_count": sum(map(len, cipher.values())),
            "unknown_key_or_plaintext_recovery_claimed": False}


def invariant_controls():
    rng = random.Random(8305002)
    comparisons = 0
    for _ in range(12):
        size, hold = 5, rng.randrange(5)
        base = list(range(size))
        moving = [p for p in range(size) if p != hold]
        images = moving.copy()
        rng.shuffle(images)
        for old, new in zip(moving, images):
            base[old] = new
        word = [rng.choice(moving) for _ in range(8)]
        expected = signature(post_action_trace(word, base, hold, list(range(size))))
        for initial in permutations(range(size)):
            trace = post_action_trace(word, base, hold, initial)
            assert signature(trace) == expected
            assert trace[1:] == literal_encode(word, base, hold, initial)
            comparisons += 1
    example = None
    for _ in range(1000):
        size, hold = 7, rng.randrange(7)
        moving = [p for p in range(size) if p != hold]
        images = moving.copy()
        rng.shuffle(images)
        base = list(range(size))
        for old, new in zip(moving, images):
            base[old] = new
        initial_a, initial_b = rng.sample(range(size), size), rng.sample(range(size), size)
        first_a, first_b = rng.sample(moving, 2)
        suffix = [rng.choice(moving) for _ in range(12)]
        a = post_action_trace([first_a]+suffix, base, hold, initial_a)
        b = post_action_trace([first_b]+suffix, base, hold, initial_b)
        assert signature(a[1:]) == signature(b[1:])
        if signature(a) != signature(b):
            example = {"size": size, "hold": hold, "base": base,
                       "first_plaintext_actions": [first_a, first_b], "common_suffix": suffix,
                       "initial_decks": [initial_a, initial_b], "augmented_cipher_traces": [a, b],
                       "full_window_patterns_equal": True, "external_predecessor_patterns_differ": True}
            break
    assert example is not None
    return {"seed": 8305002, "all120_entry_decks_per_word": True,
            "actual_action_first_fixed_slot_trace_comparisons": comparisons,
            "different_first_action_same_suffix_counterexample": example}


def main():
    seqs, specs, corpus_hash = load()
    body = {name: seq[1:] for name, seq in seqs.items()}
    pairs = suffix_pairs(specs, range(13))
    assert len(pairs) == 162
    eye = graph(body, pairs, SIZE)
    assert eye["all_holds_rejected"]
    result = {"status": "CONDITIONAL SUFFIX-ACTION FIXED-HOLD CERTIFICATES; no plaintext or decoder",
              "corpus_sha256": corpus_hash, "marker_policy": "separate; forward bodies",
              "body_output_count": sum(map(len, body.values())),
              "transition": "emit D[p]; swap D[p],D[h]; move every old position q to B[q]; B[h]=h, p!=h",
              "equivalent_GAK_timing": "apply A_p=B composed with swap(p,h), then emit fixed slot h",
              "conditional_assumption": "Each registered L-window shares only plaintext action columns1..L-1; column0 emits their predecessor anchor.",
              "registered_specs": specs, "all14_predecessor_pattern_audit": predecessor_audit(seqs, specs),
              "training_map_indexes": list(range(13)), "withheld_map_indexes": [13],
              "training_suffix_plaintext_equality_count": len(pairs),
              "withheld_suffix_plaintext_equality_count": 29,
              "withheld_overlap": holdout_overlap(specs, pairs),
              "training_suffix_equalities_body_times": pairs,
              "invariant_controls": invariant_controls(),
              "actual_nine_message_suffix_action_positive": planted_matched(body, specs, pairs),
              "eye_common_reset_orbit_graph": eye,
              "scope_limits": ["Cipher isomorphs do not by themselves establish equal suffix plaintext actions.",
                               "Identity initial deck is a gauge only for one common reset; all holds and all code positions remain free.",
                               "The old independent-reset two-event proof uses omitted column0 and does not follow from this suffix assumption.",
                               "No alphabet-size bound is used; no broad GAK, independent-reset or plaintext exclusion is claimed."]}
    output = ROOT / "results/shifted_holdswap_probe.json"
    output.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"augmented_conflict_map_indexes": [12, 13], "suffix_equalities": len(pairs),
                      "all83_common_reset_holds_rejected": eye["all_holds_rejected"],
                      "positive": result["actual_nine_message_suffix_action_positive"]}), flush=True)


if __name__ == "__main__":
    main()
