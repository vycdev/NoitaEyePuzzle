"""Use histogram-matched packets with the exact Eye opening tree intact."""

import json
import random
from pathlib import Path
from time import perf_counter, process_time

from mask_nulls import byte_pattern, legal_markers, masks
from source_masks import equalities
from source_openings import (
    OUTPUT as OPENING_RECEIPT, max_depths, pairwise_feasible, prefix_library, relationships,
    tree_feasible,
)
from trial import MAX_DRAWS, ROOT, eye_bodies, no_double, sha256, source_texts

OUTPUT = ROOT / "results/work/W238/opening_nulls.json"
NULLS = 39
FIXED = 25
REPLAY_NULLS = 4
SEED = 20261204241


def random_body(wire, rng):
    interior = wire[FIXED:-1]
    for draw in range(1, MAX_DRAWS + 1):
        rng.shuffle(interior)
        candidate = [*wire[:FIXED], *interior, wire[-1]]
        if no_double(candidate):
            assert sorted(wire) == sorted(candidate)
            return candidate, draw
    raise RuntimeError(f"tree-fixed shuffle exceeded {MAX_DRAWS} draws")


def rolling_domains(stream, values, width, depth, wanted):
    keep = (1 << width) - 1
    current = 0
    for bit in values[:width - 1]:
        current = (current << 1) | bit
    matches = {pattern: set() for pattern in wanted}
    for offset, bit in enumerate(values[width - 1:]):
        current = ((current << 1) | bit) & keep
        if current in matches:
            matches[current].add(stream[offset:offset + depth])
    return matches


def score_arm(stream, packets, ranks_by_packet, masks_by_packet, depths, pairs):
    values = equalities(stream)
    prefixes = prefix_library(stream)
    tables = []
    checked = 0
    for j, depth in enumerate(depths):
        width = len(packets[0][j]) - 1
        possible = {masks[j][rank] for ranks, masks in zip(ranks_by_packet, masks_by_packet)
                    for rank in ranks}
        assert None not in possible
        domains = rolling_domains(stream, values, width, depth, possible)
        replay = {
            masks_by_packet[i][j][rank]
            for i in range(REPLAY_NULLS + 1) for rank in ranks_by_packet[i]
        }
        for pattern in replay:
            assert domains[pattern] == prefixes(byte_pattern(pattern, width), depth)[0]
        checked += len(replay)
        tables.append(domains)
        prefixes.cache_clear()
    counts = []
    for i, (wires, ranks, masks) in enumerate(zip(packets, ranks_by_packet, masks_by_packet)):
        count = 0
        for marker in ranks:
            domains = [table[row[marker]] for table, row in zip(tables, masks)]
            feasible = tree_feasible(wires, domains)
            if i <= REPLAY_NULLS:
                assert feasible == pairwise_feasible(domains, pairs)
            count += bool(feasible)
        counts.append(count)
    return counts, checked


def main():
    start, cpu = perf_counter(), process_time()
    _, wires, _ = eye_bodies()
    pairs = relationships(wires)
    depths = max_depths(wires, pairs)
    assert max(depths) == FIXED - 1 and len(pairs) == 36
    rng = random.Random(SEED)
    packets = [wires]
    attempts = []
    for _ in range(NULLS):
        candidate, draws = zip(*(random_body(wire, rng) for wire in wires))
        assert relationships(candidate) == pairs
        packets.append(candidate)
        attempts.append(draws)
    ranks_by_packet = [legal_markers(packet) for packet in packets]
    masks_by_packet = [[masks(wire) for wire in packet] for packet in packets]

    original = json.loads(OPENING_RECEIPT.read_text(encoding="utf-8"))
    arms = []
    for language, spaced in source_texts().items():
        for view, stream in (("collapsed spaces", spaced), ("letters only", spaced.replace(" ", ""))):
            counts, checked = score_arm(stream, packets, ranks_by_packet, masks_by_packet, depths, pairs)
            expected = next(row["surviving"] for row in original["arms"] if
                            (row["language"], row["view"]) == (language, view))
            assert counts[0] == expected
            arms.append({"language": language, "view": view, "counts": counts,
                         "independent_patterns": checked})
    maxima = [max(arm["counts"][i] for arm in arms) for i in range(len(packets))]
    at_least_eye = sum(score >= maxima[0] for score in maxima[1:])
    receipt = {
        "script_sha256": sha256(Path(__file__).read_bytes()), "seed": SEED, "fixed_prefix": FIXED,
        "shuffle_proposals": attempts, "arms": arms, "packet_maxima": maxima,
        "null_at_least_eye": at_least_eye, "upper_plus_one": (at_least_eye + 1) / (NULLS + 1),
        "wall_seconds": perf_counter() - start, "cpu_seconds": process_time() - cpu,
    }
    OUTPUT.write_text(json.dumps(receipt, separators=(",", ":")) + "\n", encoding="utf-8")
    print(maxima, at_least_eye, receipt["upper_plus_one"], receipt["wall_seconds"])


if __name__ == "__main__":
    main()
