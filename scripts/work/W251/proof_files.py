"""Reproduce the DIMACS frame and invoke a standalone watched-literal replay."""

import json
from pathlib import Path
import subprocess

from origins import BULK, prior


def build_checker(name="check_rup"):
    BULK.mkdir(parents=True, exist_ok=True)
    binary = BULK / name
    subprocess.run(["c++", "-O3", "-Wall", "-Wextra", "-std=c++17",
                    str(Path(__file__).with_name("check_rup.cpp")), "-o", str(binary)], check=True)
    return binary


def write_cnf(path, clauses, variables):
    with path.open("w") as stream:
        stream.write(f"p cnf {variables} {len(clauses)}\n")
        for clause in clauses:
            stream.write(" ".join([*(str(literal) for literal in clause), "0"]) + "\n")


def write_rup(path, lines):
    with path.open("w") as stream:
        stream.writelines(f"{line}\n" for line in lines)


def run_checker(binary, cnf, proof, timeout=60):
    try:
        correct = subprocess.run([str(binary), str(cnf), str(proof)], capture_output=True,
                                 text=True, timeout=timeout)
    except subprocess.TimeoutExpired as error:
        raise TimeoutError("Standalone proof checker timed out") from error
    if correct.returncode != 0:
        raise ValueError(f"Standalone proof replay failed: {correct.stderr.strip()}")
    return json.loads(correct.stdout)


def qualify_checker(binary):
    cnf, proof = BULK / "rup_control.cnf", BULK / "rup_control.rup"
    clauses = [[1, 2], [1, -2], [-1, 2], [-1, -2]]
    write_cnf(cnf, clauses, 2)
    write_rup(proof, ["1 0", "0"])
    accepted = run_checker(binary, cnf, proof)
    if accepted != {"additions": 2, "premise_indices": [0, 1, 2, 3], "proof_indices": [0, 1]}:
        raise ValueError("Checker did not recover the complete tiny premise slice")
    failures = 0
    for reduced, altered in ((clauses, ["0"]), (clauses[:-1], ["1 0", "0"]),
                             (clauses, ["1 1 0", "0"])):
        write_cnf(cnf, reduced, 2)
        write_rup(proof, altered)
        try:
            run_checker(binary, cnf, proof)
        except ValueError:
            failures += 1
        else:
            raise ValueError("Standalone checker accepted a corrupted proof")
    return {"valid": accepted, "corruptions_rejected": failures}


def file_pin(path):
    return {"bytes": path.stat().st_size, "sha256": prior.placement.sha(path)}
