"""Verify W325 receipt relationships and record withheld unbound cell counts."""

import hashlib
import json

from scripts.work.W325 import replay, screen


NAMES = ("SCREEN", "REPLAY", "CONTINUATION_CONTROLS", "FIXED_CLOCKS", "ADDITIVE_CLOCK",
         "EDIT_BOUND", "FLEXIBLE_HEAD", "STANDALONE_TAILS", "HEAD_SUFFIX", "HEAD_INDELS",
         "LINE_CONTRAST")


def digest(path):
    data = path.read_bytes()
    return dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())


def count_assignments(lengths, sizes):
    counts = {0: 1}
    for n in lengths:
        updated = counts.copy()
        for mask, ways in counts.items():
            for v, size in enumerate(sizes):
                bit = 1 << v
                if bit & mask:
                    continue
                new = mask | bit
                updated[new] = updated.get(new, 0) + max(0, n - size + 1) * ways
        counts = updated
    return counts[7]


def unbound_counts(main):
    texts = tuple(map("".join, main["tails"]))
    head = main["head"]
    unbound = []
    for row in main["plants"]:
        for kind in ("positive", "crossed"):
            variants = []
            for order, cells in row[kind + "_votes"]:
                counts = []
                for v, (correct, wrong, _, _) in zip(order, cells):
                    unknown = sum(c not in head[i % 2::2] for i, c in enumerate(texts[v], len(head)))
                    assert correct + wrong + unknown == len(texts[v])
                    counts.append(unknown)
                variants.append((order, counts))
            unbound.append((row["case"], kind, variants))
    return unbound


def main():
    inputs = (screen.BOOK, screen.framing.ATLAS, screen.framing.CSV, "data/derived/messages.json")
    sources = {path: digest(screen.ROOT / path) for path in inputs}
    receipts = {name: json.loads((screen.OUT / (name + ".json")).read_text(encoding="utf-8"))
                for name in NAMES}
    entries = {name: digest(screen.OUT / (name + ".json")) for name in NAMES}
    total_bytes = sum(item["bytes"] for item in entries.values())
    assert max(item["bytes"] for item in entries.values()) < 2**20
    assert total_bytes < 5 * 2**20
    original = receipts["SCREEN"]
    independent = receipts["REPLAY"]
    periods = receipts["FIXED_CLOCKS"]["periods"]
    additive = receipts["ADDITIVE_CLOCK"]["periods"]
    tail = receipts["STANDALONE_TAILS"]["periods"]
    suffix = receipts["HEAD_SUFFIX"]["periods"]
    for path, sha in original["hashes"].items():
        assert sources[path]["sha256"] == sha
    lengths = tuple(original["lengths"].values())
    sizes = [len(original["head"]) + sum(map(len, variant)) for variant in original["tails"]]
    all_starts = receipts["FIXED_CLOCKS"]["menu"]
    assert count_assignments(lengths, sizes) == all_starts["bounded_assignments"]
    assert count_assignments(lengths, [min(sizes)] * 3) == all_starts["nominal_assignments"]
    assert all_starts["bounded_assignments"] == 2 * all_starts["two_orders"] + 6 * all_starts["six_orders"]
    assert independent["bounded_assignments"] == sum(int(k) * v for k, v in
                                                     original["bounded_placements_by_rivals"].items())
    assert independent["observed"]["exact"] == len(original["observed"]["exact"])
    assert tuple(row["period"] for row in periods) == tuple(row["period"] for row in additive)
    assert [row["period"] for row in suffix] == [row["period"] for row in tail
                                                if row["observed"]["exact_rate_free_geometric_triples"]]
    assert all(len(row["null_scores"]) == 399 for row in [original, *periods, *additive])
    assert len(original["plants"]) == 24 and len(independent["main_first_conflicts"]) == 47
    assert original["plants_sha256"] == digest(replay.PLANTS)["sha256"]
    assert all(row["false_call"] is False for row in original["plants"])
    assert all(row["positive"] is True for row in original["plants"])
    assert all(row["score"] == 0 for row in (p["observed"] for p in periods + additive))
    unbound = unbound_counts(original)
    report = dict(sources=sources, compact_receipts=entries,
                  compact_receipts_bytes_without_this_audit=total_bytes,
                  synthetic_packet_digest=digest(replay.PLANTS),
                  registered_training_unbound=unbound,
                  independent_all_start_bounded_count=all_starts["bounded_assignments"])
    output = screen.OUT / "VERIFY.json"
    screen.dump(output, report)
    assert output.stat().st_size < 2**20
    assert total_bytes + output.stat().st_size < 5 * 2**20
    print({"verified_receipts": len(entries),
           "compact_bytes": total_bytes + output.stat().st_size,
           "bounded_all_start_assignments": all_starts["bounded_assignments"]})


if __name__ == "__main__":
    main()
