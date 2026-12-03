"""Bound literal place-shift ciphers without fixing the key clock."""

import hashlib
import json
import time
from collections import Counter
from itertools import combinations, combinations_with_replacement
from string import ascii_lowercase

from footprint import INVENTORIES
from replay_copies import MESSAGES, reconstruct
from screen import ALPHABET, CSV_PATH, MENU, MODULUS, NOTE, RESULT, read_bodies, write_json

PROFILES = dict(INVENTORIES)
PROFILES["with_available_lowercase"] = (
    INVENTORIES["with_digits"] + "".join(letter for letter in ALPHABET if letter in ascii_lowercase)
)
SHIFT_SETS = {name: {ALPHABET.index(letter) for word in words for letter in word}
              for name, words in MENU.items() if name != "reversed"}


def allowed_ranks(letters, shifts):
    plain = {ALPHABET.index(letter) for letter in letters}
    envelope = {(rank + shift) % MODULUS for rank in plain for shift in shifts}
    reference = {
        candidate for candidate in range(MODULUS)
        if any(ALPHABET[(candidate - shift) % MODULUS] in letters for shift in shifts)
    }
    assert envelope == reference
    return envelope


def bounds(glyphs, chart, envelope):
    histogram = Counter(glyphs)
    legal = {chart[rank] for rank in envelope}
    outside = sum(count for glyph, count in histogram.items() if glyph not in legal)
    top = sorted(histogram.values(), reverse=True)[:len(legal)]
    return {
        "cells": sum(histogram.values()),
        "distinct_glyphs": len(histogram),
        "sorted_chart": outside,
        "arbitrary_chart": sum(histogram.values()) - sum(top),
    }


def replay(glyphs, chart, envelope):
    chart_ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    physical_ranks = [chart_ranks[glyph] for glyph in glyphs]
    distinct = set(physical_ranks)
    census = [physical_ranks.count(glyph) for glyph in distinct]
    outside = sum(max(0, sum(count >= floor for count in census) - len(envelope))
                  for floor in range(1, max(census) + 1))
    return {
        "cells": len(physical_ranks),
        "distinct_glyphs": len(distinct),
        "sorted_chart": sum(rank not in envelope for rank in physical_ranks),
        "arbitrary_chart": outside,
    }


def controls(envelopes):
    assert len(set(PROFILES["with_available_lowercase"])) == 66
    synthetic_chart = tuple(range(MODULUS))
    positives = 0
    negatives = 0
    for (shift_name, profile), envelope in envelopes.items():
        shifts = list(sorted(SHIFT_SETS[shift_name]))
        letters = PROFILES[profile]
        for replicate in range(4):
            plain = [ALPHABET.index(letters[(i + 11 * replicate) % len(letters)]) for i in range(1027)]
            ciphertext = [(rank + shifts[(i * 3 + replicate) % len(shifts)]) % MODULUS
                          for i, rank in enumerate(plain)]
            result = bounds(ciphertext, synthetic_chart, envelope)
            assert result["sorted_chart"] == result["arbitrary_chart"] == 0
            assert result == replay(ciphertext, synthetic_chart, envelope)
            positives += 1
        if len(envelope) < MODULUS:
            missing = min(set(synthetic_chart) - envelope)
            overflow = list(envelope) + [missing] + list(envelope)
            result = bounds(overflow, synthetic_chart, envelope)
            assert result["sorted_chart"] == result["arbitrary_chart"] == 1
            assert result == replay(overflow, synthetic_chart, envelope)
            negatives += 1
    tiny = 0
    for glyphs in combinations_with_replacement(range(5), 6):
        histogram = Counter(glyphs)
        for capacity in range(1, 6):
            best = max(sum(glyph in assigned for glyph in glyphs)
                       for assigned in combinations(range(5), capacity))
            assert best == sum(sorted(histogram.values(), reverse=True)[:capacity])
            tiny += 1
    return {"full_positives": positives, "finite_envelope_faults": negatives,
            "tiny_exact_capacity_cases": tiny}


def groups(bodies):
    names = tuple(bodies)
    return [(name,) for name in names] + list(combinations(names, 2)) + [names]


def main():
    begin = time.perf_counter()
    protocol = NOTE.read_text().split("## Follow-up 6 —", 1)[1]
    protocol = protocol.split("\n## ", 1)[0].strip()
    envelopes = {(shift_name, profile): allowed_ranks(letters, shifts)
                 for shift_name, shifts in SHIFT_SETS.items()
                 for profile, letters in PROFILES.items()}
    plants = controls(envelopes)
    _, bodies, chart = read_bodies(CSV_PATH.read_bytes())
    physical = reconstruct()
    assert list(physical.values()) == list(bodies.values())
    physical = dict(zip(bodies, physical.values()))
    output = {}
    for trim in (0, 1):
        sections = {}
        for group in groups(bodies):
            read = [glyph for name in group for glyph in bodies[name][trim:]]
            check = [glyph for name in group for glyph in physical[name][trim:]]
            for (shift_name, profile), envelope in envelopes.items():
                result = bounds(read, chart, envelope)
                assert result == replay(check, chart, envelope)
                key = f"{shift_name}/{profile}"
                sections.setdefault(key, {})["+".join(group)] = result
        output[f"trim_{trim}"] = sections
    receipt = {
        "command": "python3 -B scripts/work/W073/envelope.py",
        "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
        "messages_sha256": hashlib.sha256(MESSAGES.read_bytes()).hexdigest(),
        "inventories": PROFILES,
        "shift_sets": {name: sorted(values) for name, values in SHIFT_SETS.items()},
        "envelopes": {f"{shift_name}/{profile}": sorted(envelope)
                      for (shift_name, profile), envelope in envelopes.items()},
        "controls": plants,
        "bounds": output,
        "elapsed_seconds": time.perf_counter() - begin,
    }
    write_json(RESULT / "envelope.json", receipt)
    report = {}
    for frame, cases in output.items():
        report[frame] = {}
        for key, group_results in cases.items():
            groups_by_width = {
                width: [result for group, result in group_results.items() if len(group.split("+")) == width]
                for width in (1, 2, 9)
            }
            report[frame][key] = {
                "envelope_size": len(receipt["envelopes"][key]),
                "outside_all_sorted_and_arbitrary": [
                    groups_by_width[9][0]["sorted_chart"], groups_by_width[9][0]["arbitrary_chart"]
                ],
                "arbitrary_chart_impossible_bodies_and_pairs": [
                    sum(result["arbitrary_chart"] > 0 for result in groups_by_width[width])
                    for width in (1, 2)
                ],
            }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
