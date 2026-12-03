"""Recheck the saved base certificates and the bulk-proof manifest."""

import hashlib
import json
from pathlib import Path

from replay import read_rows, verify_certificate
from screen import NAMES, OUTPUT, ROOT, SCHEDULE

BULK = ROOT / "generated/work_W068"
RECEIPTS = (
    "controls.json", "base.json", "alphabet.json", "phase_breaks.json", "multiple_phase_breaks.json",
    "fast_phase.json", "edge_tolerance.json", "book_partitions.json", "refine_books.json", "periodic.json",
    "oriented_phase.json", "sparse.json", "mixed_width.json", "sparse_optimum.json", "phase_books.json",
)


def load(name):
    return json.loads((OUTPUT / name).read_text(encoding="utf-8"))


def verify_bulk(manifest):
    path = ROOT / manifest["file"]
    assert path.parent == BULK
    if not path.exists():
        return False
    assert path.stat().st_size == manifest["bytes"]
    assert hashlib.sha256(path.read_bytes()).hexdigest() == manifest["sha256"]
    return True


def main():
    receipts = {name: load(name) for name in RECEIPTS}
    source = json.loads((ROOT / "data/derived/messages.json").read_text(encoding="utf-8"))["messages"]
    physical = tuple(read_rows(source[name]["rows"])[1:] for name in NAMES)
    labels = tuple(range(83))
    paths = [OUTPUT / name for name in RECEIPTS]
    certificate_count = 0
    replayed_edges = 0
    for width in (3, 4, 5):
        name = f"certificates_w{width}.json"
        paths.append(OUTPUT / name)
        records = load(name)
        assert len(records) == 256
        counter = 0
        for index, row in enumerate(records):
            assert row["phase_mask"] == index
            phases = tuple((index >> bit) & 1 for bit in range(len(physical)))
            kind = "overflow" if width == 5 else "duplicate"
            proof = row[kind]
            verify_certificate(physical, labels, width, SCHEDULE, phases, proof["labels"], proof["edges"], kind)
            counter += len(proof["edges"])
            certificate_count += 1
        replayed_edges += counter
        assert counter == receipts["base.json"]["widths"][str(width)]["equations_replayed"]
    manifests = [receipts["edge_tolerance.json"]["certificate"]]
    for name in ("phase_breaks.json", "multiple_phase_breaks.json"):
        manifests.extend(menu["terminal_receipt"] for menu in receipts[name]["results"].values())
    verified = sum(verify_bulk(manifest) for manifest in manifests)
    sizes = [path.stat().st_size for path in paths]
    assert set(OUTPUT.iterdir()) == set(paths)
    assert max(sizes) < 1 << 20 and sum(sizes) < 5 << 20
    for path in Path(__file__).parent.glob("*.py"):
        compile(path.read_text(encoding="utf-8"), str(path), "exec")
    print(json.dumps({"saved_base_certificates": certificate_count, "saved_equations": replayed_edges,
                      "checked_bulk_hashes": verified, "bulk_manifests": len(manifests), "result_files": len(paths),
                      "result_bytes": sum(sizes), "largest_result_bytes": max(sizes)}, sort_keys=True))


if __name__ == "__main__":
    main()
