"""Transfer verified phase coverage past an omitted atlas window."""

import gzip
import hashlib
import itertools
import json
import time
from collections import Counter

import copies
import trial


def exhaustive_small():
    subsets = ((0,), (1,), (0, 1))
    rectangles = [sum(1 << (x * 2 + y) for x in a for y in b) for a, b in itertools.product(subsets, repeat=2)]
    checked, strict = 0, 0
    for blocks in itertools.product(rectangles, repeat=3):
        used = 0
        fresh_sizes = []
        for b in blocks:
            fresh_sizes.append(bin(b & ~used).count("1"))
            used |= b
        for supports in itertools.product(range(4), repeat=3):
            for window in (1, 2):
                kept = [i for i in range(3) if not supports[i] & window]
                bound = sum(fresh_sizes[i] for i in kept)
                union = 0
                for i in kept:
                    union |= blocks[i]
                direct = bin(union).count("1")
                assert bound <= direct
                checked += 1
                strict += bound < direct
    return {"tiny_checked": checked, "tiny_strict": strict}


def scan(row, windows, compressed):
    group = row["group"]
    keys = list(windows)[:5] if group == copies.GROUPS[0] else list(windows)[5:18]
    original = row["proof_file"]
    member_sets = {k: set(windows[k]) for k in keys}
    edges = windows[group]
    membership = [sum(1 << i for i, key in enumerate(keys) if edge in member_sets[key]) for edge in edges]
    assert all(membership)
    path = trial.ROOT / original["path"]
    if original["path"] in compressed and not path.is_file():
        read = gzip.open(trial.ROOT / compressed[original["path"]]["path"], "rb")
    else:
        read = path.open("rb")
    digest = hashlib.sha256()
    bytes_read = 0
    support_weight = Counter()
    direct_count = Counter()
    blocks, samples, verified = 0, 0, 0
    with read:
        for line in read:
            digest.update(line)
            bytes_read += len(line)
            record = line.split()
            if record[0] == b"D":
                assert verified == int(record[3]) == row["verified"] and len(record) == 6
                assert int(record[4]) == int(record[5]) == 0
                continue
            assert record[0] == b"C" and len(record) == 6 + 2 * int(record[5])
            added = int(record[4])
            support = [int(edge) for edge in record[6::2]]
            touched = 0
            for index in support:
                touched |= membership[index]
            blocks += 1
            if blocks <= 12 or blocks % 4093 == 0:
                members = {edges[i] for i in support}
                direct = sum(1 << i for i, key in enumerate(keys) if members & member_sets[key])
                assert direct == touched
                samples += 1
            verified += added
            support_weight[touched] += added
    assert blocks == row["checked_blocks"] and verified == row["candidate_count"]
    assert bytes_read == original["bytes"] and digest.hexdigest() == original["sha256"]
    left = {}
    for i, key in enumerate(keys):
        bit = 1 << i
        # Two equivalent totals, from kept partitions and from their complement.
        eligible = sum(w for pattern, w in support_weight.items() if not pattern & bit)
        used = sum(w for pattern, w in support_weight.items() if pattern & bit)
        direct_count[key] = eligible
        assert verified - used == eligible
        left[key] = verified - eligible
    return {
        "group": group, "route": row["route"], "checked_blocks": blocks,
        "sample_support_checks": samples, "original_tuple_count": verified,
        "omission_retained_lower_bound": dict(direct_count), "residual": left,
    }


def main():
    begin = time.perf_counter()
    control = exhaustive_small()
    decisions_path = trial.RESULTS / "independent_phases.json"
    archive_path = trial.RESULTS / "phase_proof_storage.json"
    decisions = json.loads(decisions_path.read_text(encoding="utf-8"))
    storage = json.loads(archive_path.read_text(encoding="utf-8"))
    assert storage["source"] == trial.pin(decisions_path)
    compressed = {pair["original"]["path"]: pair["archive"] for pair in storage["stored"]}
    windows, _ = copies.atlas_windows()
    rows = [scan(r, windows, compressed) for r in decisions["groups"] if r["start_raw"] == 1]
    assert len(rows) == 4
    report = {"controls": control, "rows": rows, "wall_seconds": time.perf_counter() - begin, "utc": trial.utc(),
              "census": trial.pin(decisions_path), "storage": trial.pin(archive_path)}
    trial.save(trial.RESULTS / "omission_reuse.json", report)
    print(json.dumps({"controls": control, "rows": rows, "wall_seconds": report["wall_seconds"]}))


if __name__ == "__main__":
    main()
