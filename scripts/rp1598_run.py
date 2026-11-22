"""Run the frozen clauses, pilot rule and conditional main searches."""
from pathlib import Path
from subprocess import check_output
import sys

from rp1598_runtime import OUT, ROOT, WORK, awake, checkpoint, deadline, digest, physical, pin, read, setup, watchdog, write
from rp1598_validate import WIDTHS

CAPS = {"pilot": 600, "pilot_null": 300, "w8_pilot": 600, "w8_pilot_null": 600,
        "main_a": 1800, "main_a_null": 600, "main_b": 1200, "main_b_null": 600,
        "main_c": 1800, "main_c_null": 600}
W8_PILOT_ROLES = {"w8_pilot": "main_a", "w8_pilot_null": "main_a_null"}
MIN_PROPOSALS = 60
MIN_FALSE_FRACTION = .25


def stage1():
    checks = {}
    for mode, cap in (("toys", 300), ("packets", 600)):
        output = WORK / "runs" / f"stage1_{mode}.json"
        timing = watchdog.run_child([ROOT / "scripts/rp1598_validate.py", mode, output,
                                     "{start}", "{cap}"], output, cap, deadline(), wait_cap=300)
        raw = read(output) if output.exists() else {}
        if timing["status"] == "ERROR":
            raw["error_log_tail"] = output.with_suffix(".log").read_text()[-4000:]
        checks[mode] = dict(raw, timing=timing)
        if timing["status"] != "PASS":
            checkpoint("STAGE1", status=timing["status"], **checks)
            return
    checkpoint("STAGE1", status="PASS", **checks)


def verify_frozen():
    freeze = read(OUT / "FREEZE.json")
    plan = OUT / "PLAN.md"
    pinned = check_output(["git", "show", f"HEAD:{plan.relative_to(ROOT)}"], cwd=ROOT)
    assert pinned == plan.read_bytes(), "The frozen plan must be committed"
    for name, expected in freeze["files"].items():
        assert digest(ROOT / name) == expected, name
    assert read(OUT / "STAGE1.json")["status"] == "PASS"


def run(tag):
    cap, role = CAPS[tag], W8_PILOT_ROLES.get(tag, tag)
    width = WIDTHS[role]
    output = WORK / "runs" / f"{tag}.json"
    receipt = OUT / f"RUN_{tag}.json"
    if receipt.exists():
        return read(receipt)
    input_pin = read(OUT / "STAGE0.json")["inputs"][role]
    packet = ROOT.parent / input_pin["path"]
    pin(packet, input_pin)
    derived = read(OUT / "STAGE1.json")["packets"]["packets"][role]
    clause_file = ROOT.parent / derived["pin"]["path"]
    pin(clause_file, derived["pin"])
    if awake() + cap > deadline():
        timing = dict(status="TIME_BLOCK", launched=False, cap_seconds=cap)
    else:
        timing = watchdog.run_child([ROOT / "scripts/rp1598_search.py", "search", width, -135,
                                     packet, clause_file, output, "{start}", "{cap}"],
                                    output, cap, deadline(), wait_cap=300)
    raw = read(output) if output.exists() else {}
    certificate = raw.pop("certificate", None)
    status = timing["status"]
    if certificate is not None:
        try:
            raw["replay"] = physical(read(packet), certificate, width)
        except (AssertionError, ValueError, KeyError, TypeError) as error:
            raw["replay_error"] = repr(error)
            status = "PATH-UNSOUND"
        else:
            saved = OUT / f"CERT_{tag}.json"
            write(saved, certificate)
            raw["certificate_pin"] = dict(path=str(saved.relative_to(ROOT)), **digest(saved))
    if status == "SOUNDNESS_ALARM" or tag.endswith("_null") and certificate is not None:
        status = "PATH-UNSOUND"
    if status == "ERROR" and output.with_suffix(".log").exists():
        raw["error_log_tail"] = output.with_suffix(".log").read_text()[-4000:]
    raw.update(run=tag, input=input_pin, clauses=derived["pin"], clause_count=derived["clause_count"],
               grading=derived["grading"], timing=timing, status=status)
    write(receipt, raw)
    print(tag, status, raw.get("checker_calls"), derived["clause_count"], flush=True)
    return raw


def pilot():
    verify_frozen()
    checkpoint("STAGE2_START", status="STARTED")
    statuses = {}
    for tag in ("pilot", "pilot_null", "w8_pilot"):
        statuses[tag] = run(tag)["status"]
        if statuses[tag] == "PATH-UNSOUND":
            checkpoint("STAGE2", status="PATH-UNSOUND", runs=statuses)
            return
    if statuses["w8_pilot"] == "SAT":
        statuses["w8_pilot_null"] = run("w8_pilot_null")["status"]
    w8 = read(OUT / "RUN_w8_pilot.json")
    proposals = w8.get("checker_calls", 0)
    fraction = w8["grading"]["additional_false_fraction"]
    passes_power = proposals >= MIN_PROPOSALS or fraction >= MIN_FALSE_FRACTION
    passes_w4 = statuses["pilot"] == "SAT" and statuses["pilot_null"] == "UNSAT"
    if "PATH-UNSOUND" in statuses.values():
        verdict = "PATH-UNSOUND"
    elif statuses["w8_pilot"] not in {"SAT", "UNSAT", "TIME_CAP"}:
        verdict = "PATH-CAPS"
    elif not passes_power:
        verdict = "PATH-WEAK"
    elif not passes_w4 or statuses.get("w8_pilot_null", "UNSAT") not in {"TIME_CAP", "UNSAT"}:
        verdict = "PATH-CAPS"
    else:
        verdict = "PASS"
    checkpoint("STAGE2", status=verdict, runs=statuses, w4_control_passed=passes_w4,
               w8_power_passed=passes_power, w8_proposals=proposals,
               w8_additional_false_fraction=fraction)


def main():
    verify_frozen()
    pilot_status = read(OUT / "STAGE2.json")["status"]
    checkpoint("STAGE3_START", status="STARTED" if pilot_status == "PASS" else "SKIPPED")
    if pilot_status != "PASS":
        checkpoint("STAGE3", status="SKIPPED", reason=pilot_status)
        return
    statuses = {}
    time_blocked = False
    for tag in ("main_a", "main_b", "main_c"):
        time_blocked |= awake() + CAPS[tag] + CAPS[f"{tag}_null"] > deadline()
        if time_blocked:
            statuses[tag] = "TIME_BLOCK"
            continue
        statuses[tag] = run(tag)["status"]
        if statuses[tag] == "SAT":
            statuses[f"{tag}_null"] = run(f"{tag}_null")["status"]
        if "PATH-UNSOUND" in statuses.values():
            checkpoint("STAGE3", status="PATH-UNSOUND", runs=statuses)
            return
    verdicts = []
    for tags, verdict in ((("main_a", "main_c"), "PATH-READS-W8"), (("main_b",), "PATH-READS-33")):
        if any(statuses.get(tag) == "SAT" and statuses.get(f"{tag}_null") in {"UNSAT", "TIME_CAP"}
               for tag in tags):
            verdicts.append(verdict)
    checkpoint("STAGE3", status=" + ".join(verdicts) or "PATH-CAPS", runs=statuses)


if __name__ == "__main__":
    setup()
    {"stage1": stage1, "pilot": pilot, "main": main}[sys.argv[1]]()
