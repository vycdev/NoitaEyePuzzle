"""Independent frame controls, near-copy replay, and agreement separation."""

import argparse
import itertools
import time
import unicodedata
from collections import Counter

from protocol import (
    INDICATOR, KEYS, LENGTHS, MOD, MUTABLE, OUT, PALETTES, PAYLOAD, SOURCES, TRAIN,
    frame, hamming, unframe, utc, validate, write,
)
from cases import encrypt, load_books, train
from verify import edge_counts, emit, independent_census, no_double, tiny_euler, tiny_fields
from work.W273.selector import decode, legal
from spec import ALPHABET


def independent_books():
    books = {}
    for language, path in SOURCES.items():
        runes, subtitle = [], False
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            if line.startswith("*** END OF THE PROJECT GUTENBERG") or (language == "EN" and line == "EPILOGUE"):
                break
            if language == "EN":
                if line.startswith("RUNE ") and line.rstrip().endswith("."):
                    runes.append([])
                    subtitle = True
                    continue
                if subtitle:
                    subtitle = not line.strip()
                    continue
            else:
                words = line.split()
                indentation = len(line) - len(line.lstrip(" "))
                if 2 <= indentation <= 4 and len(words) == 2 and words[1] == "runo" and words[0].istitle():
                    runes.append([])
                    continue
            if runes:
                runes[-1].append(line)
        assert len(runes) == 50
        allowed = {ALPHABET[rank] for rank in PALETTES[language] if rank != 29}
        separate = []
        for rune in runes:
            chars = unicodedata.normalize("NFC", "\n".join(rune)).upper()
            normalized = " ".join("".join(char if char in allowed else " " for char in chars).split())
            separate.append(bytes(ALPHABET.index(char) for char in normalized))
        books[language] = dict(enumerate(separate, 1))
    return books


def source_replay():
    books = independent_books()
    assert books == load_books()
    expected = train(books, TRAIN)
    results = {}
    for language, runes in books.items():
        counts = Counter()
        for n in TRAIN:
            verse = runes[n]
            counts.update(tuple(verse[t:t + 3]) for t in range(len(verse) - 2))
        assert [[*triple, count] for triple, count in sorted(counts.items())] == expected[language]
        results[language] = {"runes": len(runes), "trained_trigram_types": len(counts),
                             "trained_trigram_tokens": counts.total() if hasattr(counts, "total") else sum(counts.values())}
    return results


def marker_controls():
    plaintext = [0, 29, 8]
    key = (2, 1)
    payload = encrypt(plaintext, key)
    assert payload == [0, 29, 66]
    for marker in (65, INDICATOR, 77):
        assert frame(payload, marker) == emit(plaintext, key, indicator=marker)
        assert decode(unframe(frame(payload, marker), marker), key) == plaintext
    packet = [emit([2 + t % 5 for t in range(length)], key) for length in PAYLOAD]
    validate(packet)
    for value in (0, 65, 77):
        try:
            validate([[value, *packet[0][1:]], *packet[1:]])
        except ValueError:
            continue
        raise AssertionError("Accepted malformed indicator")
    try:
        validate([[INDICATOR, INDICATOR, *packet[0][2:]], *packet[1:]])
    except ValueError:
        pass
    else:
        raise AssertionError("Accepted an indicator-boundary double")
    for a, b in KEYS:
        assert decode([INDICATOR], (a, b), PALETTES["FI"]) is None
        assert (payload[0] - a * INDICATOR) % MOD != plaintext[0]
    return {"tested_incorrect_history_keys": len(KEYS), "checked_external_sentinels": [65, 66, 77],
            "in_range_payload_indicator_preserved": payload, "malformed_packets_rejected": 4}


def healing_swap():
    key = (1, 1)
    i, j = 60, 63
    plaintext = [[(8, 12, 16, 20)[t % 4] for t in range(length)] for length in PAYLOAD]
    plaintext[0][57:65] = [8, 12, 16, 12, 10, 14, 13, 11]
    packet = [frame(encrypt(body, key)) for body in plaintext]
    validate(packet)
    modified = [body[:] for body in packet]
    changed = modified[0]
    x, y = changed[i + 1], changed[j + 1]
    assert x != y
    changed[i + 1], changed[j + 1] = y, x
    validate(modified)
    assert edge_counts(changed) == edge_counts(packet[0])
    assert changed[:48] == packet[0][:48] and changed[-12:] == packet[0][-12:]
    decoded = [decode(unframe(body), key) for body in modified]
    expected = [body[:] for body in plaintext]
    expected[0][i] += y - x
    expected[0][i + 1] -= y - x
    assert decoded == expected and [emit(body, key) for body in expected] == modified
    assert [emit(body, key) for body in plaintext] == packet
    census = independent_census(modified)
    assert all(selected[key] == expected for selected in census.values())
    cipher_diff, plain_diff = hamming(packet, modified), hamming(plaintext, decoded)
    assert cipher_diff == plain_diff == 2 and all(4 * cipher_diff < size for size in MUTABLE.values())
    return {"key": key, "framed_cipher_swap_positions": [i + 1, j + 1], "cipher_change": cipher_diff,
            "plaintext_change": plain_diff, "censuses": {lang: len(rows) for lang, rows in census.items()},
            "same_directed_edges_and_frozen_ends": True, "exact_frame_witnesses": 2}


def composed_packet(latents):
    a, b = (1, 1), (2, 1)
    left, right = ([encrypt(body, key) for body in latents] for key in (b, a))
    packet = [emit(body, a) for body in left]
    assert packet == [emit(body, b) for body in right]
    assert all(rank in PALETTES["EN"] for pane in (left, right) for body in pane for rank in body)
    return packet, left, right


def composed_checks():
    sparse = [[int(t in (24, 36)) for t in range(length)] for length in PAYLOAD]
    packet, left, right = composed_packet(sparse)
    assert hamming(left, right) == 18 and any(not no_double(body) for body in packet)
    candidates = legal([unframe(body) for body in packet], PALETTES["FI"])
    assert candidates[(1, 1)] == left and candidates[(2, 1)] == right
    near = {"plaintext_differences": 18, "repeat_free": False,
            "palette_legal_keys": [list(key) for key in candidates],
            "palette_legal_distinct_plaintexts": len({tuple(map(tuple, text)) for text in candidates.values()})}
    for cycle in itertools.product(range(1, 4), repeat=5):
        latents = [[cycle[t % len(cycle)] for t in range(length)] for length in PAYLOAD]
        packet, left, right = composed_packet(latents)
        if all(no_double(body) for body in packet):
            validate(packet)
            census = independent_census(packet)
            assert all(rows[(1, 1)] == left and rows[(2, 1)] == right for rows in census.values())
            far = {"cycle": cycle, "plaintext_differences": hamming(left, right), "repeat_free": True,
                   "palette_legal_keys": {lang: [list(key) for key in rows] for lang, rows in census.items()},
                   "palette_legal_distinct_plaintexts": len({tuple(map(tuple, text))
                                                             for rows in census.values() for text in rows.values()})}
            return {"near_unconditioned": near, "far_conditioned": far}
    raise AssertionError("No period-five legal composed ambiguity found")


def longest_walks():
    """Independent route by dynamic domains for each possible geometric ratio."""
    palette = PALETTES["FI"] - {0}
    maxima = {}
    best_start = {}
    for ratio in range(2, MOD):
        lengths = {}
        for rank in palette:
            visited, value = set(), rank
            while value in palette and value not in visited:
                visited.add(value)
                value = ratio * value % MOD
            assert value not in palette, "A full legal geometric orbit exists"
            lengths[rank] = len(visited)
        candidates, length = set(palette), 1
        while candidates:
            candidates = {value for value in palette if ratio * value % MOD in candidates}
            length += 1
        best = max(lengths, key=lambda rank: (lengths[rank], -rank))
        assert length - 1 == lengths[best]
        maxima[ratio], best_start[ratio] = lengths[best], best
    longest = max(maxima.values())
    agreement = max(5, 1 + longest)
    assert agreement == 5 or any(maxima[ratio] == agreement - 1 for ratio in maxima)
    min_differences = [length // (agreement + 1) for length in PAYLOAD]
    assert sum(min_differences) > 20
    return {"nonconstant_ratio_maxima": maxima,
            "maximizers": {r: best_start[r] for r in maxima if maxima[r] == longest},
            "longest_nonconstant_progression": longest, "maximal_agreement_run_upper_bound": agreement,
            "whole_packet_minimum_differences_lower_bound": sum(min_differences),
            "per_body_minimum_differences_lower_bound": min_differences}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    started = utc()
    cpu = time.process_time()
    result = {"started_utc": started, "normalization": source_replay(), "tiny_fields": tiny_fields(),
              "tiny_euler": tiny_euler(), "marker": marker_controls(), "healing_swap": healing_swap(),
              "composed": composed_checks(), "separation": longest_walks()}
    result.update(finished_utc=utc(), cpu_seconds=time.process_time() - cpu)
    write(OUT / "pressure.json", result)
    print("repeat-free agreement bound", result["separation"]["whole_packet_minimum_differences_lower_bound"],
          "differences; positive frame and swap controls completed", flush=True)


if __name__ == "__main__":
    main()
