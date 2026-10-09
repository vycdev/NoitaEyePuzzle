"""Key-independent recurrence/inventory certificate for static history deletion.

No key search or plaintext scoring. Python >=3.10, standard library only.
"""

import argparse
import hashlib
import itertools
import json
from pathlib import Path
import time

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "results/history_exclusion_v1"


def save_new(path, value):
    with Path(path).open("x", encoding="utf-8", newline="\n") as f:
        json.dump(value, f, indent=2, sort_keys=True)
        f.write("\n")


def minimum_gap(body):
    """Minimum distinct interior labels between consecutive equal outputs."""
    last, candidates = {}, []
    for end, value in enumerate(body):
        if value in last:
            start = last[value]
            interior = sorted(set(body[start + 1:end]))
            candidates.append((len(interior), start, end, value, interior))
        last[value] = end
    if not candidates:
        return None
    g, start, end, value, interior = min(candidates)
    return {"distinct_between": g, "start": start, "end": end,
            "label": value, "interior_labels": interior}


def encode(order, k, initial, ranks):
    recent, outputs = list(initial), []
    assert len(recent) <= k and len(recent) == len(set(recent))
    for d in ranks:
        available = [c for c in order if c not in recent]
        c = available[d]
        outputs.append(c)
        recent = ([c] + recent)[:k]
    return outputs


def decode(order, k, initial, outputs):
    recent, ranks = list(initial), []
    for c in outputs:
        available = [v for v in order if v not in recent]
        if c not in available:
            return None
        ranks.append(available.index(c))
        recent = ([c] + recent)[:k]
    return ranks


def controls():
    start = time.monotonic()
    support_cases = transitions = roundtrips = 0
    for n in range(2, 6):
        for order in itertools.permutations(range(n)):
            positions = {c: i for i, c in enumerate(order)}
            for k in range(n):
                m = n - k
                for mask in range(1, 1 << m):
                    book = [d for d in range(m) if mask & (1 << d)]
                    observed = set()
                    for deleted in itertools.combinations(order, k):
                        available = [c for c in order if c not in deleted]
                        for d in book:
                            p = positions[available[d]]
                            assert d <= p <= d + k
                            observed.add(p)
                            transitions += 1
                    predicted = {d + h for d in book for h in range(k + 1)}
                    assert observed == predicted
                    assert len(observed) <= (k + 1) * len(book)
                    if book == list(range(min(book), max(book) + 1)):
                        assert len(observed) == len(book) + k
                    support_cases += 1
            assert time.monotonic() - start < 60, "Control budget exceeded"
    for n in range(2, 5):
        for order in itertools.permutations(range(n)):
            for k in range(n):
                for initial_size in range(k + 1):
                    for initial in itertools.permutations(order, initial_size):
                        for word in itertools.product(range(n - k), repeat=4):
                            outputs = encode(order, k, initial, word)
                            assert decode(order, k, initial, outputs) == list(word)
                            witness = minimum_gap(outputs)
                            assert witness is None or witness["distinct_between"] >= k
                            roundtrips += 1
            assert time.monotonic() - start < 60, "Control budget exceeded"
    # Boundary controls include k=0, an exact k=2 return, and a forbidden return.
    assert minimum_gap([0, 0])["distinct_between"] == 0
    assert minimum_gap([0, 1, 0])["distinct_between"] == 1
    assert decode([0, 1, 2], 2, [], [0, 1, 0]) is None
    sharp = encode([0, 1, 2], 2, [2, 1], [0] * 6)
    assert sharp == [0, 1, 2, 0, 1, 2]
    assert minimum_gap(sharp)["distinct_between"] == 2
    assert minimum_gap([0, 1, 2]) is None
    return {"status": "PASS_LITERAL_CONTROLS", "support_cases": support_cases,
            "literal_transitions": transitions, "literal_roundtrips": roundtrips,
            "history_policy": "All initial distinct histories of lengths 0..k for roundtrips",
            "sharp_k2_stream": sharp, "elapsed_seconds": time.monotonic() - start,
            "eye_inputs_read": 0}


def actual(input_path):
    freeze = json.loads((RECORD / "FROZEN_v2.json").read_text())
    for row in freeze["files"]:
        assert hashlib.sha256((ROOT / row["path"]).read_bytes()).hexdigest() == row["sha256"]
    ctrl = json.loads((RECORD / "CONTROLS.json").read_text())
    assert ctrl["status"] == "PASS_LITERAL_CONTROLS"
    protocol = json.loads((RECORD / "PROTOCOL.json").read_text())
    assert Path(input_path).resolve() == (ROOT / protocol["input"]["path"]).resolve()
    raw = Path(input_path).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == protocol["input"]["sha256"]
    packet = json.loads(raw)
    rows = packet["body_rows"]
    assert len(rows) == 8
    bodies = [(row[0], row[1]) for row in rows]
    assert sum(len(b) for _, b in bodies) == 914
    assert all(isinstance(c, int) and 0 <= c < 83 for _, b in bodies for c in b)
    stats = []
    pooled = set()
    for name, body in bodies:
        pooled.update(body)
        gap = minimum_gap(body)
        assert gap is not None, "Use a vacuous N-1 memory bound for a nonrepeating body; not expected here"
        d, g = len(set(body)), gap["distinct_between"]
        stats.append({"name": name, "length": len(body), "distinct": d,
                      "memory_upper_bound": g, "gap_witness": gap,
                      "body_specific_memory_book_lower_bound": (d + g) // (g + 1),
                      "body_specific_memory_interval_lower_bound": max(1, d - g)})
    global_g = min(row["memory_upper_bound"] for row in stats)
    for row in stats:
        row["common_memory_body_book_lower_bound"] = (row["distinct"] + global_g) // (global_g + 1)
    d = len(pooled)
    return {"status": "DETERMINISTIC_FAMILY_CERTIFICATE", "input_sha256": protocol["input"]["sha256"],
            "freeze_sha256": hashlib.sha256((RECORD / "FROZEN_v2.json").read_bytes()).hexdigest(),
            "indices": "Zero-based, marker-omitted body; every symbol is an output; no hidden interior events/resets",
            "bodies": stats, "common_memory_upper_bound": global_g,
            "pooled_distinct": d, "pooled_labels": sorted(pooled),
            "common_order_book_lower_bound": (d + global_g) // (global_g + 1),
            "common_order_interval_lower_bound": max(1, d - global_g),
            "independent_order_book_common_memory_lower_bound": max(row["common_memory_body_book_lower_bound"] for row in stats),
            "limits": "Bounds are necessary, not a compatible key, exact minimum or plaintext. Separate body memories use separate gap bounds. This is reused first-eight input, not a holdout or key recovery."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["controls", "actual"])
    parser.add_argument("--input", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    result = controls() if args.mode == "controls" else actual(args.input)
    save_new(args.output, result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
