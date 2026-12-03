"""Verify W104 seals and preserve pre-run protocol snapshots in compact form."""

import argparse
import hashlib
from pathlib import Path

import common as c


RUNS = ("main", "weighted", "opaque", "exact_rank", "factorial")
ARCHIVE = c.receipt("audit", "protocol_snapshots")


def verify_stage(cohort, stage, seal_name, seal_key):
    path = c.receipt(cohort, stage)
    expected = c.load(c.receipt(cohort, seal_name))[seal_key]
    c.verify(path, expected)


def snapshot(path, expected, archived):
    if path.exists():
        c.verify(path, expected)
        return path.read_text(encoding="utf-8")
    content = archived[path.name]
    raw = content.encode("utf-8")
    assert {"sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)} == expected
    return content


def verify(archive):
    saved = c.load(ARCHIVE)["files"] if ARCHIVE.exists() else {}
    material = {}
    versions = {
        "initial": "initial_protocol.json", "main": "main_protocol.json", "weighted": "weighted_protocol.md",
        "opaque": "opaque_protocol.md", "exact_rank": "exact_rank_protocol.md", "factorial": "factorial_protocol.md",
    }
    for cohort, filename in versions.items():
        freeze = c.load(c.receipt(cohort, "freeze"))
        material[filename] = snapshot(c.GENERATED / filename, freeze["protocol"], saved)
        for path, target in freeze["sources"].items():
            if cohort == "factorial" and Path(path).name == "factorial.py":
                correction = c.load(c.receipt("factorial", "grade_correction"))
                assert target == correction["frozen_source"]
                c.verify(c.ROOT / path, correction["corrected_source"])
                name = "factorial_frozen.py"
                material[name] = snapshot(c.GENERATED / name, target, saved)
            elif cohort == "initial" and Path(path).stem in {"generate", "grade"}:
                name = "initial_" + Path(path).name
                material[name] = snapshot(c.GENERATED / name, target, saved)
            else:
                c.verify(c.ROOT / path, target)
    for cohort in (*RUNS, "phase"):
        verify_stage(cohort, "selection", "selection_seal", "selection")
    for cohort in RUNS[:4]:
        key = "predictions" if cohort == "main" else "profiles"
        verify_stage(cohort, "predictions", "prediction_seal", key)
    verify_stage("census", "charts", "seal", "charts")
    for cohort in RUNS:
        inputs = c.load(c.receipt(cohort, "inputs"))["files"]
        for stage, metadata in inputs.items():
            path = c.datafile(cohort, stage)
            if path.exists():
                c.verify(path, metadata)
    if archive:
        c.save(ARCHIVE, {"utc": c.utc(), "files": material})
    files = [x for x in c.RESULTS.iterdir() if x.is_file()]
    sizes = {file.name: file.stat().st_size for file in files}
    assert max(sizes.values()) < 2 ** 20
    assert sum(sizes.values()) < 5 * 2 ** 20
    print(f"Verified source versions, eleven selection/profile seals, and {len(files)} compact files; total {sum(sizes.values())} bytes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", action="store_true", help="save the frozen protocol snapshots before scratch cleanup")
    verify(parser.parse_args().archive)
