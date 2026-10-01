"""Check the necessary predecessor anchor for equal permutation-action words.

An output isomorph alone does not prove identical plaintext. All claims here
are conditional on fixed-slot emission after plaintext-dependent permutations.
"""
from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path

import affine_action_probe as source

ROOT = Path(__file__).resolve().parents[1]


def pattern(values):
    labels = {}
    return [labels.setdefault(value, len(labels)) for value in values]


def audit_pair(sequences, spec, omit_entry_action=False):
    an, ai = spec["reference"]
    bn, bi = spec["other"]
    length = spec["length"]
    shift = int(omit_entry_action)
    assert ai + shift > 0 and bi + shift > 0
    left = sequences[an][ai + shift - 1:ai + length]
    right = sequences[bn][bi + shift - 1:bi + length]
    assert len(left) == len(right) == length + 1 - shift
    witnesses = []
    for j in range(len(left)):
        for k in range(j + 1, len(left)):
            if (left[j] == left[k]) != (right[j] == right[k]):
                witnesses.append({"relative_indices": [j + shift - 1, k + shift - 1],
                                  "reference_values": [left[j], left[k]],
                                  "other_values": [right[j], right[k]],
                                  "reference_equal": left[j] == left[k]})
    same = pattern(left) == pattern(right)
    assert same == (not witnesses)
    # Independent bijection check: neither domain nor image can conflict.
    forward, backward = {}, {}
    bijective = True
    for a, b in zip(left, right):
        if (a in forward and forward[a] != b) or (b in backward and backward[b] != a):
            bijective = False
        forward[a], backward[b] = b, a
    assert bijective == same
    return {"spec": spec, "matched_plaintext_relative_columns": [shift, length - 1],
            "anchor_original_indices": [[an, ai + shift - 1], [bn, bi + shift - 1]],
            "anchor_ciphertext": [left[0], right[0]],
            "augmented_ciphertext": [left, right],
            "equality_patterns": [pattern(left), pattern(right)],
            "necessary_isomorphism_passes": same, "contradiction_witnesses": witnesses}


def action_trace(initial, actions, word, slot):
    """Literal decks, pull permutations, then read the fixed slot."""
    deck = list(initial)
    out = [deck[slot]]
    for code in word:
        deck = [deck[old] for old in actions[code]]
        out.append(deck[slot])
    return out, deck


def trajectory_trace(initial, actions, word, slot):
    """Initial-position paths without manipulating a labelled deck."""
    state = list(range(len(initial)))
    out = [initial[slot]]
    for code in word:
        state = [state[actions[code][i]] for i in range(len(initial))]
        out.append(initial[state[slot]])
    return out


def controls():
    rng = random.Random(8319001)
    checked, symbols = 0, 0
    entry_differs_and_external_anchor_fails = 0
    for size in [5, 11, 83]:
        for trial in range(100):
            decks, actions = [], []
            for _ in range(2):
                deck = list(range(size))
                rng.shuffle(deck)
                decks.append(deck)
            for _ in range(7):
                action = list(range(size))
                rng.shuffle(action)
                actions.append(action)
            slot = rng.randrange(size)
            word = [rng.randrange(len(actions)) for _ in range(50)]
            traces = []
            for deck in decks:
                trace, _ = action_trace(deck, actions, word, slot)
                assert trace == trajectory_trace(deck, actions, word, slot)
                traces.append(trace)
            assert pattern(traces[0]) == pattern(traces[1])
            # Different first actions, identical suffix: the entire output
            # window still has an isomorphism, anchored at its first output.
            entries = [0, 1]
            windows, augmented = [], []
            for deck, entry in zip(decks, entries):
                trace, _ = action_trace(deck, actions, [entry] + word, slot)
                assert trace == trajectory_trace(deck, actions, [entry] + word, slot)
                windows.append(trace[1:])
                augmented.append(trace)
            assert pattern(windows[0]) == pattern(windows[1])
            entry_differs_and_external_anchor_fails += pattern(augmented[0]) != pattern(augmented[1])
            checked += 1
            symbols += sum(map(len, traces)) + sum(map(len, augmented))
    assert entry_differs_and_external_anchor_fails > 0
    return {"seed": 8319001, "sizes": [5, 11, 83], "independent_deck_pairs": checked,
            "literal_and_initial_trajectory_symbols": symbols,
            "different_entry_positive_pairs": checked,
            "different_entry_external_anchor_conflicts": entry_differs_and_external_anchor_fails,
            "scope": "Random arbitrary permutations, arbitrary separate entry decks, and fixed emission slots. No Eye plaintext/key is supplied."}


def main():
    sequences, specs = source.load_contexts()
    full = [audit_pair(sequences, spec) for spec in specs]
    suffix = [audit_pair(sequences, spec, True) for spec in specs]
    failed = [i for i, row in enumerate(full) if not row["necessary_isomorphism_passes"]]
    assert failed == [12, 13]
    assert all(row["necessary_isomorphism_passes"] for row in suffix)
    result = {"status": "PLAINTEXT ALIGNMENT ASSUMPTION AUDIT; no Eye solution",
              "model": "Plaintext actions permute a deck; after each action a fixed physical slot emits the ciphertext label.",
              "corpus_sha256": hashlib.sha256((ROOT / "data/derived/messages.json").read_bytes()).hexdigest(),
              "full_word_assumption": full, "suffix_word_assumption": suffix,
              "full_word_conflicting_pair_indices": failed,
              "suffix_equal_action_columns": sum(s["length"] - 1 for s in specs),
              "positive_controls": controls(),
              "conclusions": [
                  "The all-column plaintext-equality assumptions in pairs12/13 conflict with every fixed-emission permutation-action model.",
                  "Omitting each compared first plaintext action passes this necessary test for all14 pairs; that does not establish their plaintext equality.",
                  "For a common conjugated physical action group, the original full L ciphertext map is still necessary when only the final L-1 actions agree: the first output is the predecessor anchor of that suffix.",
                  "Thus existing affine/projective window maps need no pair deletion under the weaker suffix hypothesis, but direct plaintext-code equality solvers must omit each first column."],
              "limits": ["Different emission positions or updates not determined solely by plaintext actions are outside this invariant.",
                         "Passing equality patterns neither identify actions nor decode any message."]}
    output = ROOT / "results/predecessor_anchor_probe.json"
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"full_word_conflicts": failed, "suffix_action_columns": result["suffix_equal_action_columns"],
                      "suffix_pairs_pass": len(suffix), "controls": result["positive_controls"]}))


if __name__ == "__main__":
    main()
