"""Public counterexamples to original reset-key identifiability; no puzzle input."""
import argparse
import hashlib
import json
import random
from datetime import datetime, timezone
from pathlib import Path


LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119, 113]


def move(deck, permutation):
    result = [None] * len(deck)
    for old, new in enumerate(permutation):
        result[new] = deck[old]
    return result


def inverse(permutation):
    result = [None] * len(permutation)
    for old, new in enumerate(permutation):
        result[new] = old
    return result


def emit(deck, bank, plain):
    state, output = list(deck), []
    for action in plain:
        state = move(state, bank[action])
        assert state[0] is not None, "An empty output is not a valid recorded event."
        output.append(state[0])
    return output


def coordinates(deck):
    return {label: position for position, label in enumerate(deck) if label is not None}


def check_case(family, n, k):
    rng = random.Random(17110000 + n * 100 + k + (family == "prefix"))
    if family == "affine":
        # Distinct multipliers and distinct nonzero selectors, not a special orbit.
        bank = [[((j + 2) * x - (j + 2) * (j + 1)) % n
                 for x in range(n)] for j in range(k)]
        ranks = None
    else:
        ranks = list(range(1, k)) + [n - 1]
        bank = [[rank - x if x <= rank else x for x in range(n)]
                for rank in ranks]
    for permutation in bank:
        assert sorted(permutation) == list(range(n))
        assert permutation[0] != 0
    labels = list(range(83))
    rng.shuffle(labels)
    deck = labels + [None] * (n - 83)
    post_first = move(deck, bank[0])
    assert post_first[0] is not None
    plains, ciphertext = [], []
    for length in LENGTHS:
        state, plain = list(deck), []
        for t in range(length):
            legal = [j for j in range(k)
                     if move(state, bank[j])[0] is not None]
            action = (0 if t == 0 else 1) if t < 2 else rng.choice(legal)
            assert action in legal
            plain.append(action)
            state = move(state, bank[action])
        plains.append(plain)
        ciphertext.append(emit(deck, bank, plain))
    assert {j for plain in plains for j in plain} == set(range(k))
    assert {j for plain in plains for j in plain[1:]} == set(range(k))
    assert all(a != b for stream in ciphertext for a, b in zip(stream, stream[1:]))
    original_coordinates = coordinates(deck)
    alternative_decks, different_patterns, gauge_distinct = set(), 0, 0
    for action in range(k):
        alternative = move(post_first, inverse(bank[action]))
        alternative_decks.add(tuple(alternative))
        for plain, stream in zip(plains, ciphertext):
            changed = [action] + plain[1:]
            assert move(alternative, bank[action]) == post_first
            assert emit(alternative, bank, changed) == stream
        if action == 0:
            assert alternative == deck
            continue
        # Every action occurs later, so changing the first symbol changes an
        # equality relation with a later symbol; global action renaming cannot fix it.
        assert any(action in plain[1:] for plain in plains)
        different_patterns += 1
        if family == "affine":
            candidate_coordinates = coordinates(alternative)
            same_scale = any(all(candidate_coordinates[c] == h * x % n
                                 for c, x in original_coordinates.items())
                             for h in range(1, n))
            assert not same_scale
        else:
            candidate_coordinates = coordinates(alternative)
            # A read-position-preserving full-state conjugacy must fix position 0.
            assert candidate_coordinates[deck[0]] != 0
        gauge_distinct += 1
    assert len(alternative_decks) == k
    fingerprint = hashlib.sha256(json.dumps(ciphertext).encode()).hexdigest()
    return {
        "family": family, "positions": n, "used_labels": 83, "actions": k,
        "public_seed": 17110000 + n * 100 + k + (family == "prefix"),
        "messages": len(plains), "events": sum(LENGTHS),
        "distinct_initial_decks_with_identical_full_ciphertext": len(alternative_decks),
        "alternatives_changing_plaintext_equality_pattern": different_patterns,
        "alternatives_outside_declared_read_position_gauge": gauge_distinct,
        "all_actions_have_suffix_support": True,
        "ciphertext_sha256": fingerprint, "prefix_ranks": ranks,
        "actual_input_runs": 0, "fresh_gate_credit": 0,
    }


def check_second_step(q, k):
    """Distinct read selectors do not prevent equal physical translations."""
    parameters = [(1, 1), (2, pow(2, -1, q))]
    parameters += [(j + 2, j + 1) for j in range(2, k)]
    assert len({a for a, r in parameters}) == k
    assert len({r for a, r in parameters}) == k
    bank = [[(a * x - a * r) % q for x in range(q)] for a, r in parameters]
    assert bank[0][0] == bank[1][0] == q - 1
    deck = list(range(83)) + [None] * (q - 83)
    post_first = move(deck, bank[2])
    post_second = move(post_first, bank[0])
    alternate_first = move(post_second, inverse(bank[1]))
    alternate_deck = move(alternate_first, inverse(bank[2]))
    assert alternate_first != post_first
    assert alternate_first[0] == post_first[0]
    assert move(alternate_first, bank[1]) == post_second
    rng = random.Random(17120000 + q * 100 + k)
    for length in LENGTHS:
        state, suffix = post_second[:], []
        for _ in range(length - 2):
            legal = [j for j in range(k) if move(state, bank[j])[0] is not None]
            action = rng.choice(legal)
            suffix.append(action)
            state = move(state, bank[action])
        assert emit(deck, bank, [2, 0] + suffix) == emit(alternate_deck, bank, [2, 1] + suffix)
    # A joint scaling of the unchanged bank must fix every multiplier's unique
    # entry, hence every nonzero r, so only scale 1 could identify these states.
    assert parameters[0][1] != 0 and post_first != alternate_first
    return {"q": q, "k": k, "events": sum(LENGTHS), "messages": len(LENGTHS),
            "selectors_distinct": True, "multipliers_distinct": True,
            "first_action_unchanged": 2, "second_action_original": 0,
            "second_action_alternative": 1, "shared_translation_b": q - 1,
            "post_first_decks_different": True, "post_second_decks_identical": True,
            "identical_complete_ciphertext": True,
            "first_two_outputs": emit(deck, bank, [2, 0]),
            "original_deck_first_six": deck[:6],
            "alternative_deck_first_six": alternate_deck[:6],
            "actual_input_runs": 0, "fresh_gate_credit": 0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True)
    parser.add_argument("--mode", choices=("first-step", "second-step"), default="first-step")
    args = parser.parse_args()
    if args.mode == "second-step":
        cases = [check_second_step(q, k) for q in (83, 101) for k in (27, 30)]
        result = {
            "schema": "shared-second-key-identifiability-public-v1",
            "created_utc": datetime.now(timezone.utc).isoformat(),
            "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "status": "POST_FIRST_TARGET_NOT_IDENTIFIABLE_IN_GENERAL",
            "scope": "Public constructions only; no private suite or Eye input read.",
            "cases": cases,
        }
        output = Path(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open("x", encoding="utf-8", newline="\n") as handle:
            json.dump(result, handle, indent=2, sort_keys=True)
            handle.write("\n")
        print(json.dumps({"status": result["status"], "cases": len(cases), "actual_input_runs": 0}))
        return
    # A tiny readable example: the first-symbol equality pattern is different.
    tiny_bank = [[1, 0, 2], [2, 1, 0]]
    tiny_deck = [0, 1, 2]
    tiny_post = move(tiny_deck, tiny_bank[0])
    tiny_alternative = move(tiny_post, inverse(tiny_bank[1]))
    assert tiny_alternative == [2, 0, 1]
    assert emit(tiny_deck, tiny_bank, [0, 1]) == [1, 2]
    assert emit(tiny_alternative, tiny_bank, [1, 1]) == [1, 2]
    cases = [check_case("affine", q, k) for q in (83, 101) for k in (27, 30)]
    cases += [check_case("prefix", 83, k) for k in (27, 30)]
    source = Path(__file__).read_bytes()
    result = {
        "schema": "shared-first-key-identifiability-public-v1",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "source_sha256": hashlib.sha256(source).hexdigest(),
        "status": "EXACT_RESET_AMBIGUITY_DEMONSTRATED",
        "scope": "Public constructions only; no private suite or Eye input read.",
        "tiny_example": {"original_deck": tiny_deck,
                         "alternative_deck": tiny_alternative,
                         "original_plaintext": [0, 1],
                         "alternative_plaintext": [1, 1], "ciphertext": [1, 2]},
        "cases": cases,
    }
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(result, handle, indent=2, sort_keys=True)
        handle.write("\n")
    print(json.dumps({"status": result["status"], "cases": len(cases),
                      "reset_keys": sum(c["actions"] for c in cases),
                      "actual_input_runs": 0}))


if __name__ == "__main__":
    main()
