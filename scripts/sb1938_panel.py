"""Freeze, run, and grade the Finnish W4 600-letter practice panel."""

import os
from pathlib import Path
from stat import S_IMODE
from subprocess import CalledProcessError
import sys

import sf1934_panel as precedent
from sb1938_menus import REHEARSAL, SCHEDULE, archive_inputs, panel_menus, rehearsal_menus
from sb1938_run import (
    FF_CPU, OUT, P18, P19, PROPOSAL_CPU, RESERVE, ROOT, TOTAL_CPU, WORK, awake, begin,
    certify, checkpoint, configure, frontier_read, inherited, pin, read, receipt,
    remaining, setup, verify, wiring, write,
)
from sb1938_sources import make_panel, wiring as generation
from se1731_panel import checked, confirm_pushed, git
from wr1784_runtime import push

PLANTS = ("S1", "S2", "S3", "S4")
PANEL = tuple(case for deck in PLANTS for case in (deck, f"{deck}-shuffle"))
VAULT = WORK / "evaluator/sealed.json"
RULES = dict(precedent.DESIGN_RULES, proposal_cpu_seconds=PROPOSAL_CPU,
             menu_rule="Run the selected fixed indices in frozen 1791 order with inherited seeds and work counts. "
                       "Charge each start and keep timing even if the cap stops it. Use 1896 arm A menus and the 1894 flag rule.",
             portfolio="Run ff1930-v2 first at 1000 solver CPU seconds. Run 1896 arm A only after a frontier "
                       "keyless proof and give it the remaining allowance out of 1500 solver CPU seconds. "
                       "Each shuffle gets the same allowances, with early exit only on a terminal verdict.",
             rehearsal_gate="Choose P19 unless P18 reads at least as many rehearsals and saves over 15% of "
                            "combined proposal CPU across R1 and R2. The chosen rule must read at least one "
                            "rehearsal, and the P19 shuffle must be proved keyless by the complete portfolio.",
             gate="Pass with at least three qualifying decks, four shuffles proved keyless, and zero wrong keys. "
                  "Either kind of cap is a failure. A key with fewer than 98% correct letters fails the deck.",
             deferred="When fewer than 9000 awake seconds remain at the Stage 1 checkpoint, "
                      "push the design and sealed packet commitments only.",
             isolated_vault="Store the answer in the lane 1 evaluator directory with mode 000 before solving. "
                            "Readers get packet and menu paths only.")


def pin_method():
    return [pin(ROOT / "scripts" / name) for name in (
        "sb1938_run.py", "sb1938_menus.py", "sb1938_sources.py", "sb1938_panel.py",
        "sf1934_inputs.py", "sf1934_panel.py", "sf1934_run.py", "sj1902_intake.py",
        "sj1902_run.py", "sj1902_grade.py", "wr1784_worker.py", "wr1784_runtime.py",
        "lw1780_data.py", "ctw1873_practice.py", "eg1279_detect.cpp", "cp1876_allocate.py",
        "rc1879_moves.py", "if1878_floor.py", "ft1578_runtime.py", "se1731_panel.py")]


def check_freeze(record):
    checks = [*record["method"], record["assets"], record["schedule"], record["source_audit"],
              record["geometry"]]
    assets = read(checked(record["assets"]))
    checks += assets["code"] + list(assets["assets"].values())
    checks += [assets[name] for name in ("detector", "v2_freeze", "v1_freeze", "arm_freeze")]
    for spec in checks:
        verify(spec)
    for spec in record.get("packets", {}).values():
        verify(spec["packet"])
        verify(spec["mask"])


def freeze_rehearsal():
    path = receipt("REHEARSAL_FREEZE")
    if not path.exists():
        archive = archive_inputs()
        checkpoint("REHEARSAL_FREEZE", "FROZEN_BEFORE_READERS", rules=RULES, P19=P19, P18=P18,
                   rehearsal=archive, method=pin_method(), assets=pin(receipt("ASSETS")),
                   schedule=pin(SCHEDULE), source_audit=pin(receipt("SOURCES")),
                   geometry=pin(generation.geometry.FRAME),
                   diagnostic=dict(reader="ff1926-v1", rule="P19", cases=["R1", "R2"],
                                   solver_cpu_seconds=FF_CPU, gate_credit=False))
    record = read(path)
    try:
        confirm_pushed(path)
    except CalledProcessError:
        files = [ROOT / spec["path"] for spec in record["method"] if Path(spec["path"]).name.startswith("sb1938_")]
        push("Freeze Finnish W4 proposal completion and reader portfolio", [
            path, *files, *(p for p in sorted(OUT.glob("*.json")) if p != path)])
    assert confirm_pushed(path)
    check_freeze(record)
    return record["rehearsal"]


def decide(case, label, spec, diagnostic=False):
    previous = read(receipt(f"DECISION_{label}"))
    if previous:
        verify(previous["packet"])
        verify(previous["menu"])
        return previous
    begin(f"DECISION_{label}")
    menu_label = label.removesuffix("-v1")
    menu = read(receipt(f"MENU_{menu_label}"))
    assert menu["case"] == case
    key, stages = None, {}
    status = menu["status"]
    if status == "COMPLETE":
        end = awake() + remaining() - RESERVE
        domain = menu["choices"]["arms"]["A"]["input"]
        engine = "ff1926_frontier" if diagnostic else "fr1930_frontier"
        reader_name = "ff1926-v1" if diagnostic else "ff1930-v2"
        front, key = frontier_read(label, spec, domain, engine, FF_CPU, end)
        stages[reader_name] = front
        status = front["status"]
        if not diagnostic and status in inherited.FRONTIER_PROOFS and front["solver_cpu_seconds"] <= FF_CPU:
            arm_budget = TOTAL_CPU - front["solver_cpu_seconds"]
            with wiring():
                arm, key = inherited.arm_read(label, spec, domain, arm_budget, end)
            stages["1896 arm A"] = arm | {"allowance": arm_budget}
            status = arm["status"]
    replay, witness, error = None, None, None
    if key is not None:
        output = WORK / "solve" / f"{label}.witness.json"
        write(output, key)
        witness = pin(output)
        try:
            replay = inherited.sealed.validate_key(read(checked(spec["packet"])), key)
        except AssertionError as exc:
            status, error = "WRONG_KEY", repr(exc)
    solver_cpu = sum(row["solver_cpu_seconds"] for row in stages.values())
    assert solver_cpu <= TOTAL_CPU or status == "CAPPED"
    return checkpoint(f"DECISION_{label}", status, case=case, stages=stages, found=key is not None,
                      last_reader=next(reversed(stages), None), replay=replay, witness=witness,
                      error=error, packet=spec["packet"], mask=spec["mask"],
                      solver_cpu_seconds=solver_cpu, proposal_cpu_seconds=menu["proposal_cpu_seconds"],
                      menu=pin(receipt(f"MENU_{menu_label}")))


def grade_case(spec, decision, truth=None, diagnose=True):
    packet = read(checked(spec["packet"]))
    assert decision["packet"] == spec["packet"]
    menu = read(checked(decision["menu"]))
    grade = {name: decision[name] for name in (
        "status", "found", "replay", "solver_cpu_seconds", "proposal_cpu_seconds")}
    grade.update(reader=decision["last_reader"], starts=menu["starts"],
                 reader_stages={k: v["status"] for k, v in decision["stages"].items()})
    if truth is None:
        grade.update(keyless=not decision["found"] and decision["status"] == "PROVED_KEYLESS",
                     wrong_key=decision["found"])
        return grade
    certificate = None
    if grade["replay"]:
        certificate = certify(packet, truth, read(checked(decision["witness"])))
    grade.update(correct_letters=certificate["correct"] if certificate else None,
                 read=bool(certificate and certificate["read"]), certificate=certificate)
    grade["wrong_key"] = decision["found"] and not grade["read"]
    if diagnose and not grade["read"]:
        stages = decision["stages"] | {"ff1926-v1": decision["stages"].get(
            "ff1930-v2", decision["stages"].get("ff1926-v1", {}))}
        grade["oracle"] = precedent.diagnose(packet, truth, decision | {"stages": stages})
    return grade


def rehearsal():
    assert read(receipt("STAGE0"))["status"] == "PASS"
    begin("STAGE1")
    archive = freeze_rehearsal()
    configure()
    rehearsal_menus(archive)
    specs = archive["packets"]
    decisions = {rule: {case: decide(case, f"{case}-{rule}", specs[case])
                         for case in ("R1", "R2")} for rule in ("P19", "P18")}
    shuffle = decide("R1-shuffle", "R1-shuffle-P19", specs["R1-shuffle"])
    diagnostics = {case: decide(case, f"{case}-P19-v1", specs[case], diagnostic=True)
                   for case in ("R1", "R2")}
    answers = read(checked(archive["evaluator"]))
    scores = {rule: {case: grade_case(specs[case], decision, answers[case]["key"])
                     for case, decision in rows.items()} for rule, rows in decisions.items()}
    control = grade_case(specs["R1-shuffle"], shuffle)
    reads = {rule: sum(row["read"] for row in rows.values()) for rule, rows in scores.items()}
    costs = {rule: sum(row["proposal_cpu_seconds"] for row in rows.values())
             for rule, rows in scores.items()}
    savings = 1 - costs["P18"] / costs["P19"]
    chosen = "P18" if reads["P18"] >= reads["P19"] and savings > .15 else "P19"
    passed = reads[chosen] >= 1 and control["keyless"]
    diag = {case: grade_case(specs[case], decision, answers[case]["key"], diagnose=False)
            for case, decision in diagnostics.items()}
    return checkpoint("STAGE1", "PASS" if passed else "FAIL", chosen=chosen, reads=reads,
                      scores=scores, shuffle=control, ungraded_v1=diag,
                      proposal_cpu_seconds=costs, p18_fraction_saved=savings,
                      new_proposal_cpu_seconds=sum(read(receipt(f"MENU_{case}-P19"))[
                          "new_proposal_cpu_seconds"] for case in REHEARSAL))


def preregister():
    stage = read(receipt("STAGE1"))
    assert stage["status"] == "PASS"
    if not receipt("STAGE2_START").exists():
        begin("STAGE2")
    design = receipt("PANEL_DESIGN")
    protocol = receipt("PROTOCOL")
    if not design.exists():
        freeze = read(receipt("REHEARSAL_FREEZE"))
        method = {k: freeze[k] for k in ("method", "assets", "schedule", "source_audit", "geometry")}
        checkpoint("PANEL_DESIGN", "FROZEN_BEFORE_DRAW", rules=RULES, **method,
                   rehearsal=pin(receipt("STAGE1")), proposal_rule=stage["chosen"],
                   proposal_order=P18 if stage["chosen"] == "P18" else P19, case_order=PANEL,
                   resume_required=stage["remaining_awake_seconds"] < 9000)
    try:
        confirm_pushed(design)
    except CalledProcessError:
        push("Preregister the sealed Finnish 600 practice panel",
             [design, *sorted(OUT.glob("MENU_R*.json")), *sorted(OUT.glob("DECISION_R*.json")),
              receipt("STAGE1_START"), receipt("STAGE1"), receipt("STAGE2_START")])
    assert confirm_pushed(design)
    record = read(design)
    check_freeze(record)
    if not protocol.exists():
        assert not VAULT.exists()
        packets, vault = make_panel()
        fields = {k: v for k, v in record.items()
                  if k not in ("utc", "awake_seconds", "remaining_awake_seconds", "status")}
        checkpoint("PROTOCOL", "PACKETS_AND_VAULT_COMMITTED", **fields, packets=packets,
                   vault=vault, pre_draw_design=pin(design))
    result = read(protocol)
    check_freeze(result)
    lock_check()
    try:
        commit = confirm_pushed(protocol)
    except CalledProcessError:
        commit = push("Commit the step 1938 packet and locked vault hashes", [protocol])
    assert confirm_pushed(protocol) == commit
    return result, commit


def lock_check():
    assert S_IMODE(VAULT.stat().st_mode) == 0 and not os.access(VAULT, os.R_OK)


def solve_panel():
    protocol, protocol_commit = preregister()
    if protocol["resume_required"]:
        return checkpoint("STAGE2", "PREREGISTERED_FOR_NEXT_STEP", protocol_commit=protocol_commit,
                          packets=pin(receipt("PROTOCOL")), decisions={})
    configure()
    lock_check()
    commits = {}
    specs = protocol["packets"]
    for index in range(0, len(PANEL), 2):
        cases = PANEL[index:index + 2]
        begin(f"BLIND_PAIR_{index // 2 + 1}")
        panel_menus({case: specs[case] for case in cases}, protocol["proposal_order"])
        for case in cases:
            decision = receipt(f"DECISION_{case}")
            if not decision.exists():
                decide(case, case, specs[case])
            try:
                commits[case] = confirm_pushed(decision)
            except CalledProcessError:
                commits[case] = push(f"Seal the Finnish W4 decision for {case}",
                                     [decision, receipt(f"ROOT_{case}"), receipt(f"MENU_{case}")])
            assert confirm_pushed(decision) == commits[case]
        lock_check()
    stage = checkpoint("STAGE2", "ALL_DECISIONS_ON_ORIGIN", protocol_commit=protocol_commit,
                       commits=commits, decisions={case: pin(receipt(f"DECISION_{case}")) for case in PANEL})
    push("Seal the complete Finnish W4 decision index", [receipt("STAGE2")])
    return stage


def lift_and_grade():
    begin("STAGE3")
    stage = read(receipt("STAGE2"))
    protocol = read(receipt("PROTOCOL"))
    assert stage["status"] == "ALL_DECISIONS_ON_ORIGIN" and set(stage["commits"]) == set(PANEL)
    git("fetch", "origin", "main")
    try:
        assert confirm_pushed(receipt("STAGE2"))
        assert confirm_pushed(receipt("PROTOCOL")) == stage["protocol_commit"]
        confirm_pushed(checked(protocol["pre_draw_design"]))
        check_freeze(protocol)
        lock_check()
        decisions = {}
        for case, spec in stage["decisions"].items():
            path = checked(spec)
            assert confirm_pushed(path) == stage["commits"][case]
            decisions[case] = decision = read(path)
            menu = read(checked(decision["menu"]))
            assert confirm_pushed(checked(decision["menu"])) == stage["commits"][case]
            assert decision["packet"] == protocol["packets"][case]["packet"]
            assert decision["mask"] == protocol["packets"][case]["mask"]
            if menu["choices"]:
                for options in menu["choices"]["arms"].values():
                    verify(options["input"])
            if decision["found"]:
                verify(decision["witness"])
        assert VAULT == ROOT / protocol["vault"]["path"]
        VAULT.chmod(0o400)
        try:
            answers = read(checked(protocol["vault"]))
        finally:
            VAULT.chmod(0)
        lock_check()
    except (ValueError, AssertionError, OSError, CalledProcessError) as error:
        checkpoint("LIFT", "VOID_COMMITMENT_MISMATCH", error=repr(error))
        raise
    checkpoint("LIFT", "VERIFIED_AND_RELOCKED", vault=protocol["vault"], decision_commits=stage["commits"])
    scores = {case: grade_case(protocol["packets"][case], decisions[case],
                               answers[case]["key"] if case in PLANTS else None) for case in PANEL}
    reads = sum(scores[case]["read"] for case in PLANTS)
    shuffles = sum(scores[f"{case}-shuffle"]["keyless"] for case in PLANTS)
    wrong = sum(row["wrong_key"] for row in scores.values())
    passed = reads >= 3 and shuffles == 4 and wrong == 0
    return checkpoint("STAGE3", "PASS" if passed else "FAIL", scores=scores, reads=reads,
                      keyless_shuffles=shuffles, wrong_keys=wrong, proposal_rule=protocol["proposal_rule"],
                      proposal_cpu_seconds=sum(x["proposal_cpu_seconds"] for x in scores.values()),
                      solver_cpu_seconds=sum(x["solver_cpu_seconds"] for x in scores.values()),
                      tracked_letters=600 if passed else 720, owner_gate_credit=False)


def main(action):
    setup()
    try:
        if action == "rehearsal":
            return rehearsal()
        if action == "panel":
            solved = solve_panel()
            if solved["status"] == "ALL_DECISIONS_ON_ORIGIN":
                return lift_and_grade()
            return solved
        if action == "grade":
            return lift_and_grade()
        raise ValueError(action)
    except TimeoutError as error:
        checkpoint(f"{action.upper()}_STOP", "AWAKE_LIMIT", error=str(error))
        raise


if __name__ == "__main__":
    main(*sys.argv[1:])
