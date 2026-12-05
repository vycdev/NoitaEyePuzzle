"""Continue sealed RUP proofs from the last addition checked by W359's watcher."""

import argparse
import re

from audit374 import eye_inputs
from certify import GEN, RESULTS, ROOT, Meter, cpu
from framing import digest, read, save
from incremental_rup import full_base, verify
from search374 import RECEIPT

RESULT = RESULTS / "prefix_audit.json"
ACCOUNT = RESULTS / "prefix_cpu.json"


def resume(primary, physical, phase, cutoff, old, cap):
    prior = old["replay"]
    if old["status"] != "UNKNOWN":
        raise ValueError("the original proof was not an unresolved replay")
    if prior["reason"] == "incremental replay CPU allowance":
        prefix = prior["additions"]
    else:
        fail = re.fullmatch(r"RUP failure at addition (\d+)", prior["reason"])
        if prior["returncode"] != 1 or fail is None:
            raise ValueError("the original proof has no count of independently checked additions")
        prefix = int(fail.group(1)) - 1
    assert prefix > 0
    proof = ROOT / old["proof"]["path"]
    assert proof.parent == GEN and digest(proof) == old["proof"]["sha256"]
    clauses, top = full_base(primary, physical, phase, cutoff, old)
    result = verify(clauses, top, proof, cap, prefix=prefix)
    return {
        "cutoff": cutoff, "phase": phase, "status": result["status"], "proof_kind": "prefix_continuation",
        "formula_sha256": old["formula_sha256"], "triplets": old["triplets"],
        "proof": old["proof"], "replay": result,
    }


def main():
    start = cpu()
    meter = Meter(ACCOUNT)
    assert not RESULT.exists()
    with meter.charge("audit"):
        control = read(RESULTS / "controls.json")["packets"][1]["shuffles"][0]
        packet = read(GEN / "controls_374001.json")["shuffle"]
        test = resume(packet, packet, 0, 25, control, 7)
        expected = read(RESULTS / "retained_shuffles.json")["records"][1]
        assert test["status"] == "UNSAT" and test["replay"]["additions"] == expected["additions"]
        primary, physical, _ = eye_inputs()
        report = read(RECEIPT)
        out = {"qualified": True, "control": test, "candidates": []}
        save(RESULT, out)
    for cutoff, phase in ((57, 0), (57, 2), (57, 1), (60, 2)):
        with meter.charge("audit"):
            row = next(r for r in report["records"] if r["cutoff"] == cutoff and r["phase"] == phase)
            result = resume(primary, physical, phase, cutoff, row, min(22, 100 - (cpu() - start) - 1.2))
            out["candidates"].append(result)
            out["cpu_seconds"] = cpu() - start
            save(RESULT, out)
            print("prefix audit", cutoff, phase, result["status"], result["replay"]["checked_suffix"], flush=True)


def resume_incremental(final=False):
    stage, previous = ("tail", "resume") if final else ("resume", "incremental")
    expected = 289365 if final else 160613
    duration = 45 if final else 120
    meter = Meter(RESULTS / f"{stage}_cpu.json")
    start = cpu()
    target = RESULTS / f"{stage}_audit.json"
    assert not target.exists()
    with meter.charge("audit"):
        prior = read(RESULTS / f"{previous}_audit.json")
        old = next(r for r in prior["candidates"] if r["cutoff"] == 62 and r["phase"] == 1)
        assert old["replay"]["additions"] == expected
        assert old["proof"]["sha256"] == "76bd2b53d8610654c8d33c7c7e527839460537b25b02bd32ad66cea8d14f7be8"
        primary, physical, _ = eye_inputs()
        result = resume(primary, physical, 1, 62, old, duration - (cpu() - start) - 1.1)
        save(target, {"candidates": [result], "cpu_seconds": cpu() - start})
        print("resume phase 1", result["status"], result["replay"]["checked_suffix"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", nargs="?", choices=("native-prefix", "resume62", "tail62"),
                        default="native-prefix")
    stage = parser.parse_args().stage
    if stage == "native-prefix":
        main()
    else:
        resume_incremental(final=stage == "tail62")
