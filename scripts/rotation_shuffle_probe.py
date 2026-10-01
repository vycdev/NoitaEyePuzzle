"""Finite rotate-to-selected then fixed-shuffle GAK decoder screen.

This is a complete reversible mechanism with finitely declared source orders
and fixed shuffles. A low-support fit alone would not identify natural text.
Unknown initial orders or arbitrary fixed shuffles remain outside this screen.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]
SIZE = 83


def inverse(permutation):
    result = [None] * len(permutation)
    for i, p in enumerate(permutation):
        result[p] = i
    return result


def initial_orders():
    result = {"numeric": list(range(SIZE)), "numeric_reverse": list(range(SIZE-1, -1, -1))}
    for word in ("NOITA", "MAGICK", "BDMAGICK", "FINNISH"):
        key = list(dict.fromkeys(ord(c)-32 for c in word))
        assert all(0 <= x < SIZE for x in key)
        result["ASCII32_first_occurrence_"+word] = key + [x for x in range(SIZE) if x not in key]
    assert len({tuple(v) for v in result.values()}) == len(result)
    return result


def fixed_shuffles():
    """new_deck[i]=rotated_deck[B[i]], independently of selected rank."""
    result, seen = {}, set()
    def add(name, p):
        assert sorted(p) == list(range(SIZE))
        if tuple(p) not in seen:
            seen.add(tuple(p))
            result[name] = p
    add("identity", list(range(SIZE)))
    for distance in range(1, SIZE):
        p = list(range(SIZE))
        p[0], p[distance] = p[distance], p[0]
        add(f"swap_top_{distance}", p)
        p = list(range(1, SIZE))
        p.insert(distance, 0)
        add(f"move_top_to_{distance}", p)
    for distance in range(2, SIZE):
        p = list(range(SIZE))
        p.pop(1)
        p.insert(distance, 1)
        add(f"move_second_to_{distance}", p)
    add("reverse", list(range(SIZE-1, -1, -1)))
    for cut in (41, 42):
        for first in (0, 1):
            halves = [list(range(cut)), list(range(cut, SIZE))]
            p = []
            for i in range(max(map(len, halves))):
                for side in (first, 1-first):
                    if i < len(halves[side]):
                        p.append(halves[side][i])
            add(f"interleave_cut{cut}_first{first}", p)
            add(f"inverse_interleave_cut{cut}_first{first}", inverse(p))
    for first_front in (False, True):
        p = []
        for i in range(SIZE):
            if bool(i % 2) == first_front:
                p.insert(0, i)
            else:
                p.append(i)
        add(f"alternating_front_back_{int(first_front)}", p)
        add(f"inverse_alternating_front_back_{int(first_front)}", inverse(p))
    for multiplier in range(1, SIZE):
        add(f"mod83_multiply_{multiplier}", [(multiplier*i) % SIZE for i in range(SIZE)])
    return result


def encode(plain, initial, shuffle):
    deck, output = list(initial), []
    for rank in plain:
        output.append(deck[rank])
        deck = [deck[(rank+i) % SIZE] for i in shuffle]
    return output


def decode(cipher, initial, shuffle):
    deck, output = list(initial), []
    for card in cipher:
        rank = deck.index(card)
        output.append(rank)
        deck = [deck[(rank+i) % SIZE] for i in shuffle]
    return output


def materialized_decode(cipher, initial, shuffle):
    """Separate rotate/snapshot implementation for independent replay."""
    deck, output = list(initial), []
    for card in cipher:
        rank = next(i for i, value in enumerate(deck) if value == card)
        output.append(rank)
        rotated = deck[rank:] + deck[:rank]
        deck = [rotated[i] for i in shuffle]
    return output


def screen(cipher, orders, shuffles, limit):
    rows, survivors = [], []
    # All positions are decoded. No prefix early stop or statistical optimizer.
    for order_name, initial in orders.items():
        for shuffle_name, shuffle in shuffles.items():
            plain = {n: decode(s, initial, shuffle) for n, s in cipher.items()}
            support = sorted({p for s in plain.values() for p in s})
            tail_support = {p for s in plain.values() for p in s[1:]}
            row = {"initial_order": order_name, "fixed_shuffle": shuffle_name,
                   "support_size": len(support), "support_after_first_size": len(tail_support)}
            rows.append(row)
            if len(support) <= limit:
                survivors.append({**row, "plaintext_positions": plain, "support": support})
    rows.sort(key=lambda r: (r["support_size"], r["initial_order"], r["fixed_shuffle"]))
    return rows, survivors


def controls(lengths, orders, shuffles):
    rng = random.Random(8302801)
    checks, selected = 0, []
    for order_name, shuffle_name in (("numeric", "swap_top_17"),
                                     ("numeric_reverse", "move_second_to_41"),
                                     ("ASCII32_first_occurrence_NOITA", "inverse_interleave_cut41_first0")):
        initial, shuffle = orders[order_name], shuffles[shuffle_name]
        # The emitted card is at this rank after the fixed shuffle.
        forbidden = shuffle.index(0)
        codes = rng.sample([p for p in range(SIZE) if p != forbidden], 27)
        plain = {n: [rng.choice(codes) for _ in range(length)] for n, length in lengths.items()}
        cipher = {n: encode(s, initial, shuffle) for n, s in plain.items()}
        for n in plain:
            assert decode(cipher[n], initial, shuffle) == plain[n]
            assert materialized_decode(cipher[n], initial, shuffle) == plain[n]
            assert encode(decode(cipher[n], initial, shuffle), initial, shuffle) == cipher[n]
            assert all(a != b for a, b in zip(cipher[n], cipher[n][1:]))
            checks += len(plain[n])
        assert len({p for s in plain.values() for p in s}) == 27
        for shift in range(SIZE):
            shifted = initial[shift:] + initial[:shift]
            prefix = cipher[next(iter(cipher))][:12]
            baseline = decode(prefix, initial, shuffle)
            transformed = decode(prefix, shifted, shuffle)
            assert transformed[0] == (baseline[0]-shift) % SIZE
            assert transformed[1:] == baseline[1:]
        # Eight streams fit the declared code set; the ninth is wholly withheld
        # from that support check and must decode to its exact numeric ranks.
        names = list(plain)
        training_support = {p for n in names[:-1] for p in decode(cipher[n], initial, shuffle)}
        heldout = decode(cipher[names[-1]], initial, shuffle)
        assert heldout == plain[names[-1]] and set(heldout) <= training_support
        selected.append({"initial_order": order_name, "fixed_shuffle": shuffle_name,
                         "forbidden_repeat_rank": forbidden, "support": sorted(codes),
                         "withheld_message": names[-1], "withheld_exact_position_count": len(heldout)})
    # Every named shuffle gets a direct roundtrip and distinct-card coverage.
    all_candidates = 0
    for shuffle in shuffles.values():
        initial = list(range(SIZE))
        rng.shuffle(initial)
        plain = [rng.randrange(SIZE) for _ in range(240)]
        cipher = encode(plain, initial, shuffle)
        assert decode(cipher, initial, shuffle) == plain
        assert materialized_decode(cipher, initial, shuffle) == plain
        all_candidates += 1
    return {"seed": 8302801, "known_key_full_nine_stream_position_checks": checks,
            "all_named_shuffle_roundtrips": all_candidates, "known_key_cases": selected,
            "unknown_key_recovery_claimed": False}


def main():
    raw = (ROOT / "data/derived/messages.json").read_bytes()
    data = json.loads(raw)["messages"]
    cipher = {n: m["values"][1:] for n, m in data.items()}
    orders, shuffles = initial_orders(), fixed_shuffles()
    rows, survivors = screen(cipher, orders, shuffles, 35)
    result = {"status": "FINITE ROTATE/FIXED-SHUFFLE DECODER SCREEN; no Eye plaintext claimed",
              "corpus_sha256": hashlib.sha256(raw).hexdigest(), "marker_policy": "separate first symbol; decode entire body",
              "model": "emit selectedrank; rotate selected to index0; apply one common fixed shuffle; common reset",
              "codebook": "arbitrary common set of numeric position codes; no motif equalities",
              "initial_orders": orders, "fixed_shuffles": shuffles, "finite_cases": len(rows),
              "body_symbols_per_case": sum(map(len, cipher.values())), "support_limit": 35,
              "smallest_support": rows[0]["support_size"], "cases": rows, "survivors": survivors,
              "smallest_support_after_first": min(r["support_after_first_size"] for r in rows),
              "initial_rotation_scope": "All cyclic rotations of each declared order give identical decoded ranks after the first body event.",
              "controls": controls({n: len(s) for n, s in cipher.items()}, orders, shuffles),
              "limits": ["Neither keywords nor shuffles are attributed to the Eye author.",
                         "Unknown initial orders, arbitrary fixed permutations and separate resets are outside the screen.",
                         "A support fit alone does not recover a letter codebook or natural-language text."]}
    path = ROOT / "results/rotation_shuffle_probe.json"
    path.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8', newline='\n')
    print(json.dumps({"finite_cases": len(rows), "smallest_support": rows[0]["support_size"],
                      "smallest_support_after_first": result["smallest_support_after_first"],
                      "survivors": len(survivors), "control_position_checks": result["controls"]["known_key_full_nine_stream_position_checks"]}))


if __name__ == '__main__':
    main()
