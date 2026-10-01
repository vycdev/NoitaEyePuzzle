"""Exact conditional fixed-hold probes for three frozen marker/reset rules.

The registered windows constrain only their final L-1 plaintext actions.
All keys and code positions remain free; a passing orbit graph is partial.
"""
from __future__ import annotations

from collections import defaultdict, deque
import hashlib
import json
import math
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]
SIZE = 83
POLICIES = ("marker-in-cipher", "separate-phase-plus-marker", "separate-phase-minus-marker")


def load():
    raw = (ROOT / "data/derived/messages.json").read_bytes()
    sequences = {n: m["values"] for n, m in json.loads(raw)["messages"].items()}
    contexts = json.loads((ROOT / "results/nonlinear_feedback.json").read_text("utf-8"))["registered_contexts"]
    specs = []
    for family, windows in contexts.items():
        first = windows[0]
        for other in windows[1:]:
            specs.append({"family": family, "reference": [first["message"], first["start"]],
                          "other": [other["message"], other["start"]], "length": len(first["values"])})
        for window in windows:
            assert sequences[window["message"]][window["start"]:window["start"]+len(window["values"])] == window["values"]
    assert len(specs) == 14
    return sequences, specs, hashlib.sha256(raw).hexdigest()


def policy_inputs(raw, specs, policy, indexes):
    include_marker = policy == "marker-in-cipher"
    assert policy in POLICIES
    sequences = {name: list(seq if include_marker else seq[1:]) for name, seq in raw.items()}
    phases = {name: 0 if include_marker else (1 if policy == POLICIES[1] else -1)*seq[0]
              for name, seq in raw.items()}
    pairs = [((a, ai+k-int(not include_marker)), (b, bi+k-int(not include_marker)))
             for index in indexes for spec in [specs[index]]
             for a, ai in [spec["reference"]] for b, bi in [spec["other"]]
             for k in range(1, spec["length"])]
    return sequences, phases, pairs


def frame(cipher, hold, size):
    # Absolute inverse slots, independent of the physical B and reset phase.
    positions, slots, out = list(range(size)), list(range(size)), []
    for card in cipher:
        selected = positions[card]
        out.append(selected)
        previous_hold_card = slots[hold]
        slots[selected], slots[hold] = previous_hold_card, card
        positions[previous_hold_card], positions[card] = selected, hold
    return out


def signed_edges(hold, frames, pairs, phases):
    edges = [[hold, hold, 1, -1]]
    for index, ((a, t), (b, u)) in enumerate(pairs):
        edges.append([frames[a][t], frames[b][u], t-u+phases[a]-phases[b], index])
    return edges


def holdout_overlap(training, withheld):
    parent = {event: event for pair in training+withheld for event in pair}
    def find(event):
        while parent[event] != event:
            event = parent[event]
        return event
    for a, b in training:
        parent[find(a)] = find(b)
    implied = [column for column, (a, b) in enumerate(withheld, 1) if find(a) == find(b)]
    return {"withheld_suffix_columns": len(withheld), "training_implied_relative_columns": implied,
            "new_withheld_relative_columns": [column for column in range(1, len(withheld)+1) if column not in implied]}


def infer_case(hold, sequences, pairs, phases, size):
    if any(seq[0] == hold for seq in sequences.values()):
        return {"hold": hold, "status": "rejected", "certificate": {"kind": "forbidden_initial_hold"}}
    repeat = next(((name, i) for name, seq in sequences.items() for i in range(1, len(seq))
                   if seq[i] == seq[i-1]), None)
    if repeat:
        return {"hold": hold, "status": "rejected", "certificate": {"kind": "forbidden_adjacent_repeat", "event": repeat}}
    frames = {name: frame(seq, hold, size) for name, seq in sequences.items()}
    edges = signed_edges(hold, frames, pairs, phases)
    adjacency = defaultdict(list)
    for a, b, exponent, _ in edges:
        adjacency[a].append((b, exponent))
        adjacency[b].append((a, -exponent))
    seen, forced = set(), {}
    for start in range(size):
        if start in seen:
            continue
        potential, todo, divisor = {start: 0}, deque([start]), 0
        while todo:
            a = todo.popleft()
            seen.add(a)
            for b, exponent in adjacency[a]:
                if b in potential:
                    divisor = math.gcd(divisor, potential[a]+exponent-potential[b])
                else:
                    potential[b] = potential[a]+exponent
                    todo.append(b)
        occupied = {}
        for vertex in sorted(potential):
            residue = potential[vertex] % divisor if divisor else potential[vertex]
            if residue in occupied:
                return {"hold": hold, "status": "rejected", "certificate": {
                    "kind": "forced_distinct_label_collision", "distinct_labels": [occupied[residue], vertex],
                    "integer_potentials": {str(k): v for k, v in sorted(potential.items())},
                    "residual_gcd": divisor,
                    "original_signed_edges": [edge for edge in edges if edge[0] in potential]}}
            occupied[residue] = vertex
        for residue, vertex in occupied.items():
            successor = (residue+1) % divisor if divisor else residue+1
            if successor in occupied:
                forced[vertex] = occupied[successor]
    return {"hold": hold, "status": "necessary_orbit_conditions_pass_only",
            "forced_base_entries": {str(k): v for k, v in sorted(forced.items())}}


def verify_case(case, sequences, pairs, phases, size):
    """Replay certificate edges with a separate list-deck frame implementation."""
    hold, certificate = case["hold"], case["certificate"]
    if certificate["kind"] == "forbidden_initial_hold":
        assert any(seq[0] == hold for seq in sequences.values())
        return
    if certificate["kind"] == "forbidden_adjacent_repeat":
        name, i = certificate["event"]
        assert i > 0 and sequences[name][i] == sequences[name][i-1]
        return
    frames = {}
    for name, seq in sequences.items():
        deck, values = list(range(size)), []
        for card in seq:
            selected = deck.index(card)
            values.append(selected)
            deck[selected], deck[hold] = deck[hold], deck[selected]
        frames[name] = values
    potential = {int(k): v for k, v in certificate["integer_potentials"].items()}
    zero, residuals = defaultdict(set), []
    for a, b, exponent, index in certificate["original_signed_edges"]:
        if index == -1:
            assert [a, b, exponent] == [hold, hold, 1]
        else:
            (an, t), (bn, u) = pairs[index]
            assert [a, b, exponent] == [frames[an][t], frames[bn][u], t-u+phases[an]-phases[bn]]
        residual = potential[a]+exponent-potential[b]
        residuals.append(residual)
        if residual == 0:
            zero[a].add(b)
            zero[b].add(a)
    reached, todo = {min(potential)}, [min(potential)]
    while todo:
        for peer in zero[todo.pop()]:
            if peer not in reached:
                reached.add(peer)
                todo.append(peer)
    assert reached == set(potential)
    divisor = math.gcd(*residuals)
    assert divisor == certificate["residual_gcd"]
    a, b = certificate["distinct_labels"]
    assert a != b and a in potential and b in potential
    assert (potential[a]-potential[b]) % divisor == 0 if divisor else potential[a] == potential[b]


def graph(sequences, pairs, phases, size):
    cases = [infer_case(hold, sequences, pairs, phases, size) for hold in range(size)]
    rejected = 0
    for case in cases:
        if case["status"] == "rejected":
            verify_case(case, sequences, pairs, phases, size)
            rejected += 1
    return {"cases": cases, "rejection_certificates_independently_replayed": rejected,
            "all_holds_rejected": rejected == size,
            "surviving_holds": [c["hold"] for c in cases if c["status"] != "rejected"]}


def permutation_power(permutation, exponent):
    # Exact signed exponent via cycle positions, never an assumed cycle length.
    result, seen = [None]*len(permutation), set()
    for start in range(len(permutation)):
        if start in seen:
            continue
        cycle, point = [], start
        while point not in seen:
            seen.add(point)
            cycle.append(point)
            point = permutation[point]
        assert point == start
        for i, point in enumerate(cycle):
            result[point] = cycle[(i+exponent) % len(cycle)]
    return result


def move_deck(initial, permutation, exponent):
    action = permutation_power(permutation, exponent)
    deck = [None]*len(initial)
    for old, card in enumerate(initial):
        deck[action[old]] = card
    return deck


def encode(positions, base, hold, initial):
    # Literal emit-selected / swap / B timing.
    deck, cipher = list(initial), []
    for p in positions:
        assert p != hold
        cipher.append(deck[p])
        deck[p], deck[hold] = deck[hold], deck[p]
        new = [None]*len(deck)
        for old, card in enumerate(deck):
            new[base[old]] = card
        deck = new
    return cipher


def post_action_output(positions, base, hold, initial):
    # Independent old->new card-slot action followed by fixed-slot emission.
    slots = {card: i for i, card in enumerate(initial)}
    cipher = []
    for p in positions:
        slots = {card: base[p if old == hold else hold if old == p else old] for card, old in slots.items()}
        cipher.append(next(card for card, at in slots.items() if at == hold))
    return cipher


def planted(raw, specs, policy, seed):
    template, phases, all_pairs = policy_inputs(raw, specs, policy, range(14))
    _, _, training_pairs = policy_inputs(raw, specs, policy, range(13))
    rng = random.Random(seed)
    initial = list(range(SIZE))
    rng.shuffle(initial)
    include_marker = policy == POLICIES[0]
    markers = {name: seq[0] for name, seq in raw.items()}
    hold = rng.choice([p for p in range(SIZE) if not include_marker or initial[p] not in markers.values()])
    nonhold = [p for p in range(SIZE) if p != hold]
    images = list(nonhold)
    rng.shuffle(images)
    base = list(range(SIZE))
    for old, new in zip(nonhold, images):
        base[old] = new
    first_codes = sorted({initial.index(marker) for marker in markers.values()}) if include_marker else []
    codes = first_codes + rng.sample([p for p in nonhold if p not in first_codes], 26-len(first_codes))
    rng.shuffle(codes)
    events = [(name, t) for name, seq in template.items() for t in range(len(seq))]
    parent = {event: event for event in events}
    def find(event):
        if parent[event] != event:
            parent[event] = find(parent[event])
        return parent[event]
    for a, b in all_pairs:
        parent[find(a)] = find(b)
    roots = {event: find(event) for event in events}
    assigned = {root: rng.choice(codes) for root in dict.fromkeys(roots.values())}
    late_events = [("east4", 68-int(not include_marker)), ("west4", 71-int(not include_marker)),
                   ("east5", 69-int(not include_marker))]
    assert len({roots[event] for event in late_events}) == 3
    for event, p in zip(late_events, codes[:3]):
        assigned[roots[event]] = p
    if include_marker:
        for name, marker in markers.items():
            assigned[roots[(name, 0)]] = initial.index(marker)
    plain = {name: [assigned[roots[(name, t)]] for t in range(len(seq))] for name, seq in template.items()}
    reset_decks = {name: move_deck(initial, base, phases[name]) for name in template}
    cipher = {name: encode(plain[name], base, hold, reset_decks[name]) for name in template}
    assert all(cipher[name] == post_action_output(plain[name], base, hold, reset_decks[name]) for name in template)
    if include_marker:
        assert all(cipher[name][0] == marker for name, marker in markers.items())
    gauged = [None]*SIZE
    for old, new in enumerate(base):
        gauged[initial[old]] = initial[new]
    true_hold = initial[hold]
    frames = {name: frame(seq, true_hold, SIZE) for name, seq in cipher.items()}
    checked = 0
    for name, seq in plain.items():
        for t, p in enumerate(seq):
            exponent = t+phases[name]
            coordinate = permutation_power(gauged, exponent)[frames[name][t]]
            assert coordinate == initial[p]
            # Independently repeat B or B^-1, including negative phases.
            inverse = [gauged.index(i) for i in range(SIZE)]
            repeated = frames[name][t]
            for _ in range(abs(exponent)):
                repeated = (gauged if exponent >= 0 else inverse)[repeated]
            assert repeated == coordinate
            checked += 1
    assert all(plain[a][t] == plain[b][u] for (a, t), (b, u) in all_pairs)
    for spec in specs:
        (a, ai), (b, bi), length = spec["reference"], spec["other"], spec["length"]
        offset = int(not include_marker)
        left, right = cipher[a][ai-offset:ai-offset+length], cipher[b][bi-offset:bi-offset+length]
        assert all((left[i] == left[j]) == (right[i] == right[j]) for i in range(length) for j in range(i))
    result = graph(cipher, training_pairs, phases, SIZE)
    assert true_hold in result["surviving_holds"]
    true_case = result["cases"][true_hold]
    assert all(gauged[int(a)] == b for a, b in true_case["forced_base_entries"].items())
    return {"seed": seed, "policy": policy, "common_initial_deck": initial, "physical_base": base,
            "physical_hold": hold, "common_position_codebook": codes, "phases": phases,
            "plaintext_positions": plain, "ciphertext": cipher,
            "raw_marker_ciphertext_preserved": include_marker,
            "actual_output_and_signed_frame_power_checks": checked,
            "all191_suffix_plaintext_equalities_verified": True,
            "all14_full_cipher_window_patterns_match": True,
            "late30_first_plaintext_positions_distinct": [plain[name][t] for name, t in late_events],
            "true_gauged_hold": true_hold, "true_key_not_rejected": True,
            "inference_surviving_holds": result["surviving_holds"],
            "true_forced_base_entries": true_case["forced_base_entries"],
            "positive_wrong_hold_certificates_replayed": result["rejection_certificates_independently_replayed"],
            "scope": "Actual model and signed phase calibration; no full unknown-key or Eye plaintext recovery."}


def main():
    raw, specs, corpus_hash = load()
    # All positive signed-power/true-hold checks precede every Eye inference.
    positives = [planted(raw, specs, policy, 8305301+i) for i, policy in enumerate(POLICIES)]
    eyes = []
    for policy in POLICIES:
        sequences, phases, pairs = policy_inputs(raw, specs, policy, range(13))
        assert len(pairs) == 162
        result = graph(sequences, pairs, phases, SIZE)
        _, _, withheld = policy_inputs(raw, specs, policy, [13])
        exponents = [t-u+phases[a]-phases[b] for (a, t), (b, u) in pairs]
        eyes.append({"policy": policy, "phases": phases,
                     "ciphertext_event_count": sum(map(len, sequences.values())),
                     "training_suffix_equalities": pairs, "withheld_overlap": holdout_overlap(pairs, withheld),
                     "signed_exponents": {"minimum": min(exponents), "maximum": max(exponents),
                                          "negative_count": sum(x < 0 for x in exponents),
                                          "zero_count": exponents.count(0), "positive_count": sum(x > 0 for x in exponents)},
                     "orbit_graph": result})
    result = {"status": "THREE FROZEN CONDITIONAL MARKER/PHASE FIXED-HOLD PROBES; NO EYE DECODER",
              "corpus_sha256": corpus_hash, "registered_specs": specs,
              "registered_context_source_sha256": hashlib.sha256((ROOT / "results/nonlinear_feedback.json").read_bytes()).hexdigest(),
              "raw_markers": {name: seq[0] for name, seq in raw.items()},
              "transition": "emit D[p]; swap(p,h); move old positions x to B[x]; B(h)=h and p!=h",
              "phase_reset": "Initial deck is common D0 physically moved by B^s_m; s_m is zero with marker-in-cipher, or exactly +raw_marker/-raw_marker with separate marker.",
              "gauge": "Phi(position)=common D0[position]; B'=Phi composed B composed Phi^-1; h'=Phi(h); code positions Phi(p) arbitrary.",
              "signed_frame_equation": "Phi(p_t)=B'^(t+s_m)(x_t); B'^(t-u+s_a-s_b)(x_a,t)=x_b,u",
              "conditional_plaintext_assumption": "Only final L-1 actions of registered L-windows are equal. Entry actions unconstrained. No common-prefix plaintext equalities are imposed.",
              "training_map_indices": list(range(13)), "withheld_map_indices": [13],
              "training_equal_columns": 162, "all14_equal_columns": 191,
              "actual_nine_message_positive_controls": positives, "eye_frozen_policy_cases": eyes,
              "scope_limits": ["These marker/reset hypotheses are speculative frozen alternatives, with no author selector evidence.",
                               "Ciphertext isomorphs alone do not establish the conditional equal suffix actions.",
                               "Only the three listed policies are tested; arbitrary reset offsets/decks are outside scope.",
                               "No alphabet-size restriction is used in the Eye graph; all holds and code positions remain free.",
                               "A passing orbit graph is partial necessary consistency, not a full key or decoder."]}
    path = ROOT / "results/header_phase_holdswap.json"
    path.write_text(json.dumps(result, separators=(",", ":"))+"\n", encoding="utf-8", newline="\n")
    print(json.dumps({"positives": [{"policy": p["policy"], "events": p["actual_output_and_signed_frame_power_checks"],
                                    "true_hold": p["true_gauged_hold"], "survivors": p["inference_surviving_holds"]} for p in positives],
                      "eye": [{"policy": p["policy"], "certificates": p["orbit_graph"]["rejection_certificates_independently_replayed"],
                               "survivors": p["orbit_graph"]["surviving_holds"]} for p in eyes]}))


if __name__ == "__main__":
    main()
