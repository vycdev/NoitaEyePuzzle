"""Necessary bounds for a deck's moving hold; no plaintext motif assumptions.

At each event emit D[p], swap positions p and h, then move each old
position x to B[x]. B is any permutation, and selecting p=h is forbidden.
All events tested here share B, h and a plaintext coordinate codebook, but
the initial decks may differ. This is a model exclusion, not a decoder.
"""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path
import hashlib
import json
import random

ROOT = Path(__file__).resolve().parents[1]


def repeat_witnesses(sequences):
    result = defaultdict(list)
    for name, seq in sequences.items():
        last = {}
        for i, card in enumerate(seq):
            if card in last:
                result[i - last[card]].append({"message": name, "previous": last[card],
                                               "current": i, "card": card})
            last[card] = i
    return dict(sorted(result.items()))


def cycle_bound(sequences, size):
    gaps = repeat_witnesses(sequences)
    candidates = []
    for length in range(1, size + 1):
        short = [d for d in gaps if d < length]
        candidate = {"hold_cycle_length": length,
                     "impossible_for_any_codebook": length in gaps,
                     "common_plaintext_coordinate_count_at_least": len(short),
                     "distinct_short_gaps": short,
                     "short_gap_witnesses": [gaps[d][0] | {"gap": d} for d in short]}
        if length in gaps:
            candidate["forbidden_return_witness"] = gaps[length][0] | {"gap": length}
        candidates.append(candidate)
    moving = [c for c in candidates if c["hold_cycle_length"] != 1
              and not c["impossible_for_any_codebook"]]
    return {"gap_counts": {str(d): len(w) for d, w in gaps.items()},
            "candidates": candidates,
            "admissible_hold_cycle_lengths": [c["hold_cycle_length"] for c in candidates
                                              if not c["impossible_for_any_codebook"]],
            "moving_hold_alphabet_lower_bound": min(
                (c["common_plaintext_coordinate_count_at_least"] for c in moving), default=None)}


def encode(plaintext, base, hold, initial):
    n = len(base)
    assert sorted(base) == sorted(initial) == list(range(n))
    deck, out = initial.copy(), []
    for p in plaintext:
        assert p != hold
        out.append(deck[p])
        deck[p], deck[hold] = deck[hold], deck[p]
        after = [None] * n
        for old, new in enumerate(base):
            after[new] = deck[old]
        deck = after
    return out


def hold_orbit(base, hold):
    orbit = [hold]
    while base[orbit[-1]] != hold:
        orbit.append(base[orbit[-1]])
    return orbit


def controls():
    rng = random.Random(8301003)
    cases = 0
    for size in [7, 17, 31, 83]:
        for length in range(1, size + 1):
            hold = rng.randrange(size)
            other = [x for x in range(size) if x != hold]
            rng.shuffle(other)
            orbit = [hold, *other[:length - 1]]
            base = list(range(size))
            for a, b in zip(orbit, orbit[1:] + orbit[:1]):
                base[a] = b
            remaining = other[length - 1:]
            shuffled = remaining.copy()
            rng.shuffle(shuffled)
            for a, b in zip(remaining, shuffled):
                base[a] = b
            codebook = rng.sample(other, min(26, size - 1))
            sequences = {}
            plaintexts = {}
            for m in range(3):
                initial = list(range(size))
                rng.shuffle(initial)
                plaintext = [rng.choice(codebook) for _ in range(180)]
                plaintexts[str(m)] = plaintext
                sequences[str(m)] = encode(plaintext, base, hold, initial)
            # Check the actual coordinate identity, independently of counts.
            for gap, witnesses in repeat_witnesses(sequences).items():
                assert gap != length
                if gap < length:
                    for w in witnesses:
                        assert plaintexts[w["message"]][w["current"]] == orbit[gap]
            candidate = cycle_bound(sequences, size)["candidates"][length - 1]
            assert not candidate["impossible_for_any_codebook"]
            assert candidate["common_plaintext_coordinate_count_at_least"] <= len(codebook)
            reverse = {n: seq[::-1] for n, seq in sequences.items()}
            assert cycle_bound(reverse, size)["gap_counts"] == cycle_bound(sequences, size)["gap_counts"]
            cases += 1
    # A known gap-2 repeat forbids a two-cycle and forces one code at L>2.
    fixture = cycle_bound({"test": [0, 1, 0]}, 3)
    assert fixture["candidates"][1]["impossible_for_any_codebook"]
    assert fixture["candidates"][2]["common_plaintext_coordinate_count_at_least"] == 1
    return {"planted_cases": cases, "independent_initial_decks": True,
            "actual_short_gap_coordinates_verified": True,
            "all_planted_hold_cycles_accepted": True,
            "gap_counts_reverse_invariant": True,
            "known_forbidden_cycle_control": True}


def main():
    path = ROOT / "data/derived/messages.json"
    corpus = json.loads(path.read_text("utf-8"))["messages"]
    result = {"status": "NECESSARY DECK ORBIT BOUND; no Eye decoder",
              "model": "emit D[p]; swap D[p],D[h]; move old x to B[x]; arbitrary B; p!=h",
              "assumptions": ["One common B and h across the tested stream events.",
                              "One common set of plaintext coordinates at all tested positions.",
                              "Initial decks may differ; no equal-plaintext motifs are assumed.",
                              "Ciphertext read in the orthodox order or its complete reversal."],
              "proof": ["After emitting card c at s, it occupies B(h) before event s+1.",
                        "Until the next occurrence of c, selection cannot move c. It also cannot be involuntarily swapped before it returns to h.",
                        "If h has cycle length L, any consecutive repeat gap d<L has p_(s+d)=B^d(h). These are distinct positions for distinct d.",
                        "A consecutive repeat at gap L would select c at h, which is forbidden. Thus every observed gap L rejects that hold cycle."],
              "sha256_corpus": hashlib.sha256(path.read_bytes()).hexdigest(),
              "controls": controls(), "reading_policies": {}}
    for policy, skip in [("marker_separate", 1), ("marker_in_cipher", 0)]:
        seqs = {n: m["values"][skip:] for n, m in corpus.items()}
        audit = cycle_bound(seqs, 83)
        audit["position_offset_to_original"] = skip
        audit["per_message_gap_count_below_37"] = {
            n: len([d for d in repeat_witnesses({n: seq}) if d < 37])
            for n, seq in seqs.items()}
        result["reading_policies"][policy] = audit
    result["limits"] = ["A fixed hold L=1 remains open under this bound.",
                        "A larger or message-specific plaintext codebook can evade the pooled alphabet bound.",
                        "Different B/h by message, symbol-driven updates, extra swaps and alternative deck readouts are outside the model.",
                        "Different traversal, interleaving, resets within a message, or non-text units require new tests."]
    (ROOT / "results/deck_orbit_bound.json").write_text(json.dumps(result, indent=2) + "\n", "utf-8", newline="\n")
    print(json.dumps({"controls": result["controls"], "policies": {
        name: {k: audit[k] for k in ["admissible_hold_cycle_lengths", "moving_hold_alphabet_lower_bound"]}
        for name, audit in result["reading_policies"].items()}}, indent=2))


if __name__ == "__main__":
    main()
