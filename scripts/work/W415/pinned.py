"""Replay the exact W392 cutoff certificates without a new Eye search."""

from support import (
    OUT, ROOT, SOURCE, CHECKER, check_rup, clause_set, compile_checker, complete_witness,
    cpu, direct, encode, independent_base, load, qualify_checker, reference, rows, save, sha,
    sha_formula,
)
from guarded import Guarded, compare, independent


def build_proof(phase, primary, physical, origin, receipt, source):
    cutoff = source["cutoff"]
    frame = rows(physical, phase, cutoff)
    assert frame == rows(primary, phase, 61)
    if phase == 0:
        first = rows(primary, 0, 58)
        guarded = Guarded(first, 58, 64)
        other, top = independent(direct(physical, 0, 58), 58, 64)
        compare(guarded, other, top)
        units = guarded.units(cutoff)
        assert units == receipt["unit_literals"]
        assert sha_formula(guarded.clauses) == receipt["guarded_base_sha256"]
        other.extend((unit,) for unit in units)
        assert sha_formula(other) == receipt["checked_formula_sha256"] == source["formula_sha256"]
    else:
        clauses, top, *_ = encode(rows(primary, phase, cutoff))
        other, independent_top = independent_base(frame)
        assert independent_top == top and clause_set(other) == clause_set(clauses)
        assert sha_formula(clauses) == receipt["formula_sha256"] == source["formula_sha256"]
    proof = receipt["proof"]
    path = ROOT / proof["path"]
    if not path.is_file():
        path = origin / proof["path"]
    assert path.stat().st_size == proof["bytes"]
    assert sha(path) == proof["sha256"] == source["proof_sha256"]
    return other, top, path


def main():
    start = cpu()
    history = ROOT / "results/work/W392"
    front = load(history / "frontier.json")
    target = OUT / "eye_replay.json"
    assert not target.exists()
    primary, physical, carrier_hashes = reference()
    assert primary == physical and carrier_hashes == front["inputs"]
    path = history / "accepted_upper.json"
    witness = load(path)
    assert sha(path) == front["accepted_upper"]["sha256"]
    assert (witness["cutoff"], witness["phase"]) == (62, 0)
    upper = complete_witness(rows(physical, 0, 62), witness)
    original = front["accepted_upper"]["replay"]
    assert all(original[key] == count for key, count in upper.items())

    compile_checker()
    report = {"input_sha256": carrier_hashes, "positive": upper, "witness_sha256": sha(path),
              "checker_qualification": qualify_checker(), "checker_source_sha256": sha(SOURCE),
              "checker_binary_sha256": sha(CHECKER), "proofs": []}
    report["cpu_seconds"] = cpu() - start
    save(target, report)
    print("Eye witness", upper, flush=True)

    direct_source = load(history / "primary.json")["records"]
    archives = load(history / "archive.json")["records"]
    for phase, limit in enumerate((275, 240, 285)):
        source = front["cases"]["61"][str(phase)]["source"]
        receipt, = (r for r in (direct_source if phase == 0 else archives)
                    if (r["cutoff"], r["phase"]) == (source["cutoff"], phase))
        origin = ROOT.with_name(f"NoitaEyePuzzle-work{1 if phase == 0 else 3}")
        clauses, top, proof = build_proof(phase, primary, physical, origin, receipt, source)
        result = check_rup(clauses, top, proof, min(limit, 820 - (cpu() - start) - 1), f"eye_p{phase}")
        if result["status"] == "UNSAT":
            assert result["additions"] == source["replay"]["additions"]
        record = {"phase": phase, "source_cutoff": source["cutoff"], "proved_cutoff": 61,
                  "proof_sha256": source["proof_sha256"], "formula_sha256": source["formula_sha256"],
                  "independent_rebuild_sha256": sha_formula(clauses), **result}
        report["proofs"].append(record)
        report["cpu_seconds"] = cpu() - start
        save(target, report)
        print("Eye proof", record, flush=True)


if __name__ == "__main__":
    main()
