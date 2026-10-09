"""Exact deck representation or countercertificate for finite Mealy machines.

Transitions[a][q] must be permutations generating a transitive action.
Outputs[a][q] is emitted BEFORE applying that transition. Hidden states and
noninjective output functions are allowed. This takes a fully specified
machine, not ciphertext from which a key or plaintext could be recovered.
"""
# Audited adaptation of the pre-existing untracked isomorphism_deck.py.
# That original remains untouched. See notes/PERFECT_ISOMORPHISM_MACHINE.md.
# API tables are nonempty lists of equal-length lists; output labels are hashable.
from collections import deque
from math import lcm


def permutation_order(permutation):
    remaining = set(range(len(permutation)))
    order = 1
    while remaining:
        state = next(iter(remaining))
        length = 0
        while state in remaining:
            remaining.remove(state)
            state = permutation[state]
            length += 1
        order = lcm(order, length)
    return order


def countercertificate(old, new, old_values, new_values, transitions):
    """Expose the two readout functions in one positive-symbol input word."""
    a, u = old
    b, v = new
    runs = []

    def append(symbol, repeat=1):
        if repeat == 0:
            return
        if runs and runs[-1][0] == symbol:
            runs[-1][1] += repeat
        else:
            runs.append([symbol, repeat])

    for symbol in u:
        append(symbol)
    first_index = len(u)
    append(a)
    append(a, permutation_order(transitions[a]) - 1)
    for symbol in reversed(u):
        append(symbol, permutation_order(transitions[symbol]) - 1)
    for symbol in v:
        append(symbol)
    append(b)
    length = sum(repeat for _, repeat in runs)
    return {
        "positive_word_runs": runs,
        "word_length": length,
        "output_indices": [first_index, length - 1],
        "equal_start": next(q for q, (x, y) in enumerate(zip(old_values, new_values)) if x == y),
        "unequal_start": next(q for q, (x, y) in enumerate(zip(old_values, new_values)) if x != y),
        "readout_representatives": [{"output_symbol": a, "prefix": list(u)},
                                    {"output_symbol": b, "prefix": list(v)}],
    }


def classify(transitions, outputs):
    """Decide strong perfect isomorphism within the declared machine family.

    Accepted distinct readout functions differ at EVERY same input state;
    their image sets need not be disjoint. A per-state owner index detects
    partial equality without enumerating the generated state group.
    """
    if not transitions or len(transitions) != len(outputs):
        raise ValueError("Require equally sized nonempty transition/output alphabets")
    n = len(transitions[0])
    if n == 0 or any(len(row) != n for row in transitions + outputs):
        raise ValueError("Every table row must have the same positive state count")
    if any(set(row) != set(range(n)) for row in transitions):
        return {"status": "OUTSIDE_CLASS_NONBIJECTIVE_TRANSITION"}
    reached = {0}
    pending = [0]
    while pending:
        q = pending.pop()
        for transition in transitions:
            following = transition[q]
            if following not in reached:
                reached.add(following)
                pending.append(following)
    if len(reached) != n:
        return {"status": "OUTSIDE_CLASS_NOT_TRANSITIVE"}

    alphabet = set(value for row in outputs for value in row)
    functions = []
    representatives = []
    index = {}
    owners = [{} for _ in range(n)]
    queue = deque()
    checked = 0

    def insert(values, representative):
        nonlocal checked
        checked += 1
        values = tuple(values)
        if values in index:
            return None
        for q, value in enumerate(values):
            if value in owners[q]:
                previous = owners[q][value]
                return countercertificate(representatives[previous], representative,
                                          functions[previous], values, transitions)
        number = len(functions)
        index[values] = number
        functions.append(values)
        representatives.append(representative)
        queue.append(number)
        for q, value in enumerate(values):
            owners[q][value] = number
        assert len(functions) <= len(alphabet)
        return None

    def reject(witness):
        return {"status": "NOT_PERFECTLY_ISOMORPHIC", "witness": witness,
                "accepted_readout_functions": len(functions), "candidates_checked": checked}

    for a, output in enumerate(outputs):
        witness = insert(output, (a, ()))
        if witness is not None:
            return reject(witness)
    while queue:
        r = queue.popleft()
        emitter, prefix = representatives[r]
        for a, transition in enumerate(transitions):
            witness = insert((functions[r][transition[q]] for q in range(n)),
                             (emitter, (a,) + prefix))
            if witness is not None:
                return reject(witness)

    assert len(functions) == len(alphabet)
    decks = [[function[q] for function in functions] for q in range(n)]
    assert all(set(deck) == alphabet for deck in decks)
    permutations = [[index[tuple(function[transition[q]] for q in range(n))]
                     for function in functions] for transition in transitions]
    positions = [index[tuple(output)] for output in outputs]
    slots = set(range(len(functions)))
    assert all(set(permutation) == slots for permutation in permutations)
    emit_set = set(positions)
    no_doubles = all(positions[a] not in {permutations[a][r] for r in emit_set}
                     for a in range(len(transitions)))
    post_slots = [permutations[a].index(positions[a]) for a in range(len(transitions))]
    return {
        "status": "EXACT_DECK_REPRESENTATION", "state_count": n,
        "output_alphabet_size": len(alphabet), "readout_functions": [list(r) for r in functions],
        "decks_by_original_state": decks, "permutations": permutations,
        "output_positions_before_update": positions,
        "output_positions_after_update": post_slots,
        "observational_state_count": len({tuple(deck) for deck in decks}),
        "one_step_reversible": len(set(positions)) == len(positions),
        "no_adjacent_repeats_for_any_word": no_doubles,
        "common_post_update_slot_in_this_representation": len(set(post_slots)) == 1,
        "candidates_checked": checked,
    }


def decode(model, initial_state, ciphertext):
    """Known-model online decoding; does not search for a key."""
    if model["status"] != "EXACT_DECK_REPRESENTATION" or not model["one_step_reversible"]:
        raise ValueError("A one-step reversible deck model is required")
    deck = list(model["decks_by_original_state"][initial_state])
    plaintext = []
    for value in ciphertext:
        candidates = [a for a, slot in enumerate(model["output_positions_before_update"])
                      if deck[slot] == value]
        if len(candidates) != 1:
            raise ValueError("Ciphertext is not a legal output of this state")
        a = candidates[0]
        plaintext.append(a)
        deck = [deck[old_slot] for old_slot in model["permutations"][a]]
    return plaintext
