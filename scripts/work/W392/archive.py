"""Rebuild and independently replay exact W374 proof objects."""

from common import (
    GEN, OLD_RESULTS, ORIGIN, RESULTS, ROOT, clause_set, check_witness, cpu, direct, encode,
    independent_base, load, reference, save, sha, sha_formula, tapes,
)
from incremental_rup import verify


def archive_path(record):
    relative = record["path"]
    local = ROOT / relative
    path = local if local.is_file() else ORIGIN / relative
    assert path.parent.name == "work_W374" and path.parent.parent.name == "generated"
    assert path.stat().st_size == record["bytes"] and sha(path) == record["sha256"]
    return path


def main():
    start = cpu()
    primary, physical, input_hashes = reference()
    old = load(OLD_RESULTS / "frontier.json")
    witness_file = OLD_RESULTS / "upper_witness.json"
    assert sha(witness_file) == old["compact_witness_sha256"]
    upper = load(witness_file)
    upper["chart"] = {int(g): c for g, c in upper["chart"].items()}
    report = {
        "inputs": input_hashes,
        "upper": {"phase": upper["phase"], "cutoff": upper["cutoff"],
                  "witness_sha256": sha(witness_file),
                  **check_witness(primary, physical, upper["phase"], upper["cutoff"], upper)},
        "records": [],
    }
    prefix = load(OLD_RESULTS / "prefix_audit.json")["candidates"]
    older = [(r, 120) for r in prefix if (r["cutoff"], r["phase"]) in ((57, 0), (57, 1), (60, 2))]
    later = [(r, 210) for r in load(OLD_RESULTS / "incremental_audit.json")["candidates"]]
    for r, limit in (*older, *later):
        phase, cutoff = r["phase"], r["cutoff"]
        record = {"phase": phase, "cutoff": cutoff, "historical_status": r["status"],
                  "formula_sha256": r["formula_sha256"], "proof": r["proof"]}
        rows = direct(physical, phase, cutoff)
        assert rows == tapes(primary, phase, cutoff)
        base, top, *_ = encode(rows)
        other, other_top = independent_base(rows)
        assert top == other_top and clause_set(base) == clause_set(other)
        assert sha_formula(base) == r["formula_sha256"]
        try:
            path = archive_path(r["proof"])
        except FileNotFoundError:
            replay = {"status": "UNKNOWN", "reason": "exact proof path missing"}
        else:
            record["proof_location"] = str(path)
            replay = verify(other, top, path, limit)
            if r["status"] == replay["status"] == "UNSAT":
                assert replay["additions"] == r["replay"]["additions"]
        record["replay"] = replay
        report["records"].append(record)
        report["cpu_seconds"] = cpu() - start
        save(RESULTS / "archive.json", report)
        print("archive", cutoff, phase, replay, flush=True)


if __name__ == "__main__":
    main()
