"""Exact short-return reachability for declared adjacent-swap rank codebooks.

This is independent of an initial order, plaintext motifs, and solver timeouts.
Passing reachability supplies neither a deck key nor a plaintext sequence.
"""
from __future__ import annotations

from itertools import product
from pathlib import Path
import hashlib
import json
import random

import affine_action_probe as source

ROOT = Path(__file__).resolve().parents[1]


def shift_target(z, q, size):
    assert q != z
    rotated = (z - q) % size
    assert rotated != 0
    return 0 if rotated == 1 else rotated


def reachable_returns(codebook, size, maximum):
    book = set(codebook) - {1}
    assert book and all(0 <= q < size for q in book)
    live = {1: []}
    rows = []
    for gap in range(1, maximum + 1):
        final = sorted(set(live) & book)
        witnesses = {str(z): live[z] + [z] for z in final}
        rows.append({"gap": gap, "intermediate_target_positions": sorted(live),
                     "possible_last_rank": final, "possible": bool(final),
                     "one_rank_word_per_last_rank": witnesses})
        after = {}
        for z, path in live.items():
            for q in sorted(book):
                if q != z:
                    after.setdefault(shift_target(z, q, size), path + [q])
        live = after
    return rows


def literal_first_return(word, size):
    # State immediately after the target card was emitted: its slot is 1.
    deck = list(range(size))
    for gap, q in enumerate(word, 1):
        selected = deck[q]
        deck = deck[q:] + deck[:q]
        deck[0], deck[1] = deck[1], deck[0]
        if selected == 1:
            return gap
    return None


def controls():
    rng = random.Random(8320001)
    comparisons, witness_checks = 0, 0
    for size in [3, 5, 7]:
        for serial in range(20):
            book = sorted(rng.sample([q for q in range(size) if q != 1], 1 + serial % (size - 1)))
            rows = reachable_returns(book, size, 4)
            for row in rows:
                actual = {word[-1] for word in product(book, repeat=row["gap"])
                          if literal_first_return(word, size) == row["gap"]}
                assert actual == set(row["possible_last_rank"])
                comparisons += 1
                for word in row["one_rank_word_per_last_rank"].values():
                    assert literal_first_return(word, size) == row["gap"]
                    witness_checks += 1
    # Check arbitrary long real histories, including code1 at the first event.
    histories, return_checks = 0, 0
    for size in [11, 83]:
        for serial in range(30):
            book = rng.sample([q for q in range(size) if q != 1], min(27, size - 1))
            deck = list(range(size))
            rng.shuffle(deck)
            ranks = [rng.randrange(size)] + [rng.choice(book) for _ in range(149)]
            cipher = []
            for q in ranks:
                cipher.append(deck[q])
                deck = deck[q:] + deck[:q]
                deck[0], deck[1] = deck[1], deck[0]
            rows = reachable_returns(book, size, len(cipher))
            last = {}
            for t, card in enumerate(cipher):
                if card in last:
                    s = last[card]
                    z = 1
                    for q in ranks[s + 1:t]:
                        assert q != z
                        z = shift_target(z, q, size)
                    assert ranks[t] == z
                    assert rows[t - s - 1]["possible"]
                    return_checks += 1
                last[card] = t
            histories += 1
    return {"seed": 8320001, "tiny_exhaustive_gap_comparisons": comparisons,
            "tiny_literal_witness_checks": witness_checks, "random_full_deck_histories": histories,
            "actual_consecutive_return_rank_paths_checked": return_checks}


def main():
    sequences, _ = source.load_contexts()
    witnesses = {}
    for name, seq in sequences.items():
        last = {}
        for t, card in enumerate(seq[1:]):
            if card in last:
                gap = t - last[card]
                witnesses.setdefault(gap, {"message": name, "body_indices": [last[card], t], "card": card})
            last[card] = t
    # These are frozen representation families, never codebooks fitted to Eye.
    books = {
        "contiguous_english27": list(range(27)),
        "contiguous_finnish30": list(range(30)),
        "ASCII32_uppercase_and_space": [0] + list(range(33, 59)),
        "raw_ASCII_uppercase_and_space_mod83": sorted({32} | {ord(c) % 83 for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"}),
    }
    audits = []
    for name, book in books.items():
        rows = reachable_returns(book, 83, max(witnesses))
        impossible = [row["gap"] for row in rows if row["gap"] in witnesses and not row["possible"]]
        # One literal word verifies each reachable layer; the full endpoint
        # set is retained, without redundantly printing83 long words/layer.
        for row in rows:
            words = row.pop("one_rank_word_per_last_rank")
            row["one_possible_rank_word"] = next(iter(words.values()), None)
            if row["one_possible_rank_word"] is not None:
                assert literal_first_return(row["one_possible_rank_word"], 83) == row["gap"]
        audits.append({"family": name, "allowed_rank_codebook": book,
                       "rank1_at_first_event_only": 1 in book,
                       "return_reachability": rows, "observed_impossible_gaps": impossible,
                       "conditional_family_exclusion": bool(impossible),
                       "first_ciphertext_counterexample": witnesses[impossible[0]] if impossible else None})
    assert audits[0]["conditional_family_exclusion"] and 3 in audits[0]["observed_impossible_gaps"]
    result = {"status": "DECLARED ADJACENT-RANK CODEBOOK REACHABILITY; no Eye decoder",
              "model": "Emit selected rank, rotate it to top, then swap top and successor; common rank codebook, arbitrary independent initial decks.",
              "corpus_sha256": hashlib.sha256((ROOT / "data/derived/messages.json").read_bytes()).hexdigest(),
              "marker_policy": "separate; indices in artifact omit leading marker",
              "scope": "Necessary return words only; plaintext correspondences and initial order are not assumed.",
              "control_checks": controls(), "observed_gap_witnesses": witnesses, "families": audits,
              "limits": ["A passing return graph does not establish simultaneous consistency or recover an initial order.",
                         "These specified character-to-rank assignments exclude no unknown scrambled rank codebook."]}
    (ROOT / "results/adjacent_codebook_probe.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"families": [{"name": r["family"], "impossible_gaps": r["observed_impossible_gaps"]} for r in audits],
                      "controls": result["control_checks"]}))


if __name__ == "__main__":
    main()
