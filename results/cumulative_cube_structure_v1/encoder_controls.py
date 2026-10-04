"""Synthetic reachability and fixed small-alphabet cube-encoder control."""
from collections import deque
from itertools import permutations, product
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
Matrix = tuple[int, ...]


def mat(rows):
    return tuple(x for row in rows for x in row)


I = mat(((1, 0, 0), (0, 1, 0), (0, 0, 1)))
RX_PLUS = mat(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
RX_MINUS = mat(((1, 0, 0), (0, 0, 1), (0, -1, 0)))
RY_PLUS = mat(((0, 0, 1), (0, 1, 0), (-1, 0, 0)))
RY_MINUS = mat(((0, 0, -1), (0, 1, 0), (1, 0, 0)))
COMMANDS = (I, RX_PLUS, RX_MINUS, RY_PLUS, RY_MINUS)
COMMAND_NAMES = {I: "I", RX_PLUS: "Rx+", RX_MINUS: "Rx-", RY_PLUS: "Ry+", RY_MINUS: "Ry-"}


def mul(a: Matrix, b: Matrix) -> Matrix:
    return tuple(sum(a[3*r+k] * b[3*k+c] for k in range(3))
                 for r in range(3) for c in range(3))


def tr(a: Matrix) -> Matrix:
    return tuple(a[3*c+r] for r in range(3) for c in range(3))


def det(a: Matrix) -> int:
    return (a[0]*(a[4]*a[8]-a[5]*a[7]) - a[1]*(a[3]*a[8]-a[5]*a[6])
            + a[2]*(a[3]*a[7]-a[4]*a[6]))


def cube_group():
    group = set()
    for p in permutations(range(3)):
        for signs in product((-1, 1), repeat=3):
            rows = [[0, 0, 0] for _ in range(3)]
            for r, c in enumerate(p):
                rows[r][c] = signs[r]
            g = mat(rows)
            if det(g) == 1:
                group.add(g)
    if len(group) != 24 or I not in group:
        raise RuntimeError("proper cube rotation group control failed")
    return tuple(sorted(group))


def conjugate(q, g):
    return mul(mul(q, g), tr(q))


def group_normalizer(group):
    target = set(COMMANDS)
    return tuple(q for q in group if {conjugate(q, g) for g in target} == target)


def assignment_representatives(group, normalizer):
    assignments = tuple(permutations(COMMANDS))
    unseen = set(assignments)
    reps = []
    orbit_sizes = []
    while unseen:
        seed = min(unseen)
        orbit = {tuple(conjugate(q, g) for g in seed) for q in normalizer}
        if not orbit <= unseen:
            raise RuntimeError("digit-assignment quotient overlaps")
        unseen -= orbit
        reps.append(min(orbit))
        orbit_sizes.append(len(orbit))
    reps.sort()
    if len(assignments) != 120 or len(normalizer) != 8 or len(reps) != 15 or set(orbit_sizes) != {8}:
        raise RuntimeError("unexpected assignment quotient sizes")
    return assignments, tuple(reps), orbit_sizes


def digits(n):
    return (n // 25, (n // 5) % 5, n % 5)


def token_rotation(n, assignment):
    a, b, c = digits(n)
    return mul(mul(assignment[a], assignment[b]), assignment[c])


def canonical_reach(assignment):
    by_state = {}
    for n in range(83):
        by_state.setdefault(token_rotation(n, assignment), []).append(n)
    all125 = {mul(mul(assignment[a], assignment[b]), assignment[c])
              for a, b, c in product(range(5), repeat=3)}
    if not set(by_state) <= all125:
        raise RuntimeError("canonical token support is not a subset of full triple support")
    return by_state, all125


def reverse_digits(d):
    return tuple(reversed(digits(d)))


def encode_text(text, assignment, reach, state_to_letter, group, reversed_digits=False):
    """Greedy online encoder. Each chosen edge is one canonical 0..82 trigram."""
    state = I
    labels, states, emitted = [], [], []
    previous = None
    inverse = {letter: {s for s in group if state_to_letter[s] == letter}
               for letter in set(state_to_letter.values())}
    for letter in text:
        target_pool = inverse.get(letter, set())
        candidates = []
        for target in sorted(target_pool):
            relative = mul(tr(state), target)
            if relative in reach:
                candidates.extend((target, relative, label) for label in reach[relative])
        if not candidates:
            raise RuntimeError(f"no legal next state from current orientation for symbol {letter}")
        target, relative, label = next((x for x in candidates if x[2] != previous), candidates[0])
        if reversed_digits:
            d0, d1, d2 = digits(label)
            realized = mul(mul(assignment[d2], assignment[d1]), assignment[d0])
        else:
            realized = token_rotation(label, assignment)
        if realized != relative:
            raise RuntimeError("chosen trigram does not realize selected relative rotation")
        state = mul(state, relative)
        labels.append(label)
        previous = label
        states.append(state)
        emitted.append(state_to_letter[state])
    if tuple(emitted) != tuple(text):
        raise RuntimeError("shared state map failed to decode encoded text")
    return labels, states, emitted


def run():
    group = cube_group()
    group_index = {g: i for i, g in enumerate(group)}
    norm = group_normalizer(group)
    assignments, reps, orbit_sizes = assignment_representatives(group, norm)
    reps_indices = [assignments.index(a) for a in reps]
    rows = []
    for rep_id, (rep_index, assignment) in enumerate(zip(reps_indices, reps)):
        reach, full = canonical_reach(assignment)
        if not (21 <= len(reach) <= 23):
            raise RuntimeError("expected canonical 83-label support between 21 and 23")
        reversed_reach = {}
        for n in range(83):
            d0, d1, d2 = digits(n)
            r = mul(mul(assignment[d2], assignment[d1]), assignment[d0])
            reversed_reach.setdefault(r, []).append(n)
        row = {"representative_id": rep_id, "assignment_permutation_index": rep_index,
               "digit_commands": [COMMAND_NAMES[g] for g in assignment],
               "restricted_support_count": len(reach), "unrestricted_125_support_count": len(full),
               "restricted_rotation_indices": sorted(group_index[g] for g in reach),
               "unrestricted_only_rotation_indices": sorted(group_index[g] for g in full - set(reach)),
               "label_multiplicities_by_reachable_rotation": sorted(len(v) for v in reach.values()),
               "initial_relative_identity_available": I in reach,
               "full_digit_reversal_support_count": len(reversed_reach),
               "full_digit_reversal_rotation_indices": sorted(group_index[g] for g in reversed_reach)}
        rows.append(row)

    # One fixed state-to-letter map and fixed three-symbol fixtures. The map is
    # independent of the text; each label is selected online from its next symbol.
    alphabet = ("A", "B", "C")
    state_to_letter = {g: alphabet[group_index[g] % 3] for g in group}
    fixtures = ("ABC", "CAABBCAC", "CCABACBBACCA")
    positives = []
    for rep_id, (rep_index, assignment) in enumerate(zip(reps_indices, reps)):
        forward_reach, _ = canonical_reach(assignment)
        reverse_reach = {}
        for n in range(83):
            d0, d1, d2 = digits(n)
            r = mul(mul(assignment[d2], assignment[d1]), assignment[d0])
            reverse_reach.setdefault(r, []).append(n)
        classes = {a: sum(1 for g in group if state_to_letter[g] == a) for a in alphabet}
        for mode, reach in (("forward", forward_reach), ("full_digit_reversal", reverse_reach)):
            missing = 24 - len(reach)
            if not (21 <= len(reach) <= 23) or any(size <= missing for size in classes.values()):
                raise RuntimeError("pigeonhole bound does not guarantee every next symbol")
        outputs = []
        for text in fixtures:
            for mode, reach in (("forward", forward_reach), ("full_digit_reversal", reverse_reach)):
                processing_order_labels, states, decoded = encode_text(
                    text, assignment, reach, state_to_letter, group, mode == "full_digit_reversal")
                wire_labels = processing_order_labels if mode == "forward" else list(reversed(processing_order_labels))
                if any(not 0 <= n <= 82 for n in wire_labels):
                    raise RuntimeError("encoder emitted a trigram outside canonical label range 0..82")
                if any(a == b for a, b in zip(wire_labels, wire_labels[1:])):
                    raise RuntimeError("no-consecutive-identical-wire-label control failed")
                current = I
                replay = []
                if mode == "forward":
                    process_tokens = [digits(n) for n in wire_labels]
                else:
                    physical = tuple(d for n in wire_labels for d in digits(n))
                    reversed_stream = tuple(reversed(physical))
                    process_tokens = [reversed_stream[i:i+3] for i in range(0, len(reversed_stream), 3)]
                for token in process_tokens:
                    for d in token:
                        current = mul(current, assignment[d])
                    replay.append(current)
                if replay != states or tuple(state_to_letter[s] for s in replay) != tuple(text):
                    raise RuntimeError("physical command replay or identity-reset check failed")
                outputs.append({"mode": mode, "plaintext": text, "wire_trigram_labels": wire_labels,
                                "processing_states_by_group_index": [group_index[s] for s in states],
                                "decoded": "".join(decoded), "starts_from_identity": True,
                                "no_consecutive_identical_wire_labels": True})
        positives.append({"representative_id": rep_id, "assignment_permutation_index": rep_index,
                          "state_class_sizes": classes,
                          "minimum_reachable_targets_per_class_from_any_state": min(classes.values()) - (24 - min(len(forward_reach), len(reverse_reach))),
                          "fixed_state_map_rule": "sorted cube-group index mod 3 -> A/B/C",
                          "fixtures": outputs})

    return {"status": "PASS", "scope": "synthetic cube-command/group controls only; no Eye data/results or language optimizer used",
            "group_order": len(group), "assignment_count": len(assignments),
            "normalizer_order": len(norm), "conjugacy_representative_count": len(reps),
            "orbit_sizes": sorted(set(orbit_sizes)),
            "state_index_basis": [list(g) for g in group],
            "support_by_representative": rows,
            "small_alphabet_end_to_end_control": {
                "alphabet": alphabet, "fixed_plaintext_fixtures": fixtures,
                "physical_digit_expansion": "each chosen canonical label n in 0..82 expands as [n//25,(n//5)%5,n%5]",
                "composition": "right multiplication; one emitted state after each three-command label",
                "reset": "identity at start of every fixture body",
                "shared_map": "same fixed orientation-to-letter map for all 15 assignments and all bodies",
                "strategy": "greedy online next-letter state selection; smallest canonical label realizing the transition",
                "pigeonhole_proof": "For forward or full-digit-reversed physical labels, each current state has |R|>=21 outgoing targets, hence at most 3 missing among 24. Each of 3 fixed letter pools has 8 states, so every pool contains at least 8-3=5 reachable targets from every current state, including identity for the first emission. Those five targets have distinct relative rotations and therefore at least five distinct canonical wire labels; excluding the previous label leaves at least four choices.",
                "full_digit_reversal_wire_rule": "Build reachability from reverse-digit(command triple) for each canonical wire label 0..82. Greedy output is the effective processing-order wire-label list; reverse that label list to form the body. Then whole-body physical-digit reversal reconstructs the effective triples exactly, without ever synthesizing labels 83..124.",
                "assignment_controls": positives},
            "known_plaintext_feasibility": {
                "sufficient_condition": "For any alphabet of at most 3 symbols, partition the 24 states into three nonempty classes of size at least 4 (here size 8). Since each transition row omits at most 3 destinations, every next-symbol class remains reachable from every state. The identity reset can emit any first symbol for the same reason.",
                "transition_constraint": "A plaintext position cannot be assigned an arbitrary state independently: each adjacent pair must satisfy s_i = s_(i-1) * r_i for some r_i in the canonical 83-label support; the first emitted state must itself lie in that support because s_0=I.",
                "limits": "This guarantees arbitrary finite strings only over the demonstrated small synthetic alphabet under a freely chosen shared map. It does not establish that a fixed natural-language plaintext over 19-24 letters is encodable under a map fixed independently of that text, nor that the Eye uses this grammar."}}


def main():
    result = run()
    result["source"] = {"path": str(Path(__file__).resolve()),
                        "sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    output = OUT / "result.json"
    with output.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=2)
        f.write("\n")
    print(json.dumps({"status": result["status"], "representatives": result["conjugacy_representative_count"],
                      "support_counts": [r["restricted_support_count"] for r in result["support_by_representative"]],
                      "full_support_counts": [r["unrestricted_125_support_count"] for r in result["support_by_representative"]]}))


if __name__ == "__main__":
    main()
