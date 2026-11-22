"""Run and grade the opened width-five practice study."""
from pathlib import Path
import sys

from cf1583_worker import prefix_packet
from fm1577_common import read, replay, write
from gp1581_runtime import pin
from wf1635_checks import physical_encode
from wf1635_inputs import (ARCHIVE, ARCHIVE_LABEL, ARCHIVE_WORK, CASES, CUTS, PILOTS, exercised_five, freeze)
from wf1635_runtime import ASSETS, ENDING_BUDGET, OUT, PREFIX_BUDGET, ROOT, WORK, begin, checkpoint, setup, timed, verify
from wf1635_search import move_width


def preflight_inputs():
    stage = read(ARCHIVE / "STAGE1.json")
    outcomes = read(ARCHIVE / "SEAL_960.json")["outcomes"]
    outcome = read(verify(outcomes[ARCHIVE_LABEL]))
    full = verify(outcome["packet"])
    assert full == ARCHIVE_WORK / f"inputs/960-{ARCHIVE_LABEL}.json"
    crop = full.with_name(full.stem + "-prefix.json")
    assert read(crop) == prefix_packet(read(full))
    assert tuple(map(len, read(crop)["crib"])) == CUTS
    assert read(full)["names"] == read(full)["moves"] == []
    answer = stage["answers"][ARCHIVE_LABEL]
    assert ROOT / answer["path"] == ARCHIVE_WORK / f"sealed/{ARCHIVE_LABEL}.answer.json"
    return dict(plant=pin(full), crop=pin(crop), answer=answer, language="fi")


def timed_search(tag, phase, width, packet, language, prior=None):
    cap = PREFIX_BUDGET if phase == "prefix" else ENDING_BUDGET
    return timed(f"{tag}-{phase}", cap, "wf1635_search.py", phase, width, packet,
                 verify(prior) if prior else "-", ASSETS, language)


def compact_run(run, result):
    return {key: run[key] for key in ("status", "seconds", "cpu_seconds", "peak_rss_bytes", "output")} | {
        name: result[name] for name in ("build_seconds", "initial_cnf", "current_cnf", "sat",
                                        "first_candidate_seconds", "endings_found", "seed_legal",
                                        "rule", "exhausted", "pool") if name in result}


def search_case(tag, case, width, language):
    begin(tag + "_PREFIX", required=PREFIX_BUDGET+ENDING_BUDGET)
    run, raw = timed_search(tag, "prefix", width, verify(case["crop"]), language)
    prior = run["output"] if run["status"] == "SAT" else None
    assert prior is None or raw["certificate"] is not None
    prefix = compact_run(run, raw)
    checkpoint(tag + "_PREFIX", status=run["status"], details=prefix, retained=prior)
    return search_ending(tag, case["plant"], width, language, prior, prefix)


def search_ending(tag, packet_spec, width, language, prior, prefix, shared=False):
    begin(tag + "_ENDING", required=ENDING_BUDGET)
    run, raw = timed_search(tag, "ending", width, verify(packet_spec), language, prior)
    selected = raw.get("certificate") is not None and run["status"] == "C1_PICK"
    assert (run["status"] == "C1_PICK") == selected
    if selected:
        target = WORK / "outputs" / f"{tag}-selected.json"
        write(target, dict(certificate=raw["certificate"]))
        selection = pin(target)
    else:
        selection = None
    return checkpoint(tag + "_SEALED", status="SEALED", width=width, packet=packet_spec,
                      prefix=prefix, prefix_hint=prior, shared_prefix=shared,
                      ending=compact_run(run, raw), selection=selection)


def validate_replay(packet, key, width):
    with move_width(width) as law:
        messages = replay(packet, key, law)
    assert physical_encode(key["plaintext"], key["q"], key["T"], packet["sites"]) == packet["ciphertext"]
    assert messages == 9
    return messages


def grade_plant(sealed, answer_spec):
    result = dict(qualified=False, correct=None, exact_messages=0, residuals=None,
                  equivalence=None, exercised_five_site_rows=[], rule=sealed["ending"].get("rule", "abstain"),
                  prefix_status=sealed["prefix"]["status"], ending_status=sealed["ending"]["status"])
    if sealed["selection"] is None:
        return result
    key = read(verify(sealed["selection"]))["certificate"]
    truth = read(verify(answer_spec))
    packet = read(verify(sealed["packet"]))
    width = sealed["width"]
    validate_replay(packet, truth, width)
    exact_messages = validate_replay(packet, key, width)
    residuals = [dict(body=b+1, position=t+1, certified=True)
                 for b, (left, right) in enumerate(zip(key["plaintext"], truth["plaintext"], strict=True))
                 for t, (x, y) in enumerate(zip(left, right, strict=True)) if x != y]
    assert all(row["position"] > CUTS[row["body"]-1] for row in residuals)
    exercised = exercised_five(key, packet["sites"])
    correct = 1027-len(residuals)
    return result | dict(qualified=correct >= 1007 and (width == 4 or bool(exercised)),
                         correct=correct, exact_messages=exact_messages, residuals=residuals,
                         equivalence="LEGAL_ALTERNATIVE_KEY" if residuals else "EXACT_TEXT",
                         exercised_five_site_rows=exercised)


def grade_control(sealed):
    ending = sealed["ending"]
    status = ending["status"]
    result = dict(ending_status=status, shared_prefix=sealed["shared_prefix"],
                  reused_certificate=sealed["prefix_hint"] is not None,
                  legal_endings=ending.get("endings_found", 0),
                  rule=ending.get("rule", "abstain"))
    if sealed["selection"] is not None:
        key = read(verify(sealed["selection"]))["certificate"]
        messages = validate_replay(read(verify(sealed["packet"])), key, sealed["width"])
        return result | dict(disposition="READABLE_ALARM", exact_messages=messages)
    if status == "UNSAT" and ending.get("exhausted"):
        return result | dict(disposition="COMPLETED_SILENT")
    assert status in {"TIME_CAP", "MEMORY_CAP"}, status
    return result | dict(disposition=status)


def grade_stage(name, tags, cases):
    begin(name + ("_GRADE_RETRY" if (OUT / (name + "_GRADE_START.json")).exists() else "_GRADE"))
    seals = {tag: pin(OUT / f"{tag}_SEALED.json") for tag in tags}
    seal = OUT / f"{name}_SEAL.json"
    if seal.exists():
        assert read(seal)["plants"] == seals
    else:
        checkpoint(name + "_SEAL", status="SEALED", plants=seals)
    rows = {tag: grade_plant(read(verify(spec)), cases[tag]["answer"]) for tag, spec in seals.items()}
    return checkpoint(name + "_GRADE", status="GRADED", plants=rows,
                      qualifying=sum(row["qualified"] for row in rows.values()))


def audit_freeze(frozen):
    amendment_file = OUT / "CONTROLLER_CORRECTION.json"
    amendment = read(amendment_file) if amendment_file.exists() else None
    for spec in frozen["files"]:
        if amendment and spec == amendment["original"]:
            assert amendment["replacement"]["path"] == spec["path"]
            verify(amendment["replacement"])
        else:
            verify(spec)


def panel(resume=False):
    assert read(OUT / "TINY.json")["status"] == "PASS"
    assert not (OUT / "RESULT.json").exists()
    if resume:
        assert (OUT / "W4_FI0_SEALED.json").exists() and not (OUT / "PILOTS_START.json").exists()
        frozen = read(OUT / "FREEZE.json")
    else:
        begin("FREEZE")
        frozen = freeze()
    frozen_spec = pin(OUT / "FREEZE.json")
    if not resume:
        begin("INPUTS", required=120)
        run, result = timed("generate", 120, "wf1635_inputs.py", verify(frozen_spec))
        assert run["status"] == "PASS"
        checkpoint("INPUTS", **result, freeze=frozen_spec)
    inputs = read(OUT / "INPUTS.json")
    assert inputs["freeze"] == frozen_spec and inputs["status"] == "PASS"
    cases = inputs["cases"]
    assert len({row["plant"]["sha256"] for row in cases.values()}) == len(CASES)
    archive = preflight_inputs()
    if not resume:
        begin("W4_PREFLIGHT", required=PREFIX_BUDGET+ENDING_BUDGET)
        search_case("W4_FI0", archive, 4, archive["language"])
    w4 = grade_stage("W4", ("W4_FI0",), {"W4_FI0": archive})
    if not w4["qualifying"]:
        finish("W4_PREFLIGHT_FAILED", {}, {}, w4, None)
        return

    begin("PILOTS", required=len(PILOTS)*(PREFIX_BUDGET+ENDING_BUDGET))
    audit_freeze(frozen)
    verify(frozen_spec)
    for tag in PILOTS:
        search_case(tag, cases[tag], 5, tag[:2].lower())
    pilots = grade_stage("PILOTS", PILOTS, cases)
    plants = pilots["plants"]
    if not pilots["qualifying"]:
        finish("PILOTS_FAILED", plants, {}, w4, pilots)
        return

    begin("PANEL", required=(len(CASES)-len(PILOTS))*(PREFIX_BUDGET+ENDING_BUDGET)+len(CASES)*ENDING_BUDGET)
    other = CASES[len(PILOTS):]
    for tag in other:
        search_case(tag, cases[tag], 5, tag[:2].lower())
    for tag in CASES:
        case = cases[tag]
        seal = read(OUT / f"{tag}_SEALED.json")
        assert read(verify(case["crop"])) == prefix_packet(read(verify(case["control"])))
        search_ending(tag + "_shuffle", case["control"], 5, tag[:2].lower(),
                      seal["prefix_hint"], seal["prefix"], shared=True)
    begin("CONTROLS_GRADE")
    control_seals = {tag: pin(OUT / f"{tag}_shuffle_SEALED.json") for tag in CASES}
    checkpoint("CONTROLS_SEAL", status="SEALED", controls=control_seals)
    controls = {tag: grade_control(read(verify(spec))) for tag, spec in control_seals.items()}
    checkpoint("CONTROLS_GRADE", status="GRADED", controls=controls)
    plants |= grade_stage("PANEL", other, cases)["plants"]
    qualifies = sum(row["qualified"] for row in plants.values())
    silent = sum(row["disposition"] == "COMPLETED_SILENT" for row in controls.values())
    finish("PASS" if qualifies >= 3 and silent == 4 else "PANEL_FAILED", plants, controls, w4, pilots)


def finish(status, plants, controls, w4, pilots):
    checkpoint("RESULT", status=status, cards=29, known=960, move_width=5,
               budgets=dict(prefix=PREFIX_BUDGET, ending=ENDING_BUDGET), total_letters=1027,
               preflight=w4["plants"]["W4_FI0"], pilots_qualifying=None if pilots is None else pilots["qualifying"],
               pilot_attempts=0 if pilots is None else len(PILOTS),
               plants={tag: plants.get(tag, {"disposition": "UNRUN"}) for tag in CASES},
               controls={tag: controls.get(tag, {"disposition": "UNRUN"}) for tag in CASES},
               qualifying=sum(row["qualified"] for row in plants.values()),
               plants_attempted=len(plants), completed_silent=sum(
                   row["disposition"] == "COMPLETED_SILENT" for row in controls.values()),
               controls_attempted=len(controls), recovery_gate_credit=0)


if __name__ == "__main__":
    setup()
    assert sys.argv[1:] in ([], ["resume-w4-seal"])
    panel(resume=bool(sys.argv[1:]))
