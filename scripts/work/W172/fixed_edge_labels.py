"""Use the stored large-guard draws to condition the small-guard score."""

from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

from edge_plants import LENGTHS, TRAIN, TEST, geometry
from conditional import BODY_STARTS, Score, flatten
from primary import digest, utc, write
from replay import eye_packet
from replay_edges import LiteralPairs, ShuffleAudit, exact_rank


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W172"
BULK = ROOT / "generated/work_W172"
LAWS = ("uniform", "harmonic")
N = 399


def partition_counts(content, masks):
    inner = tuple(map(set, masks[8]))
    components = [[0] * 6 for _ in range(3)]
    for b in TRAIN:
        for other in TEST:
            for t in masks[4][b]:
                for u in masks[4][other]:
                    fixed_edges = int(t not in inner[b]) + int(u not in inner[other])
                    equal = content[BODY_STARTS[b] + t] == content[BODY_STARTS[other] + u]
                    same17 = (t - u) % 17 == 0
                    same34 = (t - u) % 34 == 0
                    both = components[fixed_edges]
                    both[0] += equal
                    both[1] += 1
                    both[2] += equal and same17
                    both[3] += same17
                    both[4] += equal and same34
                    both[5] += same34
    return components


def unroll(counts):
    e17, n17, e, n = counts[17]
    e34, n34, _, _ = counts[34]
    return [e, n, e17, n17, e34, n34]


def main():
    start, clock = utc(), perf_counter()
    declared = json.loads((OUT / "eye.json").read_text())
    base, _, masks = geometry()
    packet, _ = eye_packet(base)
    content = bytes(flatten(packet))
    file = BULK / "eye_shuffled_packets.bin"
    assert digest(file) == declared["bulk"][file.name]["sha256"]
    raw = file.read_bytes()
    packet_size = sum(LENGTHS)
    assert len(raw) == packet_size * N * 4
    scores = {w: Score(cells) for w, cells in masks.items()}
    literal = {w: LiteralPairs(cells) for w, cells in masks.items()}
    observed = {w: score.counts(content) for w, score in scores.items()}
    assert all(observed[w] == literal[w].counts(content) for w in masks)
    breakdown = partition_counts(content, masks)
    assert breakdown[0] == unroll(observed[8])
    assert list(map(sum, zip(*breakdown))) == unroll(observed[4])
    tails = {}
    for law_index, law in enumerate(LAWS):
        stored_8_offset = N * (2 + law_index)
        margins = {w: ShuffleAudit(cells, content, law) for w, cells in masks.items()}
        replays = {w: [] for w in masks}
        for i in range(stored_8_offset, stored_8_offset + N):
            reference = raw[i * packet_size:(i + 1) * packet_size]
            for width in masks:
                margins[width].check(reference)
                counts = literal[width].counts(reference)
                assert counts == scores[width].counts(reference)
                replays[width].append(counts)
        rank4 = exact_rank(replays[4], observed[4], law_index)
        rank8 = exact_rank(replays[8], observed[8], law_index)
        assert rank8 == declared["tests"]["8"]["references"][law]["rank"]
        tails[law] = {"original_narrow_rank": declared["tests"]["4"]["references"][law]["rank"],
                      "narrow_conditioned_edge_rank": rank4, "wide_rank": rank8}
    protocol = (ROOT / "notes/work/WORK_W172.md").read_text().split("### Follow-up D", 1)[1].split("\n#", 1)[0].strip()
    receipt = {"utc_start": start, "utc_end": utc(), "seconds": perf_counter() - clock,
               "rule_sha256": sha256(protocol.encode()).hexdigest(), "script_sha256": digest(Path(__file__)),
               "bulk_reference_sha256": digest(file), "extra_cells": sum(map(len, masks[4])) - sum(map(len, masks[8])),
               "counts_equal_all_all_equal17_same17_equal34_same34": breakdown, "inclusive_ranks": tails}
    write(OUT / "fixed_edge_labels.json", receipt)
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
