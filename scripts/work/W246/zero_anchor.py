"""Exact A versus non-A indicator census at the declared zero-glyph images."""

from bisect import bisect_left
from collections import Counter, defaultdict
from hashlib import sha256
import itertools
import json
import random
import time

from geometry_nulls import clean_spans, draw_eligible
from model import BODY_NAMES, LENGTHS, MENU, OUT
from run import EulerSampler, NULLS, NULL_SEED, canonical_eyes, encode_text, no_doubles, text_of, verified_books

CONTROL_SEED = 20261204024661
PLACEMENT_CAP = 1_000_000


def mask_for(body, glyph):
    return sum(1 << t for t, value in enumerate(body) if value == glyph)


def prepare_plants(clocks, runes, rng):
    plants = {}
    for clock in clocks:
        spans = list(clean_spans(runes, clock))
        used = defaultdict(list)
        fixtures = []
        for width in LENGTHS:
            rune, start, end = draw_eligible(rng, spans, used, width)
            used[rune].append((start, end))
            used[rune].sort()
            plaintext = runes[rune][start:end]
            ciphertext = encode_text(text_of(plaintext), clock)
            assert no_doubles(ciphertext)
            mask = mask_for(ciphertext, clock.zero)
            assert mask == mask_for(plaintext, 0)
            fixtures.append((mask, (rune, start, end)))
        plants[clock.label] = fixtures
    return plants


def census(runes, clock, queries, need_locations):
    counts = {width: Counter() for width in queries}
    locations = {width: defaultdict(list) for width in queries}
    a_by_rune = {n: mask_for(rune, 0) for n, rune in runes.items()}
    for rune, lo, hi in clean_spans(runes, clock):
        indicator = a_by_rune[rune] >> lo
        for width, requested in queries.items():
            n = hi - lo - width + 1
            keep = (1 << width) - 1
            shifting = indicator
            row_counts = counts[width]
            wanted = need_locations[width]
            stored = locations[width]
            for i in range(n):
                observed = shifting & keep
                if observed in requested:
                    row_counts[observed] += 1
                    if observed in wanted:
                        stored[observed].append((rune, lo + i, lo + i + width))
                shifting >>= 1
    return counts, locations


def offset_set(mask, width):
    return tuple(i for i in range(width) if mask & (1 << i))


def independent_counts(runes, clock, exact, width_by_index):
    requests = {
        index: offset_set(exact[index], width)
        for index, width in width_by_index.items()
    }
    counts = Counter()
    for plaintext in runes.values():
        apos = [i for i, rank in enumerate(plaintext) if rank == 0]
        cipher = encode_text(text_of(plaintext), clock)
        collisions = [i for i, (a, b) in enumerate(zip(cipher, cipher[1:])) if a == b]
        for index, width in width_by_index.items():
            want = requests[index]
            for first in range(len(plaintext) - width + 1):
                j = bisect_left(apos, first)
                after = bisect_left(apos, first + width, j)
                if after - j != len(want):
                    continue
                if want != tuple(a - first for a in apos[j:after]):
                    continue
                edge = bisect_left(collisions, first)
                if edge == len(collisions) or collisions[edge] >= first + width - 1:
                    counts[index] += 1
    return counts


def placement(candidates):
    if not all(candidates):
        return {"status": "infeasible_missing_body", "nodes": 0}
    order = sorted(range(len(candidates)), key=lambda index: len(candidates[index]))
    occupied = defaultdict(list)
    nodes = 0

    def visit(depth):
        nonlocal nodes
        nodes += 1
        if nodes > PLACEMENT_CAP:
            raise TimeoutError
        if depth == len(order):
            return []
        index = order[depth]
        for rune, start, end in candidates[index]:
            if any(start < prev_end and prev_start < end for prev_start, prev_end in occupied[rune]):
                continue
            occupied[rune].append((start, end))
            suffix = visit(depth + 1)
            occupied[rune].pop()
            if suffix is not None:
                return [(BODY_NAMES[index], rune, start, end), *suffix]
        return None

    try:
        witness = visit(0)
    except TimeoutError:
        return {"status": "UNKNOWN_cap", "nodes": PLACEMENT_CAP}
    return {
        "status": "feasible" if witness is not None else "infeasible_exhausted",
        "nodes": nodes, "witness": witness,
    }


def filter_packets(target, nulls, runes, rng):
    results = {}
    for _, grouped in itertools.groupby(
        sorted(MENU, key=lambda row: (row[0].count, -row[0].sign)),
        key=lambda row: (row[0].count, row[0].sign),
    ):
        settings = list(grouped)
        printed, *_ = settings[0]
        assert settings[0][1] == 0
        plants = prepare_plants([printed], runes, rng)[printed.label]
        queries = defaultdict(set)
        need_locations = defaultdict(set)
        packet_masks = {}
        for clock, *_ in settings:
            eyes = [mask_for(row, clock.zero) for row in target]
            decoys = [[mask_for(row, clock.zero) for row in packet] for packet in nulls]
            packet_masks[clock.label] = eyes, decoys
            for width, mask in zip(LENGTHS, eyes):
                queries[width].add(mask)
                need_locations[width].add(mask)
            for packet in decoys:
                for width, mask in zip(LENGTHS, packet):
                    queries[width].add(mask)
        for width, (mask, _) in zip(LENGTHS, plants):
            queries[width].add(mask)
            need_locations[width].add(mask)
        counts, locations = census(runes, printed, queries, need_locations)
        for width, (mask, known) in zip(LENGTHS, plants):
            assert known in locations[width][mask]
        independently = independent_counts(
            runes, printed, packet_masks[printed.label][0], {0: LENGTHS[0], 6: LENGTHS[6]}
        )
        for clock, rotation, *_ in settings:
            masks, decoys = packet_masks[clock.label]
            hits = [counts[width][mask] for width, mask in zip(LENGTHS, masks)]
            candidates = [locations[width][mask] for width, mask in zip(LENGTHS, masks)]
            assert list(map(len, candidates)) == hits
            if rotation == 0:
                assert all(hits[index] == independently[index] for index in (0, 6))
            results[clock.label] = {
                "zero_glyph": clock.zero,
                "body_counts": hits,
                "A_count_each_body": [len(offset_set(mask, width)) for width, mask in zip(LENGTHS, masks)],
                "first_locations": [x[0] if x else None for x in candidates],
                "distinct_placements": placement(candidates),
                "null_body_matches": [
                    sum(counts[width][mask] > 0 for width, mask in zip(LENGTHS, row))
                    for row in decoys
                ],
            }
        results[printed.label]["plant_locations"] = [known for _, known in plants]
        results[printed.label]["independent_counts"] = [independently[i] for i in (0, 6)]
    return results


def main():
    start = time.perf_counter()
    books, _ = verified_books()
    rng = random.Random(CONTROL_SEED)
    target, chart, _ = canonical_eyes()
    assert chart == list(range(83))
    samplers = [EulerSampler(row) for row in target]
    null_rng = random.Random(NULL_SEED)
    nulls = [[bytes(sampler.draw(null_rng)) for sampler in samplers] for _ in range(NULLS)]
    main_trial = json.loads((OUT / "main.json").read_bytes())
    assert [sha256(b"".join(packet)).hexdigest() for packet in nulls] == [
        item["sha256"] for item in main_trial["eye_run"]["null_packets"]
    ]
    receipt = {
        "control_seed": CONTROL_SEED, "distinct_placement_node_cap": PLACEMENT_CAP,
        "edition_tests": {language: filter_packets(target, nulls, runes, rng) for language, runes in books.items()},
        "runtime_seconds": time.perf_counter() - start,
    }
    destination = OUT / "zero_anchor.json"
    destination.write_text(json.dumps(receipt, indent=2) + "\n")
    print(f"{destination.name}  {receipt['runtime_seconds']:.3f}s")


if __name__ == "__main__":
    main()
