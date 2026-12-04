"""Generate and independently replay exact native bag menus, retaining compact receipts."""

from argparse import ArgumentParser
from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path
import subprocess
import time

import numpy as np

from bags import ARMS, BULK, OUT, csv_bodies, groups_at, physical_bodies, read_json, vectors
from fixtures import fixtures, literal_domains

BINARY = BULK / "relaxed"


def packet(path, bodies, n, groups):
    rows = [[n, len(bodies), len(groups)],
            *([len(body), *body] for body in bodies),
            *([len(group), *group] for group in groups)]
    path.write_text("".join(" ".join(map(str, row)) + "\n" for row in rows), encoding="utf-8")


def two_routes(stem, n, physical, csv, groups, lead, seconds):
    outputs = []
    workers = {}
    for source, bodies, method in (("physical", physical, "prefix"), ("csv", csv, "projected")):
        path = BULK / f"{stem}_{source}.txt"
        menu = BULK / f"{stem}_{source}_{lead}.bin"
        packet(path, bodies, n, groups)
        found = subprocess.run([BINARY, path, menu, str(lead), method, str(seconds)],
                               capture_output=True, text=True, check=True)
        *counts, visits, cpu = found.stdout.split()
        workers[source] = {"per_size": list(map(int, counts)), "visits": int(visits),
                           "cpu_seconds": float(cpu)}
        outputs.append(menu)
    assert workers["physical"]["per_size"] == workers["csv"]["per_size"]
    assert workers["physical"]["visits"] == workers["csv"]["visits"]
    digests = []
    with outputs[0].open("rb") as a, outputs[1].open("rb") as b:
        h = hashlib.sha256()
        while True:
            left, right = a.read(1 << 20), b.read(1 << 20)
            assert left == right
            if not left:
                break
            h.update(left)
        digests.append(h.hexdigest())
    data = np.fromfile(outputs[1], dtype=np.uint8).reshape((-1, 6))
    assert np.bincount(data[:, 0], minlength=6)[1:].tolist() == workers["csv"]["per_size"]
    return data, {"records": len(data), "sha256": digests[0], "workers": workers}


def unpack(data):
    return [tuple(map(int, row[1:1 + row[0]])) for row in data]


def qualification(utc):
    start = time.process_time()
    checks = []
    for name, n, _, _, bodies in fixtures():
        if name not in ("opposite_strict_starts", "opposite_broad_starts",
                        "nested_opening", "changed_277001"):
            continue
        for width in (0, 5, 9):
            clusters = groups_at(bodies, width)
            for lead in (1, 2):
                prefix = f"native_{name}_{width}_{lead}"
                data, receipt = two_routes(prefix, n, bodies, bodies, clusters, lead, 3)
                actual = set(unpack(data))
                target = set()
                for size in range(1, min(n, 5) + 1):
                    for bag in combinations(range(n), size):
                        raw = literal_domains(bodies, bag, lead)
                        if all(any(all(raw[p] & (1 << i) for p in group)
                                   for i in range(len(vectors(len(bag), lead)))) for group in clusters):
                            target.add(bag)
                assert actual == target
                receipt.update(fixture=name, lead=lead, width=width)
                checks.append(receipt)
    data = {"utc": utc, "fixtures": checks, "cpu_seconds": time.process_time() - start}
    (OUT / "native_qualification.json").write_text(json.dumps(data, indent=2) + "\n",
                                                    encoding="utf-8")
    print("native exact catalogs", len(checks), data["cpu_seconds"], flush=True)


def audit(utc):
    source = {}
    for arm in ("first9", "first5"):
        a, b = [BULK / f"native_{arm}_{route}_2.bin" for route in ("physical", "csv")]
        assert a.stat().st_size == b.stat().st_size
        left, right = [path.read_bytes() for path in (a, b)]
        assert left == right and len(left) % 6 == 0
        data = np.frombuffer(left, dtype=np.uint8).reshape((-1, 6))
        counts = np.bincount(data[:, 0], minlength=6)
        assert not counts[0] and len(counts) == 6 and counts[1] == 83
        # These receipts are only written after both native invocations finish successfully.
        assert (OUT / f"demoted_{arm}.json").exists()
        source[arm] = {"files": [a.name, b.name], "bytes_per_file": len(left),
                       "records": len(data), "counts_by_size": counts[1:].tolist(),
                       "sha256": hashlib.sha256(left).hexdigest()}
    payload = {"utc": utc, "same_bytes": True, "catalogs": source}
    (OUT / "native_audit.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(source, flush=True)


def main():
    parser = ArgumentParser()
    parser.add_argument("--utc", required=True)
    parser.add_argument("--audit", action="store_true")
    args = parser.parse_args()
    if args.audit:
        audit(args.utc)
    else:
        qualification(args.utc)


if __name__ == "__main__":
    main()
