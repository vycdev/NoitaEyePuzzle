"""Audit framing, the complete menu, score, and selected forward witnesses."""

import itertools
import math
from collections import Counter

from clock import controls, frame, frame_audit, gear, gear_audit, search


def replay(text, key):
    delta, changed = key
    gear.validate_key(key)
    packet = []
    for source in text:
        body = [66]
        phase, bank, offset = 0, 0, 0
        for char in source:
            body.append((char + offset + (delta if bank and phase in changed else 0)) % 83)
            offset += gear.INCREMENTS[phase]
            phase += 1
            if phase == len(gear.INCREMENTS):
                phase, bank, offset = 0, 1 - bank, 0
        packet.append(body)
    return packet


def verify_frame(packet):
    assert [len(body) for body in packet] == list(frame.LENGTHS)
    assert all(body[0] == 66 and frame_audit.no_double(body) for body in packet)
    assert all(type(rank) is int and 0 <= rank < 83 for body in packet for rank in body)


def verify_plant(case, books, used):
    plaintext, ciphertext = case["text"], case["cipher"]
    verify_frame(ciphertext)
    assert tuple(map(len, plaintext)) == frame.PAYLOAD
    assert replay(plaintext, case["key"]) == ciphertext
    assert len(case["windows"]) == len(case["source_proposals"]) == len(frame.PAYLOAD)
    language = case["language"]
    for source, window, attempts in zip(plaintext, case["windows"], case["source_proposals"]):
        rune, first, last = window
        assert rune in case["runes"] and 0 <= first < last <= len(books[language][rune])
        assert all(rune != r or last <= a or b <= first for r, a, b in used[language])
        used[language].append(window)
        assert 1 <= attempts <= 256
        assert list(books[language][rune][first:last]) == source
        assert set(source) <= gear.PALETTES[language]


def verify_census(packet, row, scoring, cutoffs, exhaustive=False, truth_key=None):
    verify_frame(packet)
    assert row["status"] == "complete"
    arithmetic = [body[1:] for body in packet]
    bins = gear_audit.grouped(arithmetic)
    expected = {
        language: gear_audit.independent_census(bins, palette, exhaustive=exhaustive)
        for language, palette in gear.PALETTES.items()
    }
    keys = set().union(*expected.values())
    if truth_key is not None:
        keys.add((truth_key[0], tuple(truth_key[1])))
    independently_ranked = gear_audit.check_rotation(arithmetic, row, keys)
    observed = {language: set() for language in gear.PALETTES}
    passing = []
    texts = set()
    for candidate in row["census"]:
        language, key = candidate["language"], candidate["key"]
        delta, phases = key
        pair = delta, tuple(phases)
        assert pair not in observed[language]
        observed[language].add(pair)
        plaintext = gear_audit.inverse(arithmetic, dict.fromkeys(phases, delta))
        assert plaintext == candidate["text"] and replay(plaintext, key) == packet
        assert all(set(body) <= gear.PALETTES[language] for body in plaintext)
        assert candidate["rotation_rank"] == independently_ranked[pair]
        terms = [scoring[language][tuple(body[t - 2:t + 1])]
                 for body in plaintext for t in range(2, len(body))]
        assert len(terms) == frame.TERMS
        assert candidate["score"] == math.fsum(terms) / len(terms)
        texts.add(tuple(map(tuple, plaintext)))
        if cutoffs[language] is None or candidate["score"] >= cutoffs[language]:
            passing.append(candidate)
    assert observed == expected
    passing.sort(key=lambda c: (-c["score"], c["key"][0], tuple(c["key"][1]), c["language"]))
    assert row["offer"] == (passing[0] if passing else None)
    return {
        "distinct_texts": len(texts), "distinct_keys": len(set().union(*expected.values())),
        "palette_counts": {language: len(pairs) for language, pairs in expected.items()},
        "true_rotation_rank": (independently_ranked[(truth_key[0], tuple(truth_key[1]))]
                               if truth_key is not None else None),
    }


def tiny_clock():
    receipts = []
    for q, increments, lengths, dose in ((3, (1, 2), (4, 3), 1),
                                         (5, (2, 1, 3), (6, 2), 2)):
        half = len(increments)
        indicator = q - 1
        palette = set(range(q - 2 if q == 5 else q - 1))
        keys = list(itertools.product(range(1, q), itertools.combinations(range(half), dose)))
        forward_censuses = {}
        term_counts = Counter()
        for word in itertools.product(sorted(palette), repeat=sum(lengths)):
            parts = (word[:lengths[0]], word[lengths[0]:])
            for delta, phases in keys:
                # Literal modular-time formula, independent of the audit running clock.
                framed = tuple((indicator, *(
                    (p + sum(increments[:t % half])
                     + (delta if t % (2 * half) >= half and t % half in phases else 0)) % q
                    for t, p in enumerate(part))) for part in parts)
                if any(a == b for body in framed for a, b in zip(body, body[1:])):
                    continue
                forward_censuses.setdefault(framed, set()).add((delta, phases))
                term_counts["forward_witnesses"] += 1
        for word in itertools.product(range(q), repeat=sum(lengths)):
            parts = (word[:lengths[0]], word[lengths[0]:])
            framed = tuple((indicator, *part) for part in parts)
            if any(a == b for body in framed for a, b in zip(body, body[1:])):
                continue
            expected = forward_censuses.get(framed, set())
            bins = gear_audit.grouped(parts, increments, q)
            assert gear_audit.independent_census(bins, palette, half, q, dose) == expected
            assert gear_audit.independent_census(bins, palette, half, q, dose,
                                                 exhaustive=True) == expected
            baseline = [[(value - sum(increments[:t % half])) % q
                         for t, value in enumerate(body)] for body in parts]
            domains = search.palette_domains(baseline, palette, half, q)
            bounds = search.phase_masks(domains, half, q)
            allowed = {(d, ps) for d, ps in keys
                       if search.permitted(sum(1 << p for p in ps), d, bounds)}
            assert allowed == expected
            term_counts["valid_censuses"] += 1
            term_counts["nonempty_censuses"] += bool(expected)
            term_counts["ambiguous_censuses"] += len(expected) > 1
        receipts.append({"field": q, "half": half, "dose": dose, **term_counts})
    return receipts


def tiny_euler():
    receipts = []
    for length in range(1, 9):
        trails = [trail for trail in itertools.product(range(3), repeat=length)
                  if frame_audit.no_double(trail)]
        signatures = [(p[0], p[-1], tuple(sorted(frame_audit.edge_counts(p).items())))
                      for p in trails]
        counts = Counter(signatures)
        for path, signature in zip(trails, signatures):
            expected = counts[signature] > 1
            assert controls.alternative_exists(path) == frame_audit.alternate_by_root(path)
            assert controls.alternative_exists(path) == expected
        receipts.append({"length": length, "trails": len(trails),
                         "eligible": sum(counts[signature] > 1 for signature in signatures)})
    return receipts
