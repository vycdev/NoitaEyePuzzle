"""Synthetic group controls for a cumulative cube-orientation grammar."""
from collections import Counter, deque
from itertools import permutations, product
import hashlib
import json
from pathlib import Path
import random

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


def mul(a: Matrix, b: Matrix) -> Matrix:
    return tuple(sum(a[3*r+k] * b[3*k+c] for k in range(3))
                 for r in range(3) for c in range(3))


def transpose(a: Matrix) -> Matrix:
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
        raise RuntimeError("signed-permutation construction did not produce 24 proper cube rotations")
    for a in group:
        if transpose(a) not in group or mul(a, transpose(a)) != I:
            raise RuntimeError("cube rotation inverse control failed")
        for b in group:
            if mul(a, b) not in group:
                raise RuntimeError("cube rotations are not closed")
    return tuple(sorted(group))


def conjugate(q, g):
    return mul(mul(q, g), transpose(q))


def normalizer(group):
    target = set(COMMANDS)
    return tuple(q for q in group if {conjugate(q, g) for g in target} == target)


def generated_subgroup(generators):
    known, queue = {I}, deque([I])
    while queue:
        current = queue.popleft()
        for generator in generators:
            candidate = mul(current, generator)
            if candidate not in known:
                known.add(candidate)
                queue.append(candidate)
    return known


def trace(digits, assignment):
    """Right-multiply body-fixed commands; emit state after each triple."""
    if len(digits) % 3:
        raise ValueError("trigram trace requires a digit count divisible by three")
    state, emitted = I, []
    for i, d in enumerate(digits, 1):
        state = mul(state, assignment[d])
        if i % 3 == 0:
            emitted.append(state)
    return emitted


def trace_left(digits, assignment):
    """Left-multiply space-fixed commands; emit after each triple."""
    if len(digits) % 3:
        raise ValueError("trigram trace requires a digit count divisible by three")
    state, emitted = I, []
    for i, d in enumerate(digits, 1):
        state = mul(assignment[d], state)
        if i % 3 == 0:
            emitted.append(state)
    return emitted


def command_inverse(g):
    return transpose(g)


def equality_signature(values):
    ids, known, next_id = [], {}, 0
    for value in values:
        if value not in known:
            known[value] = next_id
            next_id += 1
        ids.append(known[value])
    return ids


def quotient_orbits(assignments, norm):
    unseen = set(assignments)
    orbits = []
    while unseen:
        seed = min(unseen)
        orbit = {tuple(conjugate(q, g) for g in seed) for q in norm}
        if not orbit <= unseen:
            raise RuntimeError("conjugation orbit partition overlaps")
        unseen -= orbit
        orbits.append(tuple(sorted(orbit)))
    return tuple(sorted(orbits))


def run():
    group = cube_group()
    if len(set(COMMANDS)) != 5 or RX_PLUS == RX_MINUS or RY_PLUS == RY_MINUS:
        raise RuntimeError("command set is not five distinct states")
    if mul(RX_PLUS, RY_PLUS) == mul(RY_PLUS, RX_PLUS):
        raise RuntimeError("noncommutativity control failed")
    if any(not any(mul(a, b) == I and mul(b, a) == I for b in COMMANDS)
           for a in COMMANDS):
        raise RuntimeError("each primitive command must have an inverse in the menu")

    norm = normalizer(group)
    generated = generated_subgroup((RX_PLUS, RY_PLUS))
    if generated != set(group):
        raise RuntimeError("Rx+ and Ry+ did not generate the full cube rotation group")
    center = {q for q in group if all(conjugate(q, g) == g for g in group)}
    if center != {I}:
        raise RuntimeError("proper cube rotation group center is not trivial")
    assignments = tuple(permutations(COMMANDS))
    if len(assignments) != 120:
        raise RuntimeError("expected 5! digit assignments")
    orbits = quotient_orbits(assignments, norm)
    if len(norm) != 8 or len(orbits) != 15 or any(len(x) != 8 for x in orbits):
        raise RuntimeError("unexpected conjugacy quotient sizes")

    rng = random.Random(20261005)
    bodies = [tuple(rng.randrange(5) for _ in range(3 * n)) for n in (9, 13, 17, 21)]
    trace_checks = prefix_checks = equality_checks = left_right_checks = 0
    for assignment in assignments:
        pooled = []
        for body in bodies:
            base = trace(body, assignment)
            pooled.extend(base)
            for q in norm:
                renamed_assignment = tuple(conjugate(q, g) for g in assignment)
                relabeled = trace(body, renamed_assignment)
                expected = [conjugate(q, x) for x in base]
                if relabeled != expected:
                    raise RuntimeError("whole-sequence trajectory failed conjugacy equivariance")
                trace_checks += len(base)
                base_prefix, relabeled_prefix = [], []
                state_a = state_b = I
                for digit in body:
                    state_a = mul(state_a, assignment[digit])
                    state_b = mul(state_b, renamed_assignment[digit])
                    base_prefix.append(state_a)
                    relabeled_prefix.append(state_b)
                if relabeled_prefix != [conjugate(q, x) for x in base_prefix]:
                    raise RuntimeError("per-command prefix state relabeling failed")
                prefix_checks += len(body)
        base_signature = equality_signature(pooled)
        for q in norm:
            renamed_assignment = tuple(conjugate(q, g) for g in assignment)
            pooled_relabel = []
            for body in bodies:
                pooled_relabel.extend(trace(body, renamed_assignment))
            if equality_signature(pooled_relabel) != base_signature:
                raise RuntimeError("pooled equality pattern changed under a quotient map")
            equality_checks += len(pooled)

    # Right-multiplication convention: reversing command order and inverting
    # each primitive must return the complete product to identity.
    inverse_roundtrips = 0
    for assignment in assignments:
        for body in bodies:
            commands = [assignment[d] for d in body]
            inverse_word = [command_inverse(g) for g in reversed(commands)]
            state = I
            for g in commands + inverse_word:
                state = mul(state, g)
            if state != I:
                raise RuntimeError("forward/inverse sequence roundtrip failed")
            inverse_roundtrips += 1

    # A shared nonidentity reset h can be absorbed into a single changed output
    # map: phi_h(x)=phi(h*x), for every body and every emitted position.
    # Use a synthetic possibly many-to-one map to check the statement directly.
    output_map = {g: (i % 7) for i, g in enumerate(group)}
    reset_checks = 0
    for h in group:
        absorbed_map = {g: output_map[mul(h, g)] for g in group}
        for assignment in assignments[:5]:
            for body in bodies:
                for state in trace(body, assignment):
                    if output_map[mul(h, state)] != absorbed_map[state]:
                        raise RuntimeError("shared reset absorption control failed")
                    reset_checks += 1
    for assignment in assignments:
        inverse_assignment = tuple(command_inverse(g) for g in assignment)
        for body in bodies:
            left = trace_left(body, assignment)
            right = trace(body, inverse_assignment)
            if right != [command_inverse(state) for state in left]:
                raise RuntimeError("left/right multiplication equivalence failed")
            for l_state, r_state in zip(left, right):
                if output_map[l_state] != output_map[command_inverse(r_state)]:
                    raise RuntimeError("left/right output-map relabeling failed")
                left_right_checks += 1

    return {
        "schema": "cumulative-cube-synthetic-controls-v1",
        "status": "PASS",
        "scope": "synthetic group controls only; no Eye input or results accessed",
        "group": {"proper_signed_permutation_matrices": len(group), "commands": 5,
                  "noncommuting_example": "Rx+ Ry+ != Ry+ Rx+",
                  "Rx+_Ry+_generated_subgroup_order": len(generated),
                  "center_order": len(center)},
        "quotient": {"assignment_count": len(assignments), "normalizer_order": len(norm),
                     "orbit_count": len(orbits), "orbit_sizes": sorted({len(x) for x in orbits}),
                     "normalizer_elements": [list(q) for q in norm],
                     "representative_assignment_indices": [assignments.index(orbit[0]) for orbit in orbits]},
        "controls": {"synthetic_body_digit_lengths": [len(x) for x in bodies],
                     "fixed_seed": 20261005, "whole_trajectory_conjugacy_state_checks": trace_checks,
                     "per_command_prefix_conjugacy_checks": prefix_checks,
                     "pooled_equality_signature_checks": equality_checks,
                     "forward_inverse_roundtrips": inverse_roundtrips,
                     "shared_reset_absorption_position_checks": reset_checks,
                     "left_right_equivalence_position_checks": left_right_checks},
        "future_actual_menu": {
            "input": "canonical trigram labels n in 0..82 expanded as [n//25,(n//5)%5,n%5]",
            "forward": "within each body, concatenate triples in listed order; process commands from identity; emit state after each triple",
            "full_physical_digit_reversal": "expand a whole body, reverse its complete digit stream, regroup consecutive triples, reset identity, then emit after each group",
            "settings": "one global digit-to-command bijection and one global state-to-letter map; no equality constraint between corresponding positions across messages",
        },
        "coverage": {"all_global_digit_bijections": True,
                     "per_trigram_coordinate_reordering_in_quotient": False,
                     "only_future_modes_forward_and_full_stream_reversal": True},
    }


if __name__ == "__main__":
    result = run()
    result["source"] = {"path": str(Path(__file__).resolve()),
                        "sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    output = OUT / "synthetic_verification_v4.json"
    with output.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(json.dumps({"status": result["status"], "output": str(output),
                      "orbit_count": result["quotient"]["orbit_count"],
                      "normalizer_order": result["quotient"]["normalizer_order"]}, sort_keys=True))
