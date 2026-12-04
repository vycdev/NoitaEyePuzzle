"""Calibrate observed Kalevala repeat-mask matches against two shuffle laws."""

import json
import random
from pathlib import Path
from time import perf_counter, process_time

from source_masks import MARKER, OUTPUT as SOURCE_RECEIPT, equalities
from structure import OUTPUT as STRUCTURE_RECEIPT, SHUFFLE_SEED, opening_fixed
from trial import OUTPUT as TRIAL_RECEIPT, SEED, ROOT, RANKS, eye_bodies, sha256, shuffle, source_texts

OUTPUT = ROOT / "results/work/W238/mask_nulls.json"
NULLS = 199
REPLAY_NULLS = 4
LAWS = ("endpoints", "first 24 and last")


def masks(wire):
    row = [0] * len(RANKS)
    for bit, rank in enumerate(reversed(wire[1:])):
        row[rank] |= 1 << bit
    row[wire[0]] = None
    return row


def legal_markers(bodies):
    disallowed = {wire[0] for wire in bodies}
    for wire in bodies:
        disallowed.update(middle for left, middle, right in zip(wire, wire[1:], wire[2:])
                          if left == right)
    return RANKS.difference(disallowed)


def support(values, width, wanted):
    keep = (1 << width) - 1
    current = 0
    for bit in values[:width - 1]:
        current = (current << 1) | bit
    hits = set()
    for bit in values[width - 1:]:
        current = ((current << 1) | bit) & keep
        if current in wanted:
            hits.add(current)
    return hits


def byte_pattern(pattern, width):
    return bytes(int(digit) for digit in f"{pattern:0{width}b}")


def sample(bodies, law, seed, sampler, original):
    rng = random.Random(seed)
    proposals = []
    for replicate in range(NULLS):
        packet, draws = zip(*(sampler(wire, rng) for wire in bodies))
        if replicate < len(original):
            assert list(draws) == original[replicate]["attempts"]
        proposals.append({"law": law, "replicate": replicate + 1, "attempts": draws, "bodies": packet})
    return proposals


def screen(stream, packets, ranks):
    values = equalities(stream)
    survivors = [set(packet["legal"]) for packet in packets]
    fixed_rank_support = [0] * len(packets)
    checked = 0
    for panel, wire in enumerate(packets[0]["bodies"]):
        width = len(wire) - 1
        candidate_masks = [packet["masks"][panel] for packet in packets]
        wanted = {mask for row in candidate_masks for mask in row if mask is not None}
        hits = support(values, width, wanted)
        replay_masks = set()
        for i, (packet, row) in enumerate(zip(packets, candidate_masks)):
            survivors[i].intersection_update(rank for rank in ranks if row[rank] in hits)
            fixed_rank_support[i] += row[MARKER] in hits
            if packet["replicate"] <= REPLAY_NULLS:
                replay_masks.update(mask for mask in row if mask is not None)
        for mask in replay_masks:
            assert (mask in hits) == (byte_pattern(mask, width) in values)
        checked += len(replay_masks)
    return [len(row) for row in survivors], fixed_rank_support, checked


def main():
    start, cpu = perf_counter(), process_time()
    _, bodies, _ = eye_bodies()
    original_trial = json.loads(TRIAL_RECEIPT.read_text(encoding="utf-8"))
    original_structure = json.loads(STRUCTURE_RECEIPT.read_text(encoding="utf-8"))
    original_source = json.loads(SOURCE_RECEIPT.read_text(encoding="utf-8"))
    packets = [{"law": "eye", "replicate": 0, "bodies": bodies}]
    packets.extend(sample(bodies, LAWS[0], SEED, shuffle, original_trial["controls"]))
    packets.extend(sample(bodies, LAWS[1], SHUFFLE_SEED, opening_fixed,
                          original_structure["opening_controls"]))
    assert legal_markers(bodies) == set(original_structure["single_legal"])
    for packet in packets:
        packet["legal"] = legal_markers(packet["bodies"])
        packet["masks"] = [masks(wire) for wire in packet["bodies"]]
        packet["arms"] = []

    ranks = sorted(RANKS)
    arms = []
    for language, spaced in source_texts().items():
        for view, stream in (("collapsed spaces", spaced), ("letters only", spaced.replace(" ", ""))):
            counts, fixed, checked = screen(stream, packets, ranks)
            expected = next(row for row in original_source["arms"] if
                            (row["language"], row["view"]) == (language, view))
            assert counts[0] == len(expected["joint_survivors_passing_grammar"])
            assert fixed[0] == expected["fixed_marker_82_bodies"]
            arms.append({"language": language, "view": view, "independent_patterns": checked})
            for packet, support_count, fixed_support in zip(packets, counts, fixed):
                packet["arms"].append([support_count, fixed_support])
    for packet in packets:
        packet["maximum"] = max(arm[0] for arm in packet["arms"])
        for field in ("masks", "bodies", "legal"):
            del packet[field]
    comparison = []
    for law in LAWS:
        scores = sorted(packet["maximum"] for packet in packets if packet["law"] == law)
        ge = sum(score >= packets[0]["maximum"] for score in scores)
        comparison.append({
            "law": law, "min": scores[0], "median": scores[len(scores) // 2], "max": scores[-1],
            "null_at_least_eye": ge, "upper_plus_one": (ge + 1) / (NULLS + 1),
        })
    receipt = {
        "script_sha256": sha256(Path(__file__).read_bytes()), "arms": arms,
        "packets": packets, "comparison": comparison,
        "wall_seconds": perf_counter() - start, "cpu_seconds": process_time() - cpu,
    }
    OUTPUT.write_text(json.dumps(receipt, separators=(",", ":")) + "\n", encoding="utf-8")
    print(packets[0], comparison, receipt["wall_seconds"])


if __name__ == "__main__":
    main()
