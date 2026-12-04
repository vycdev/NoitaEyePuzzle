"""Follow-up A. Shortened clock distance and protected-head palette census."""

import itertools
import time
from collections import Counter

from check import replay, verify_frame
from clock import BULK, OUT, frame, gear, gear_audit, search


def schedule(length, key):
    delta, phases = key
    return [
        (gear.BASE[t % gear.HALF]
         + (delta if t % gear.PERIOD >= gear.HALF and t % gear.HALF in phases else 0))
        % gear.MOD for t in range(length)
    ]


def realized_distance(left_key, right_key):
    packet, left, right = [], [], []
    palette = sorted(gear.PALETTES["EN"])
    for length in frame.PAYLOAD:
        cipher, a, b = [66], [], []
        for x, y in zip(schedule(length, left_key), schedule(length, right_key)):
            possible = sorted({(x + char) % 83 for char in palette}
                              & {(y + char) % 83 for char in palette})
            rank = next(rank for rank in possible if rank != cipher[-1])
            cipher.append(rank)
            a.append((rank - x) % 83)
            b.append((rank - y) % 83)
        packet.append(cipher)
        left.append(a)
        right.append(b)
    verify_frame(packet)
    assert replay(left, left_key) == replay(right, right_key) == packet
    return {
        "keys": [left_key, right_key], "changed": frame.hamming(left, right),
        "cipher_sha256": gear.digest(gear.dumps(packet)),
        "internal_indicators": sum(body[1:].count(66) for body in packet),
    }


def internal66():
    key = [1, [0, 1, 2, 3]]
    packet, text = [], []
    for ordinal, length in enumerate(frame.PAYLOAD):
        cipher, plain = [66], []
        for t, shift in enumerate(schedule(length, key)):
            options = {(shift + p) % 83 for p in gear.PALETTES["EN"]} - {cipher[-1]}
            rank = 66 if (ordinal, t) == (0, 15) else min(options)
            assert rank in options
            cipher.append(rank)
            plain.append((rank - shift) % 83)
        packet.append(cipher)
        text.append(plain)
    verify_frame(packet)
    assert packet[0][16] == 66 and replay(text, key) == packet
    assert gear_audit.inverse([body[1:] for body in packet], dict.fromkeys(key[1], key[0])) == text
    assert text[0][15] == 29
    return {"body": gear.BODIES[0], "framed_index": 16, "rank": 66, "plaintext_rank": 29}


def distance_proof():
    counts = [sum(max(0, 1 + (length - 1 - gear.HALF - phase) // gear.PERIOD)
                  for length in frame.PAYLOAD) for phase in range(gear.HALF)]
    literal = Counter(phase for length in frame.PAYLOAD
                      for bank, phase, _ in gear_audit.clock(length) if bank)
    assert counts == [literal[r] for r in range(gear.HALF)]
    weights = [0] * (1 << gear.HALF)
    for mask in range(1, len(weights)):
        first = mask & -mask
        weights[mask] = weights[mask ^ first] + counts[first.bit_length() - 1]
    min_eq = (2 * sum(counts), None, None)
    min_ne = (2 * sum(counts), None, None)
    pairs = 0
    for (p, mask), (q, other) in itertools.combinations_with_replacement(gear.SUBSETS, 2):
        pairs += 1
        if mask != other and weights[mask ^ other] < min_eq[0]:
            min_eq = weights[mask ^ other], p, q
        if weights[mask | other] < min_ne[0]:
            min_ne = weights[mask | other], p, q
    low = sorted(counts)
    assert min_eq[0] == sum(low[:2]) and min_ne[0] == sum(low[:gear.DOSE])
    equal = realized_distance([1, min_eq[1]], [1, min_eq[2]])
    distinct = realized_distance([1, min_ne[1]], [2, min_ne[2]])
    assert equal["changed"] == min_eq[0] and distinct["changed"] == min_ne[0]
    return {"phase_counts": counts, "subset_pairs_including_equal": pairs,
            "equal_offset": equal, "different_offset": distinct,
            "internal_indicator_check": internal66()}


def prefix_census(packet):
    arithmetic = [body[1:] for body in packet]
    sizes = (23, 24, 47, max(frame.PAYLOAD))
    counts = {}
    for size in sizes:
        bodies = [body[:size] for body in arithmetic]
        baseline = search.unclock(bodies)
        bins = gear_audit.grouped(bodies)
        per_language = {}
        for language, palette in gear.PALETTES.items():
            bounds = search.phase_masks(search.palette_domains(baseline, palette))
            fast = {(delta, phases) for delta in range(1, gear.MOD)
                    for phases, mask in gear.SUBSETS if search.permitted(mask, delta, bounds)}
            independently = gear_audit.independent_census(bins, palette, exhaustive=True)
            assert fast == independently
            per_language[language] = len(fast)
        counts[size] = per_language
    return counts


def violations(packet, key, language):
    palette = gear.PALETTES[language]
    violations_by_kind = Counter()
    first = None
    for label, body in zip(gear.BODIES, packet):
        for t, (rank, shift) in enumerate(zip(body[1:], schedule(len(body) - 1, key))):
            if (rank - shift) % gear.MOD in palette:
                continue
            if t % gear.PERIOD < gear.HALF:
                region = "first-half"
            else:
                region = "shifted-second-half" if t % gear.HALF in key[1] else "unshifted-second-half"
            violations_by_kind[region] += 1
            if first is None:
                first = [label, t + 1, region]
    return {"counts": violations_by_kind, "first_in_body_order": first}


def main():
    started = gear.utc()
    cpu_start = time.process_time()
    distance = distance_proof()
    cases = gear.read(BULK / "development_cases.json")
    parents = {(case["language"], case["ordinal"]): case for case in cases.values()
               if case["kind"] == "plant"}
    rows = {}
    for ticket, case in sorted(cases.items()):
        lang, kind = case["language"], case["kind"]
        parent = parents[lang, case["ordinal"]]
        rows[ticket] = {
            "language": lang, "kind": kind, "counts_by_prefix": prefix_census(case["cipher"]),
            "violations_with_parent_key": violations(case["cipher"], parent["key"], lang),
        }
    gear.write(OUT / "geometry.json", {
        "started": started, "finished": gear.utc(), "cpu_seconds": time.process_time() - cpu_start,
        "distance": distance, "development_packets": rows,
    })
    print(distance)


if __name__ == "__main__":
    main()
