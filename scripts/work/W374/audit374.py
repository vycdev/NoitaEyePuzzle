"""Reproduce the W359 certificates and read the row geometry independently."""

from collections import Counter

from certify import GEN, native_check, sha_formula
from decision import complement, independent_cnf, projection, replay_binary
from framing import (
    DERIVED, GEN as OLD_GEN, RESULTS as OLD_RESULTS, digest, exposure, from_physical,
    indexed, indexed_scan, ledger, read,
)
from onehot import PHASE_ORDER, clause_set, replay, tapes


def eye_inputs():
    archive = read(OLD_RESULTS / "framing.json")
    assert set(archive["input_sha256"]) == {"messages.json", "trigrams.csv"}
    for filename, sha in archive["input_sha256"].items():
        assert digest(DERIVED / filename) == sha
    primary, physical = ledger(), from_physical()
    assert primary == physical
    for phase in PHASE_ORDER:
        left, right = indexed(primary, phase), indexed_scan(physical, phase)
        assert left == right
        assert exposure(primary, left) == archive["exposures"][str(phase)]
    return primary, physical, archive["input_sha256"]


def archived_proof(row, base, top, stem, limit):
    details = row["proof"]
    path = OLD_GEN / f"{stem}.rup.gz"
    assert details["path"] == f"generated/work_W359/{path.name}"
    assert details["sha256"] == digest(path) and details["bytes"] == path.stat().st_size
    audited = native_check(base, top, path, f"archive_{stem}", limit)
    assert audited["status"] == "UNSAT"
    assert audited["additions"] == row["replay"]["verified_additions"]
    return {"sha256": details["sha256"], **audited}


def load_witness(path, wanted):
    assert digest(path) == wanted
    data = read(path)
    if "chart" in data:
        data["chart"] = {int(g): c for g, c in data["chart"].items()}
    return data


def reproduce(primary, physical, meter):
    audit = {"raw25": [], "late": []}
    for phase in sorted(PHASE_ORDER):
        stem = f"eye_free_{phase}"
        prev = read(OLD_RESULTS / f"{stem}.json")
        main = tapes(primary, phase, 25)
        checked = tapes(physical, phase, 25, independent=True)
        base, top, *_ = projection(main)
        rival, other_top = independent_cnf(checked)
        assert main == checked and top == other_top
        assert prev["formula_sha256"] == sha_formula(base) and clause_set(base) == clause_set(rival)
        proof = archived_proof(prev, rival, top, stem, min(30, meter.left("audit")))
        audit["raw25"].append({"phase": phase, "triplets": sum(map(len, checked.values())),
                               "formula_sha256": prev["formula_sha256"], "proof": proof})
    for cutoff in (52, 78):
        for phase in sorted(PHASE_ORDER):
            stem = f"alignment_late_free_{phase}_{cutoff}"
            prev = read(OLD_RESULTS / f"{stem}.json")
            main = tapes(primary, phase, cutoff)
            checked = tapes(physical, phase, cutoff, independent=True)
            assert main == checked and len(checked) == prev["tapes"]
            assert sum(map(len, checked.values())) == prev["triplets"]
            binary_path = OLD_GEN / f"{stem}_projection.json"
            binary = load_witness(binary_path, prev["projection"]["witness_sha256"])
            members = set(binary["members"])
            assert 64 in members and set(binary["states"]) == set(checked)
            replay_binary(checked, members, binary["states"])
            full = prev["complement"]
            base, top, *_ = complement(checked, members)
            assert full["formula_sha256"] == sha_formula(base)
            row = {"phase": phase, "cutoff": cutoff, "triplets": prev["triplets"],
                   "projection_members": len(members), "projection_valid": True,
                   "complement": full["status"], "formula_sha256": full["formula_sha256"]}
            if full["status"] == "UNSAT":
                row["proof"] = archived_proof(full, base, top, f"{stem}_complement",
                                              min(20, meter.left("audit")))
            else:
                assert full["status"] == "SAT"
                wpath = OLD_GEN / f"{stem}_complement.json"
                witness = load_witness(wpath, full["witness_sha256"])
                assert {g for g, c in witness["chart"].items() if c == 0} == members
                row.update(profiles=replay(checked, witness["chart"], witness["states"]),
                           class_sizes=Counter(witness["chart"].values()),
                           witness_sha256=full["witness_sha256"])
            audit["late"].append(row)
    return audit
