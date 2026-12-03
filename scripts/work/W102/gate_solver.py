"""Exhaust the frozen reused-reset menu on one anonymous synthetic packet."""

import json
from math import fsum
from pathlib import Path
import resource
import sys
from time import process_time

import dial
from repeated_reset import segment_arcs, shifted
from run import LENGTHS, menu, prose
from solver import read_table


CPU_LIMIT = 300
MENU_SIZE = 6 * 135 * 84 * 83


def first_classes(groups, ring, direction):
    width = len(ring)
    modulus = width + 1
    oriented = {glyph: direction * index % width for index, glyph in enumerate(ring)}
    prepared = [(oriented[first], shifted(mask, oriented[first], modulus)) for first, mask in groups]
    breaks = sorted({0, width, *(f for f, _ in prepared)})
    full = (1 << modulus) - 1
    for start, end in zip(breaks, breaks[1:]):
        forbidden = 0
        for f, base in prepared:
            forbidden |= shifted(base, -1, modulus) if f <= start else base
        if forbidden == full:
            continue
        for short in range(start, end):
            available = full ^ forbidden
            while available:
                low_bit = available & -available
                yield short, low_bit.bit_length() - 1
                available ^= low_bit


def shape(packet, arcs, cut, ring, direction):
    oriented = {glyph: direction * index % 83 for index, glyph in enumerate(ring)}
    segments = []
    for row, steps, end in zip(packet, arcs, cut):
        first = [(oriented[row[0]], steps[:end])]
        if end < len(row):
            first.append((oriented[row[end]], [value - steps[end] for value in steps[end:]]))
        segments.append(first)
    return segments


def at_emissions(segments, short, relative_outer, direction):
    return tuple(tuple((83 + direction * (f - (f <= short) - relative_outer)) % 84 for f, _ in row)
                 for row in segments)


def expand(segments, first_outer, direction):
    return [[(first + direction * offset) % 84 for first, (_, offsets) in zip(stops, row) for offset in offsets]
            for row, stops in zip(segments, first_outer)]


def loglikelihood(bodies, english, finnish):
    indices = [a * 6889 + b * 83 + c for row in bodies for a, b, c in zip(row, row[1:], row[2:])]
    return fsum(map(english.__getitem__, indices)), fsum(map(finnish.__getitem__, indices))


def best_key(packet, english, finnish, start):
    assert tuple(map(len, packet)) == LENGTHS
    assert all(0 <= glyph < 83 for body in packet for glyph in body)
    evaluated = legal = scored = 0
    best = None
    for setting, (name, ring, direction) in enumerate(menu()):
        arcs = [dial.cumulative_steps(body, ring, direction) for body in packet]
        for clock in range(1, max(LENGTHS)):
            if process_time() - start >= CPU_LIMIT:
                return {"status": "cap", "evaluated_keys": evaluated}
            cuts = [min(clock, length) for length in LENGTHS]
            groups = segment_arcs(packet, arcs, cuts, 84)
            segments = shape(packet, arcs, cuts, ring, direction)
            seen = {}
            for short, relative_outer in first_classes(groups, ring, direction):
                legal += 1
                outer = (83 - direction * (relative_outer - short)) % 84
                inner = direction * short % 83
                signature = at_emissions(segments, short, relative_outer, direction)
                if signature not in seen:
                    body = expand(segments, signature, direction)
                    assert all(stop < 83 for row in body for stop in row)
                    seen[signature] = loglikelihood(body, english, finnish)
                    scored += 1
                en_score, fi_score = seen[signature]
                key = (setting, clock, outer, inner)
                value = (-max(en_score, fi_score), key)
                if best is None or value < best[0]:
                    best = (value, name, en_score, fi_score, expand(segments, signature, direction))
            evaluated += 84 * 83
    assert evaluated == MENU_SIZE
    metrics = {"evaluated_keys": evaluated, "legal_keys": legal, "scores": scored}
    if best is None:
        return {"status": "no_legal", **metrics}
    (_, key), name, en_score, fi_score, bodies = best
    return {"status": "complete", **metrics, "key": key, "literal_setting": name,
            "log_likelihoods": {"EN": en_score, "FI": fi_score}, "plaintext": list(map(prose, bodies))}


def main():
    start = process_time()
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_LIMIT, CPU_LIMIT + 1))
    packet_path, english_path, finnish_path = map(Path, sys.argv[1:])
    obj = json.loads(packet_path.read_bytes())
    assert set(obj) == {"id", "ciphertext"}
    result = best_key(obj["ciphertext"], read_table(english_path), read_table(finnish_path), start)
    result.update(id=obj["id"], cpu_seconds=process_time() - start)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
