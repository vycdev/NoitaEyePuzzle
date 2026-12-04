"""Preserve an interrupted packet without granting it a second search budget."""

import argparse
import gzip

from audit import frames, physical_rules, replay_proof
from fixtures import GENERATED, MENU, digest, dump, init, read, utc
from models import branch_menu, branch_name, projection
from split_reset import formula_hash


def record(method):
    init()
    directory = GENERATED
    if (directory / f"{method}_seal.json").exists():
        raise FileExistsError("method already complete")
    if "Cannot create proof file pointer!" not in (directory / f"{method}.log").read_text():
        raise ValueError("the registered native proof-stream failure is not in this log")
    path = directory / f"{method}.json"
    state = read(path)
    packets = read(directory / "packets.json")
    if method == "two_phase":
        packets.reverse()
    rows = state["rows"]
    packet = packets[len(rows)]
    tapes = frames(packet["bodies"])
    formula = projection(tapes, method)
    placeholder, partial = [], []
    for branch in branch_menu(method):
        name = branch_name(branch)
        placeholder.append({"branch": name, "status": "UNKNOWN", "cpu": 0.0, "conflicts": 0})
        proof_file = directory / "proofs" / f"{method}_{packet['id']}_{name}.cnfproof.gz"
        if not proof_file.exists():
            continue
        clauses = [*formula.clauses, *physical_rules(formula, method, branch)]
        with gzip.open(proof_file, "rt", encoding="ascii") as handle:
            lines = sum(1 for _ in handle)
        proof = {"file": proof_file.name, "sha256": digest(proof_file),
                 "bytes": proof_file.stat().st_size, "lines": lines}
        evidence = {"formula_sha256": formula_hash(clauses), "proof": proof}
        evidence["replay"] = replay_proof(clauses, formula.size, evidence)
        evidence["branch"] = name
        partial.append(evidence)
    interrupt_path = directory / f"{method}_interruption.json"
    if interrupt_path.exists():
        raise FileExistsError("native interruption already recorded")
    dump(interrupt_path, {"utc": utc(), "packet_id": packet["id"], "raw_rows_before": len(rows),
                          "reason": "native proof stream could not open",
                          "allocated_cpu_seconds": 30, "partial_proofs": partial})
    rows.append({"id": packet["id"], "cpu": 30.0, "cap": 30, "projection_cpu": 0.0, "wall": 0.0,
                 "projection_variables": formula.size, "projection_clauses": len(formula.clauses),
                 "projection": placeholder, "lift": [], "full": None, "packet_deadline_exceeded": True,
                 "interrupted": True})
    dump(path, state)
    print(method, "recorded interrupted packet as UNKNOWN", packet["id"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("method", choices=MENU)
    record(parser.parse_args().method)
