"""Grade P37 only after all seven solver-output hashes are in Git."""

from argparse import ArgumentParser
from pathlib import Path
import subprocess
from unittest.mock import patch

import cd2089_run as generator
import cg2100_gate as archived_gate
from cp2106_engine import verify_key
from dr2012_model import CELLS, LENGTHS, replay, support, trace
from ft1578_runtime import ROOT, awake, environment, pin, read, verify
from pr2113_p37 import OUT, OUTPUTS, SIZES, WORK, check_time, checkpoint, freeze, hard_deadline
import sf2097_cases as practice
import sf2097_search as reader


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, timeout=15)


def committed_outputs():
    path = str(OUTPUTS.relative_to(ROOT))
    revision = git("log", "-1", "--format=%H", "--", path).decode().strip()
    assert revision and git("show", f"{revision}:{path}") == OUTPUTS.read_bytes()
    return revision


def inspect_proofs(result, packet, selected_size):
    by_size = {}
    expected = set(SIZES) - ({selected_size} if selected_size is not None else set())
    assert set(map(int, result["proofs"])) == expected
    for size in SIZES:
        if size == selected_size:
            by_size[size] = dict(status="WITNESS", source="reader", legal_replay=True)
            continue
        proof = result["proofs"][str(size)]
        status = proof["status"]
        assert proof["width"] == size and status in {"KEYLESS", "WITNESS", "OPEN"}
        row = dict(status=status, cpu_s=proof.get("cpu_s", 0), cap_cpu_s=proof.get("cap_cpu_s"))
        if status == "KEYLESS":
            cert = proof["certificate"]
            log = ROOT / verify(cert["checker_log"])["path"]
            assert "s VERIFIED" in log.read_text()
            if proof["retained_trace"]:
                verify(cert["lrat"])
            row.update(proof_check="LRAT VERIFIED", checker_cpu_s=proof["rounds"][-1]["checker_cpu_s"],
                       certificate=cert, retained_trace=proof["retained_trace"])
        elif status == "WITNESS":
            witness = read(ROOT / verify(proof["witness"])["path"])
            assert verify_key(dict(packet, width=size), witness)
            row.update(source="successor", legal_replay=True, witness=proof["witness"])
        else:
            row.update(proof_check="UNCERTIFIED", reason=proof["reason"])
        by_size[size] = row
    return by_size


def grade():
    deadline = hard_deadline() - 120
    check_time(deadline)
    assert not (OUT / "STAGE2.json").exists()
    revision = committed_outputs()
    plan, manifest = freeze()
    sealed = read(OUTPUTS)
    order = manifest["opaque_order"]
    assert sealed["status"] == "SEALED" and not sealed["evaluator_opened"]
    assert sealed["packets"] == pin(ROOT / sealed["packets"]["path"])
    assert sealed["freeze"] == manifest["protocol"]
    assert sealed["opaque_order"] == order and set(sealed["outputs"]) == set(order) and len(order) == 7
    for tag in order:
        row = sealed["outputs"][tag]
        assert row["tag"] == tag and row["status"] == "FINISHED"
        verify(row["output"])
        verify(manifest["packets"][tag])
    check_time(deadline)
    checkpoint(OUT / "STAGE2_START.json", status="EVALUATOR_RELEASED",
               output_seal_commit=revision, outputs=pin(OUTPUTS))
    vault = read(ROOT / verify(manifest["evaluator"])["path"])
    root, answers, identities = vault["seed"], vault["answers"], vault["identities"]
    sizes = archived_gate.draw_sizes(root, plan["book_order"])
    assert set(answers) == set(sizes)
    with patch.object(archived_gate, "check", lambda: check_time(deadline)), patch.object(
            practice, "check", lambda: check_time(deadline)), patch.object(
            generator, "check", lambda: check_time(deadline)):
        controls, w4 = archived_gate.draw_controls(answers, root, read(ROOT / plan["geometry"]["path"]))
    assert w4 == vault["w4"]
    assert set(identities) == set(order) and set(identities.values()) == set(answers) | set(controls)
    rule = plan["recovery_rule"]
    assert rule["characters"] == CELLS == 1027 and rule["minimum_correct"] == 1007
    graded = {}
    for tag in order:
        check_time(deadline)
        role = identities[tag]
        truth = answers.get(role)
        packet = read(ROOT / manifest["packets"][tag]["path"])
        result = read(ROOT / sealed["outputs"][tag]["output"]["path"])
        selection = result["reader"]
        assert selection["status"] in reader.TERMINAL and selection["interrupted_charge"] == 0
        if truth:
            assert sizes[role] == truth["size"] == support(truth["key"])
            glyphs, planted = truth["glyphs"], truth["plaintext"]
            assert replay(truth["key"], planted, glyphs) == LENGTHS
        else:
            glyphs, parent = controls[role]
            planted = answers[parent]["plaintext"]
        assert packet["ciphertext"] == glyphs and packet["pattern"] == archived_gate.pattern(planted)
        assert archived_gate.geometry_audit(glyphs)
        if selection["key"]:
            picked = selection["key"]
            picked_case = read(ROOT / verify(picked["input"])["path"])
            picked_size = picked["key_size"]
            assert picked_case == dict(packet, width=picked_size)
            reader.witnessed(ROOT / verify(picked["witness"])["path"], picked_case, picked_size)
        else:
            picked_size = None

        scored = reader.score(dict(selection), truth)
        certificate = scored.get("certified_key")
        if certificate:
            candidate = read(ROOT / verify(certificate)["path"])
            assert support(candidate["key"]) == picked_size in SIZES
            assert replay(candidate["key"], candidate["plaintext"], glyphs) == LENGTHS
            assert trace(candidate["key"], glyphs) == candidate["plaintext"]
            assert scored["correct"] == CELLS - len(scored["differences"])
        bodies = rule["exact_reencrypted_bodies"] if picked_size is not None else 0
        assert bodies == (len(LENGTHS) if picked_size is not None else 0)
        proofs = inspect_proofs(result, packet, picked_size)
        keyless = all(row["status"] == "KEYLESS" for row in proofs.values())
        assert result["keyless"] == keyless
        witnesses = [size for size, row in proofs.items() if row["status"] == "WITNESS"]
        opened = [size for size, row in proofs.items() if row["status"] == "OPEN"]
        verdict = ("READ" if scored["read"] else "NO READ") if truth else (
            "KEYLESS" if keyless else "WITNESS" if witnesses else "OPEN")
        graded[role] = dict(opaque=tag, role="plant" if truth else "control", verdict=verdict,
                            read=scored["read"], correct=scored["correct"], chosen_size=picked_size,
                            true_size=sizes.get(role), exact_reencrypted_bodies=bodies,
                            certified_difference_positions=scored["differences"], recovery_certificate=certificate,
                            per_size=proofs, witness_sizes=witnesses, open_sizes=opened,
                            reader_status=selection["status"], reader_cpu_s=selection["cpu_s"],
                            proof_cpu_s=result["total_proof_cpu_s"],
                            cpu_s=round(selection["cpu_s"] + result["total_proof_cpu_s"], 6))
    plant_reads = sum(graded[role]["read"] for role in answers)
    keyless_controls = sum(graded[role]["verdict"] == "KEYLESS" for role in controls)
    assert len(answers) == rule["plants"] == 4 and len(controls) == rule["controls"] == 3
    passed = plant_reads >= rule["minimum_passed"] and keyless_controls == len(controls)
    proof_overruns = [
        dict(sheet=sheet, size=size, status=item["status"], charged_cpu_s=item["cpu_s"],
             allocated_cpu_s=item["cap_cpu_s"])
        for sheet, row in graded.items()
        for size, item in row["per_size"].items()
        if item.get("cap_cpu_s") is not None and item["cpu_s"] > item["cap_cpu_s"] + 1
    ]
    checkpoint(OUT / "STAGE2.json", status="PASS" if passed else "FAIL",
               reads=plant_reads, keyless_controls=keyless_controls,
               rows_in_opaque_order=[graded[identities[tag]] | {"sheet": identities[tag]} for tag in order],
               plant_requirement_met=plant_reads >= rule["minimum_passed"],
               control_requirement_met=keyless_controls == len(controls),
               total_cpu_s=round(sum(row["cpu_s"] for row in graded.values()), 6),
               proof_allocations_overrun_by_more_than_1_cpu_s=proof_overruns,
               sheets_over_combined_cap=[sheet for sheet, row in graded.items()
                                         if row["cpu_s"] > plan["combined_cap_cpu_s"]],
               output_seal_commit=revision, sealed_outputs=pin(OUTPUTS),
               evaluator_opened=True, eye_glyphs_accessed=False)


def main():
    ArgumentParser(description=__doc__).parse_args()
    environment(WORK / "tmp")
    grade()


if __name__ == "__main__":
    main()
