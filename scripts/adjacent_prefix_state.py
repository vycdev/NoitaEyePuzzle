"""Exact end-of-common-prefix state framing and ciphertext-only reversal.

This script proves a representation and materializes truth-free inputs.
It runs no Eye inference or native search. Supplied control states are known
positive-control truth, not recovered states or keys.
"""
from __future__ import annotations

from itertools import permutations, product
from pathlib import Path
import hashlib
import json
import random

import adjacent_lazy_decoder as base
import adjacent_rotation_bv as registry

ROOT = Path(__file__).resolve().parents[1]
TRIO = ("east1", "west1", "east2")
SMALL_Q = (0, 2, 4, 7)


def forward(deck, rank):
    moved = list(deck[rank:]) + list(deck[:rank])
    moved[0], moved[1] = moved[1], moved[0]
    return moved


def reverse_event(after, current, previous):
    """Undo one event, using the prior emitted card's post-event slot1."""
    n = len(after)
    assert n >= 2 and sorted(after) == list(range(n))
    assert after[1] == current
    rotated = list(after)
    rotated[0], rotated[1] = rotated[1], rotated[0]
    rank = (1 - rotated.index(previous)) % n
    before = rotated[-rank:] + rotated[:-rank] if rank else rotated
    assert before[1] == previous and before[rank] == current
    assert forward(before, rank) == list(after)
    return before, rank


def reverse_prefix(after_prefix, ciphertext_prefix):
    assert ciphertext_prefix and after_prefix[1] == ciphertext_prefix[-1]
    deck = list(after_prefix)
    ranks = [None] * len(ciphertext_prefix)
    for event in range(len(ciphertext_prefix)-1, 0, -1):
        deck, ranks[event] = reverse_event(deck, ciphertext_prefix[event],
                                           ciphertext_prefix[event-1])
    relative_initial = list(deck)
    relative_initial[0], relative_initial[1] = relative_initial[1], relative_initial[0]
    assert relative_initial[0] == ciphertext_prefix[0]
    return {"relative_initial_order": relative_initial,
            "prefix_ranks_after_first": ranks[1:],
            "first_rank_is_free_initial_head": True}


def common_prefix(cipher, names):
    sequences = [cipher[name] for name in names]
    prefix = []
    for column in zip(*sequences):
        if len(set(column)) != 1:
            break
        prefix.append(column[0])
    return prefix


def rebase_windows(specs, names, cut):
    kept, discarded = [], 0
    names = set(names)
    for spec in specs:
        (a, ai), (b, bi) = spec["reference"], spec["other"]
        if a not in names or b not in names:
            discarded += spec["length"]
            continue
        # The retained last-prefix event is a virtual normalization anchor.
        # Its selector cannot constrain this weaker suffix-only inference.
        start = max(0, cut + 1 - ai, cut + 1 - bi)
        if start >= spec["length"]:
            discarded += spec["length"]
            continue
        length = spec["length"] - start
        kept.append({"reference": [a, ai + start - cut],
                     "other": [b, bi + start - cut], "length": length})
        discarded += start
    return kept, discarded


def projected_input(cipher, specs, n, allowed, names=TRIO, node_limit=100000):
    prefix = common_prefix(cipher, names)
    assert prefix, "A shared final-prefix output is required"
    cut = len(prefix)-1
    windows, discarded = rebase_windows(specs, names, cut)
    instance = {"size": n, "allowed_ranks": sorted(set(allowed)),
                "ciphertext": {name: list(cipher[name][cut:]) for name in names},
                "windows": windows, "normalize_common_first": True,
                "node_limit": node_limit, "solution_limit": 1}
    return {"public_instance": instance,
            "original_training_names": list(names),
            "original_shared_ciphertext_prefix": prefix,
            "original_prefix_length": len(prefix), "cut": cut,
            "retained_suffix_events_including_virtual_anchor": sum(map(len, instance["ciphertext"].values())),
            "observed_card_labels": len({c for seq in instance["ciphertext"].values() for c in seq}),
            "retained_equality_columns": sum(s["length"] for s in windows),
            "discarded_equality_columns": discarded,
            "known_initial_or_postprefix_key_supplied_to_inference": False,
            "numeric_plaintext_supplied_to_inference": False,
            "scope": "A weaker suffix-state problem. A candidate must reverse and validate the original prefix and every original training constraint before being promoted."}


def reverse_controls():
    cases = events = free_heads = 0
    for n in (3, 4, 5):
        for initial in permutations(range(n)):
            for word in product(range(n), repeat=4):
                deck, cipher, states = list(initial), [], [list(initial)]
                for rank in word:
                    cipher.append(deck[rank])
                    deck = forward(deck, rank)
                    states.append(deck)
                current = deck
                for event in range(3, 0, -1):
                    current, rank = reverse_event(current, cipher[event], cipher[event-1])
                    assert current == states[event] and rank == word[event]
                    events += 1
                recovered = reverse_prefix(deck, cipher)
                at = initial.index(cipher[0])
                expected = list(initial[at:] + initial[:at])
                assert recovered["relative_initial_order"] == expected
                assert recovered["prefix_ranks_after_first"] == list(word[1:])
                for first in range(n):
                    key = expected[-first:] + expected[:-first] if first else expected
                    assert forward(key, first) == states[1]
                    free_heads += 1
                cases += 1
    rng = random.Random(8306601)
    random_events = 0
    for n in (11, 83):
        for serial in range(20):
            deck = list(range(n)); rng.shuffle(deck)
            previous = deck[rng.randrange(n)]
            # A genuine post-emission state with the previous card at slot1.
            at = deck.index(previous)
            deck = forward(deck, at)
            for _ in range(80):
                rank = rng.randrange(n)
                current = deck[rank]
                after = forward(deck, rank)
                before, recovered = reverse_event(after, current, previous)
                assert before == deck and recovered == rank
                previous, deck = current, after
                random_events += 1
    return {"exhaustive_initial_key_four_rank_words": cases,
            "exhaustive_reverse_events": events,
            "all_initial_heads_checked": free_heads,
            "random_N11_N83_events": random_events,
            "rank1_and_consecutive_equal_ciphertext_included": True}


def small_fixture():
    rng = random.Random(8306602)
    key = list(range(11)); rng.shuffle(key)
    prefix = [rng.choice(SMALL_Q) for _ in range(8)]
    plain = {name: prefix + [first] + [rng.choice(SMALL_Q) for _ in range(20)]
             for name, first in zip(TRIO, (0, 2, 4))}
    plain["west1"][13:16] = plain["east1"][15:18]
    return {"size": 11, "seed": 8306602, "declared_frozen_prior": list(SMALL_Q),
            "initial_order": key, "plaintext_positions": plain,
            "ciphertext": {name: registry.encode(seq, key) for name, seq in plain.items()},
            "specs": [{"reference": ["east1", 15], "other": ["west1", 13], "length": 3}]}


def positive_case(plant, names):
    n, allowed = plant["size"], plant.get("declared_frozen_prior", base.FROZEN_ASCII)
    cipher, specs = plant["ciphertext"], plant["specs"]
    projection = projected_input(cipher, specs, n, allowed, names)
    prefix = projection["original_shared_ciphertext_prefix"]
    cut = projection["cut"]
    name = names[0]
    post = list(plant["initial_order"])
    for rank, card in zip(plant["plaintext_positions"][name][:cut+1], prefix):
        assert post[rank] == card
        post = forward(post, rank)
    anchor_key = list(post)
    anchor_key[0], anchor_key[1] = anchor_key[1], anchor_key[0]
    assert anchor_key[0] == prefix[-1]
    projected = projection["public_instance"]
    restored = reverse_prefix(post, prefix)
    original = list(plant["initial_order"])
    at = original.index(prefix[0])
    assert restored["relative_initial_order"] == original[at:] + original[:at]
    assert restored["prefix_ranks_after_first"] == plant["plaintext_positions"][name][1:cut+1]
    emissions = 0
    for first in allowed:
        key = anchor_key[-first:] + anchor_key[:-first] if first else anchor_key
        ranks = {name: registry.decode(seq, key) for name, seq in projected["ciphertext"].items()}
        assert registry.satisfies(ranks, projected["windows"], None, allowed)
        for selected in names:
            assert ranks[selected][0] == first
            assert ranks[selected][1:] == plant["plaintext_positions"][selected][cut+1:]
            assert registry.encode(ranks[selected], key) == projected["ciphertext"][selected]
            emissions += len(ranks[selected])
    return {"size": n, "source_seed": plant["seed"],
            "postprefix_control_state_supplied_for_proof_only": True,
            "postprefix_state_not_recovered": True,
            "true_initial_cycle_reconstructed_from_control_state": True,
            "initial_head_not_recovered": True,
            "all_compatible_first_heads_replayed_events": emissions,
            "projection": projection}


def main():
    small = small_fixture()
    plant = registry.load_case("plant", codebook_prior="ascii32-upper-space", match_prefixes=True)
    eye = registry.load_case("eye", codebook_prior="ascii32-upper-space")
    result = {"controls": reverse_controls(),
              "positive_state_framings": [positive_case(small, TRIO), positive_case(plant, TRIO)],
              "eye_projection_metadata": {k: v for k, v in projected_input(
                  eye["ciphertext"], eye["specs"], 83, base.FROZEN_ASCII).items()
                  if k != "public_instance"},
              "eye_inference_attempted": False, "native_search_attempted": False,
              "recovered_eye_key_or_plaintext": False,
              "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "corpus_sha256": hashlib.sha256((ROOT / "data/derived/messages.json").read_bytes()).hexdigest()}
    base.save_json(ROOT / "results/adjacent_prefix_state.json", result)
    print(json.dumps({"controls": result["controls"],
                      "plant_prefix_length": result["positive_state_framings"][1]["projection"]["original_prefix_length"],
                      "plant_truncated_labels": result["positive_state_framings"][1]["projection"]["observed_card_labels"],
                      "eye_inference_attempted": False}))


if __name__ == "__main__":
    main()
