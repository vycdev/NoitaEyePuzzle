"""Preregister, decide, and grade the step 1934 Finnish practice panels."""

import os
from stat import S_IMODE
from subprocess import CalledProcessError
import sys

from rc1879_moves import equivalent_row, row_grades
from se1731_panel import checked, confirm_pushed, git
from sf1934_inputs import DRAW_LIMIT, OPENED, VAULT, make_cases
from sf1934_run import (
    FF_CPU, FRONTIER_PROOFS, PROPOSAL_CPU, RESERVE, ROOT, TOTAL_CPU, WORK,
    arm_read, awake, begin, certify, checkpoint, configure, frontier_read, joint,
    make_menus, pin, read, receipt, remaining, sealed, verify, write,
)
from wr1784_rule import bans
from wr1784_runtime import push

REHEARSAL = ("R1", "R2", "R1-shuffle")
PLANTS = ("S1", "S2", "S3", "S4")
PANEL = tuple(case for tag in PLANTS for case in (tag, f"{tag}-shuffle"))
DESIGN_RULES = dict(
    quota=600, planted_windows=18, messages=9, letters=1027,
    model="W4, 83 cards; emit at supplied letter site, rotate once then move up to four positions; shared reset.",
    data_rule="Use 1902 independent deck and shuffle seeds, detected copy ties and allocation, at 600 direct letters.",
    generation_admission=f"Use the first draw per reserved edition that passes the inherited copy-supply assertions. At most {DRAW_LIMIT} independent seeds per edition. Retry only for wrong copied letters or conflicts among already supplied letters, before any proposal or solve.",
    shuffle_rule="Protect effective supplied letters and detected windows; keep message glyph multisets and reuse the mask; independently regenerate proposals for each control.",
    menu_rule="Use the frozen 1791 19 starts and the 1896 arm A union and 1894 flag rule for both readers.",
    solver_cpu_seconds=TOTAL_CPU, frontier_cpu_seconds=FF_CPU,
    proposal_cpu_seconds=PROPOSAL_CPU, root_cpu_seconds=100,
    portfolio="Use ff1926-v1 first. Invoke 1896 arm A only on its terminal keyless proof, with the remaining shared solver CPU allowance. A frontier proof applies only to the frozen prefix ladder or selected frontier.",
    gate="Rehearsal requires at least one qualifying deck and its single matched shuffle yields no key. Sealed pass requires at least three qualifying decks, four keyless controls at the full declared allowance unless proved sooner, and zero wrong keys. Caps fail.",
    read="At least 98% of 1,027 letters, nine exact legal replays and the 1878 certificate for every differing letter. A same-text alternative key counts.",
    lift="Check every preregistered digest and every decision on origin main before chmod u+r on the answer vault. Verify the vault digest on lift and relock. Any digest mismatch voids the panel.",
)


def method_files():
    own = sorted((ROOT / "scripts").glob("sf1934_*.py"))
    inherited = [ROOT / "scripts" / name for name in (
        "sj1902_intake.py", "sj1902_run.py", "sj1902_grade.py", "lw1780_data.py",
        "ctw1873_practice.py", "eg1279_detect.cpp", "cp1876_allocate.py",
        "rc1879_moves.py", "if1878_floor.py")]
    return own, [pin(path) for path in own + inherited]


def decide(case, spec, menu):
    stored = read(receipt(f"DECISION_{case}"))
    if stored:
        verify(stored["packet"])
        verify(stored["menu"])
        return stored
    begin(f"DECISION_{case}")
    key = None
    stages = {}
    status = menu["status"]
    if status == "COMPLETE":
        end = awake() + remaining() - RESERVE
        domains = menu["choices"]["arms"]["A"]["input"]
        front, key = frontier_read(case, spec, domains, FF_CPU, end)
        stages["ff1926-v1"] = front
        status = front["status"]
        if status in FRONTIER_PROOFS and front["solver_cpu_seconds"] < FF_CPU:
            arm_budget = TOTAL_CPU - front["solver_cpu_seconds"]
            arm, key = arm_read(case, spec, domains, arm_budget, end)
            stages["1896 arm A"] = arm | dict(allowance=arm_budget)
            status = arm["status"]
    replay, witness, replay_error = None, None, None
    if key is not None:
        output = WORK / "solve" / f"{case}.witness.json"
        write(output, key)
        witness = pin(output)
        try:
            replay = sealed.validate_key(read(checked(spec["packet"])), key)
        except AssertionError as error:
            status = "WRONG_KEY"
            replay_error = repr(error)
    count = sum(s["solver_cpu_seconds"] for s in stages.values())
    return checkpoint(f"DECISION_{case}", status, case=case, stages=stages,
                      found=key is not None, last_reader=next(reversed(stages), None),
                      solver_cpu_seconds=count, replay=replay, error=replay_error,
                      witness=witness, packet=spec["packet"], mask=spec["mask"],
                      menu=pin(receipt(f"MENU_{case}")))


def diagnose(packet, truth, decision):
    menu = read(checked(decision["menu"]))
    choices = menu["choices"]
    if choices is None:
        return dict(status="NO_COMPLETE_MENU", starts=menu["starts"])
    arm_a, union = (read(checked(choices["arms"][arm]["input"])) for arm in ("A", "B"))
    selected = row_grades(packet, truth, [options[0] for options in arm_a])
    rows = truth["T"]
    observed = bans(packet["crib"], packet["ciphertext"], packet["a"])
    missing_a = [x for x, options in enumerate(arm_a) if rows[x] not in options]
    missing_union = [x for x, options in enumerate(union) if rows[x] not in options]
    critical_a = [x for x in missing_a if not any(
        equivalent_row(packet, truth, x, row, observed[x]) for row in arm_a[x])]
    critical_union = [x for x in missing_union if not any(
        equivalent_row(packet, truth, x, row, observed[x]) for row in union[x])]
    ff = decision["stages"].get("ff1926-v1", {})
    ladder = [dict(d=r["d"], status=r["menu_status"], reason=r["menu_reason"],
                   dropped=r["dropped"], raw_missing=[x for x in missing_a if x in r["active_rows"]],
                   locally_critical_missing=[x for x in critical_a if x in r["active_rows"]])
              for r in ff.get("rungs", [])]
    return dict(selected=selected, arm_a_missing=missing_a, union_missing=missing_union,
                menu_complete=menu["status"] == "COMPLETE", completed_starts=menu["starts"],
                no_single_row_replay_in_arm_a=critical_a, no_single_row_replay_in_union=critical_union,
                held_wrong=[x for x in selected["wrong_letters"] if len(arm_a[x]) == 1],
                one_row_scope="Planted reset, text and other rows fixed across complete messages.",
                menu_membership=joint.evaluator_membership(packet, truth, choices),
                frontier_prefix_ladder=ladder, frontier_fixed=ff.get("backbone", {}).get("rows"))


def grade_cases(specs, decisions, answers):
    scores = {}
    for case, decision in decisions.items():
        packet = read(checked(specs[case]["packet"]))
        assert decision["packet"] == specs[case]["packet"]
        solver_cpu = decision["solver_cpu_seconds"]
        result = dict(status=decision["status"], found=decision["found"],
                      reader=decision["last_reader"], solver_cpu_seconds=solver_cpu,
                      replay=decision["replay"], correct_letters=None)
        if case.endswith("-shuffle"):
            result["keyless"] = not decision["found"] and decision["status"] in (
                FRONTIER_PROOFS | {"PROVED_KEYLESS"})
            scores[case] = result
            continue
        truth = answers[case]["key"]
        certificate = None
        if decision["replay"] and solver_cpu <= TOTAL_CPU:
            certificate = certify(packet, truth, read(checked(decision["witness"])))
            result.update(correct_letters=certificate["correct"], certificate=certificate)
        result["read"] = certificate is not None and certificate["read"]
        result["wrong_key"] = decision["found"] and not result["read"]
        if not result["read"]:
            result["oracle"] = diagnose(packet, truth, decision)
        scores[case] = result
    return scores


def verify_inputs(protocol):
    for spec in protocol["packets"].values():
        verify(spec["packet"])
        verify(spec["mask"])
    for spec in protocol["method"] + protocol["reader_code"] + list(protocol["binaries"].values()):
        verify(spec)
    for key in ("frontier_freeze", "arm_freeze", "source_audit"):
        verify(protocol[key])


def finalize_intake():
    assert read(receipt("STAGE0_REPLAY"))["status"] == "PASS"
    assert read(receipt("SOURCES"))["status"] == "RESERVED"
    if receipt("STAGE0").exists():
        return read(receipt("STAGE0"))
    return checkpoint("STAGE0", "PASS", build=pin(receipt("ASSETS")),
                      regression=pin(receipt("ARCHIVE_REPLAY")), sources=pin(receipt("SOURCES")))


def rehearsal():
    finalize_intake()
    begin("STAGE1_RESUME" if receipt("STAGE1_START").exists() else "STAGE1")
    reservation = receipt("REHEARSAL_FREEZE")
    if not reservation.exists():
        own, method = method_files()
        assets = read(receipt("ASSETS"))
        checkpoint("REHEARSAL_FREEZE", "FROZEN_BEFORE_DRAW", rules=DESIGN_RULES,
                   order=REHEARSAL, method=method, sources=pin(receipt("SOURCES")),
                   reader_build=pin(receipt("ASSETS")))
        push("Freeze the step 1934 Finnish 600 rehearsal", [reservation, *own,
             *(receipt(x) for x in ("START", "STAGE0_START", "STAGE0", "ASSETS", "SOURCES_START",
                                    "SOURCES", "ROOT_FB-600", "MENU_FB-600", "ARCHIVE_REPLAY",
                                    "STAGE0_REPLAY", "STAGE1_START"))])
    confirm_pushed(reservation)
    active_design = next(path for path in (receipt("REHEARSAL_GUARD"),
                                           receipt("REHEARSAL_AMENDMENT"), reservation) if path.exists())
    confirm_pushed(active_design)
    saved_design = read(active_design)
    assert saved_design["rules"] == DESIGN_RULES
    reader_build = read(checked(saved_design["reader_build"]))
    for spec in saved_design["method"] + reader_build["code"] + list(reader_build["assets"].values()):
        verify(spec)
    verify(reader_build["detector"])
    verify(saved_design["sources"])
    prepared = read(receipt("REHEARSAL_PACKETS"))
    if prepared is None:
        packets, commitment = make_cases(("R1", "R2"), ("R1",), sealed=False)
        prepared = checkpoint("REHEARSAL_PACKETS", "OPENED_INPUTS", packets=packets, answer=commitment)
    configure()
    packets = {case: prepared["packets"][case] for case in REHEARSAL}
    menus = make_menus(packets, "rehearsal")
    decisions = {case: decide(case, packets[case], menus[case]) for case in REHEARSAL}
    answers = read(checked(prepared["answer"]))
    assert OPENED == checked(prepared["answer"])
    scores = grade_cases(packets, decisions, answers)
    reads = sum(scores[case]["read"] for case in ("R1", "R2"))
    shuffle_has_key = scores["R1-shuffle"]["found"]
    control = decisions["R1-shuffle"]
    shuffle_ran = bool(control["stages"])
    passed = reads >= 1 and not shuffle_has_key and shuffle_ran
    return checkpoint("STAGE1", "PASS" if passed else "FAIL", reads=reads, scores=scores,
                      shuffle_has_key=shuffle_has_key, shuffle_ran=shuffle_ran,
                      decisions={case: pin(receipt(f"DECISION_{case}")) for case in REHEARSAL})


def preregister():
    assert read(receipt("STAGE1"))["status"] == "PASS"
    begin("STAGE2")
    protocol = receipt("PROTOCOL")
    own, method = method_files()
    if not receipt("PANEL_DESIGN").exists():
        assets = read(receipt("ASSETS"))
        for spec in method + assets["code"] + list(assets["assets"].values()) + [assets["detector"]]:
            verify(spec)
        checkpoint("PANEL_DESIGN", "FROZEN_BEFORE_DRAW", rules=DESIGN_RULES,
                   order=PANEL, method=method, binaries=assets["assets"] | {"detector": assets["detector"]},
                   reader_code=assets["code"],
                   source_audit=pin(receipt("SOURCES")), rehearsal=pin(receipt("STAGE1")),
                   frontier_freeze=assets["frontier_freeze"], arm_freeze=assets["arm_freeze"])
        push("Preregister the sealed Finnish 600 panel design", [receipt("PANEL_DESIGN"),
             *(receipt(f"{kind}_{case}") for case in REHEARSAL for kind in ("ROOT", "MENU", "DECISION")),
             *(receipt(x) for x in ("REHEARSAL_PACKETS", "STAGE1", "STAGE2_START"))])
    confirm_pushed(receipt("PANEL_DESIGN"))
    if not protocol.exists():
        design = read(receipt("PANEL_DESIGN"))
        packets, commitment = make_cases(PLANTS, PLANTS, sealed=True)
        with_inputs = {k: v for k, v in design.items() if k not in ("utc", "status", "awake_seconds")}
        record = checkpoint("PROTOCOL", "PACKETS_AND_VAULT_COMMITTED", **with_inputs, packets=packets,
                            vault=commitment, design=pin(receipt("PANEL_DESIGN")))
        verify_inputs(record)
        push("Commit the sealed Finnish 600 packet and vault hashes", [protocol])
    return confirm_pushed(protocol)


def solve_panel():
    protocol_commit = preregister()
    protocol = read(receipt("PROTOCOL"))
    assert S_IMODE(VAULT.stat().st_mode) == 0 and not os.access(VAULT, os.R_OK)
    verify_inputs(protocol)
    configure()
    packets = {case: protocol["packets"][case] for case in PANEL}
    commits = {}
    for offset in range(0, len(PANEL), 4):
        group = {case: packets[case] for case in PANEL[offset:offset + 4]}
        begin(f"BLIND_GROUP_{offset // 4 + 1}")
        menus = make_menus(group, f"blind_{offset}")
        for case in group:
            decide(case, group[case], menus[case])
            decision_path = receipt(f"DECISION_{case}")
            try:
                commits[case] = confirm_pushed(decision_path)
            except CalledProcessError:
                commits[case] = push(f"Seal the step 1934 {case} decision",
                                     [decision_path, receipt(f"ROOT_{case}"), receipt(f"MENU_{case}")])
            assert confirm_pushed(decision_path) == commits[case]
    return checkpoint("STAGE2", "ALL_DECISIONS_ON_ORIGIN", protocol_commit=protocol_commit,
                      commits=commits, decisions={case: pin(receipt(f"DECISION_{case}")) for case in PANEL})


def lift_and_grade():
    begin("STAGE3")
    stage = read(receipt("STAGE2"))
    protocol = read(receipt("PROTOCOL"))
    assert stage["status"] == "ALL_DECISIONS_ON_ORIGIN" and set(stage["commits"]) == set(PANEL)
    git("fetch", "origin", "main")
    try:
        assert confirm_pushed(receipt("PROTOCOL")) == stage["protocol_commit"]
        verify_inputs(protocol)
        for case in PANEL:
            path = checked(stage["decisions"][case])
            assert confirm_pushed(path) == stage["commits"][case]
            decision = read(path)
            menu = read(checked(decision["menu"]))
            if menu["choices"]:
                for arm in menu["choices"]["arms"].values():
                    verify(arm["input"])
            if decision["found"]:
                verify(decision["witness"])
        assert S_IMODE(VAULT.stat().st_mode) == 0 and not os.access(VAULT, os.R_OK)
        assert VAULT == ROOT / protocol["vault"]["path"]
        VAULT.chmod(0o400)
        try:
            verify(protocol["vault"])
            answers = read(VAULT)
        finally:
            VAULT.chmod(0)
    except (ValueError, AssertionError) as error:
        checkpoint("LIFT", "VOID_COMMITMENT_MISMATCH", error=repr(error))
        raise
    checkpoint("LIFT", "VERIFIED_AND_RELOCKED", vault=protocol["vault"], decision_commits=stage["commits"])
    scores = grade_cases(protocol["packets"], {case: read(receipt(f"DECISION_{case}"))
                                               for case in PANEL}, answers)
    reads = sum(scores[case]["read"] for case in PLANTS)
    shuffles = sum(scores[f"{case}-shuffle"]["keyless"] for case in PLANTS)
    wrong = sum(scores[case]["wrong_key"] for case in PLANTS) + sum(
        scores[f"{case}-shuffle"]["found"] for case in PLANTS)
    return checkpoint("STAGE3", "PASS" if reads >= 3 and shuffles == 4 and not wrong else "FAIL",
                      scores=scores, reads=reads, keyless_shuffles=shuffles, wrong_keys=wrong,
                      baseline_letters=720, tracked_letters=600 if reads >= 3 and shuffles == 4 and not wrong else 720,
                      owner_gate_credit=False)


def main(stage):
    actions = {"rehearsal": rehearsal, "sealed": solve_panel, "grade": lift_and_grade}
    try:
        return actions[stage]()
    except TimeoutError as error:
        checkpoint(f"{stage.upper()}_STOP", "AWAKE_LIMIT", error=str(error))
        raise


if __name__ == "__main__":
    main(*sys.argv[1:])
