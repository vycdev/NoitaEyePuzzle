"""Exhaust the coverage of pair inventories and withheld-body choices."""

import hashlib
import itertools
import math
import time
from collections import Counter, defaultdict
from pathlib import Path

from prepare import GENERATED, NOTE, REVEALED, RESULTS, digest, read_json, utc, write_json


def section_hash(heading):
    note = NOTE.read_text(encoding="utf-8")
    block = note.split(heading + "\n", 1)[1]
    block = block.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0]
    return hashlib.sha256(block.strip().encode()).hexdigest()


def at_threshold(n, d):
    return d > 0 and 5 * n >= d


def summarize(field, rows):
    return {
        "splits_at_20_percent": sum(at_threshold(row[field], row["starts"]) for row in rows),
        "best_split": max(rows, key=lambda row: row[field] / row["starts"]),
        "primary_split": next(row for row in rows if row["holdout"] == [7, 8, 9]),
    }


def evaluate(streams, inventory):
    by_pair = defaultdict(int)
    for i, body in enumerate(streams):
        for pair in set(body[:REVEALED]):
            by_pair[pair] |= 1 << i
    triples = [Counter(map(frozenset, zip(row, row[1:], row[2:]))) for row in streams]
    all_bodies = set(range(len(streams)))
    output = []
    for hold in itertools.combinations(sorted(all_bodies), 3):
        observed = all_bodies.difference(hold)
        mask = sum(1 << i for i in observed)
        pairs = {
            pair for pair, shares in by_pair.items()
            if (shares & mask) & ((shares & mask) - 1)
        }
        chart = inventory & pairs
        covered = sum(reps for i in hold for triple, reps in triples[i].items() if triple <= pairs)
        fixed_covered = sum(reps for i in hold for triple, reps in triples[i].items() if triple <= chart)
        starts = sum(len(streams[i]) - 2 for i in hold)

        # An independent literal scan excludes the holdout before collecting any evidence.
        counts = Counter(pair for i in observed for pair in set(streams[i][:REVEALED]))
        oracle_pairs = {pair for pair, n in counts.items() if n >= 2}
        assert pairs == oracle_pairs
        oracle, fixed = 0, 0
        for i in hold:
            row = streams[i]
            for j in range(len(row) - 2):
                if all(counts[pair] >= 2 for pair in row[j:j + 3]):
                    oracle += 1
                    fixed += all(pair in inventory for pair in row[j:j + 3])
        assert oracle == covered and fixed == fixed_covered
        output.append({
            "holdout": [i + 1 for i in hold], "starts": starts,
            "unrestricted": covered, "top_83": fixed_covered,
            "unrestricted_bindings": len(pairs), "top_83_bindings": len(chart),
        })
    assert len(output) == math.comb(9, 3)
    return output


def main():
    started, tick = utc(), time.monotonic()
    answer_path = GENERATED / "primary_answers.json"
    primary_path = RESULTS / "primary.json"
    answers = read_json(answer_path)
    primary = read_json(primary_path)
    assert digest(answer_path) == primary["preparation"]["answers_sha256"]
    books = {}
    for language, book in answers["books"].items():
        inventory = {pair for pair, _ in book["inventory"]}
        packets = []
        for truth, measurement in zip(answers["packets"][language], primary["books"][language]["packets"]):
            splits = evaluate(truth["pairs"], inventory)
            maximum = {field: summarize(field, splits) for field in ("unrestricted", "top_83")}
            assert maximum["top_83"]["primary_split"]["top_83"] == measurement["metrics"]["covered"]
            packets.append({"ceiling": maximum, "splits": splits})
        books[language] = {
            "packets": packets,
            "max_unrestricted_eligible_types": max(
                row["unrestricted_bindings"] for packet in packets for row in packet["splits"]
            ),
            "packets_at_20_percent": {
                field: {
                    split: sum(
                        at_threshold(packet["ceiling"][field][split][field], packet["ceiling"][field][split]["starts"])
                        for packet in packets
                    )
                    for split in ("primary_split", "best_split")
                }
                for field in ("unrestricted", "top_83")
            },
        }
    receipt = {
        "books": books, "splits_replayed": 16 * math.comb(9, 3),
        "started_utc": started, "finished_utc": utc(),
        "elapsed_seconds": round(time.monotonic() - tick, 6),
        "protocol_sha256": section_hash("### Follow-up 1 — An inventory-independent coverage ceiling"),
        "primary_answers_sha256": digest(answer_path),
        "primary_receipt_sha256": digest(primary_path),
        "script_sha256": digest(Path(__file__)),
        "command": "python3 -B scripts/work/W124/ceiling.py",
    }
    write_json(RESULTS / "ceiling.json", receipt)
    print({lang: row["packets_at_20_percent"] for lang, row in books.items()})


if __name__ == "__main__":
    main()
