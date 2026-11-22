"""Check the step 1605 freeze, replay FI1 at 899, and run exact finite toys."""
from importlib.metadata import version
from pathlib import Path
import subprocess
import sys

from cf1583_worker import prefix_packet
from fg1605_runtime import CUTS as ARCHIVED
from fg1608_runtime import CUTS, OLD, OUT, ROOT, begin, checkpoint, pin, setup
from fm1577_common import GIB, read, replay, write
from gp1581_pack import masks
from lg1603_runtime import assert_pin, timed, verify_commit

LANE3 = ROOT.with_name("NoitaEyePuzzle-lane3")
RECEIPTS = "results/w4gatepack_1581_20261122"
FROZEN = "20e572f7c"
EXPORT_FREEZE = "b603fd4a9"


def preflight():
    begin("STAGE0")
    pins = verify_commit(OLD / "PINS.json", FROZEN)
    plan = verify_commit(OLD / "PLAN.md", FROZEN)
    preflight_receipt = verify_commit(OLD / "STAGE0.json", FROZEN)
    old = read(OLD / "PINS.json")
    versions = old["versions"]
    assert (version("numpy"), version("python-sat"), sys.version) == (
        versions["numpy"], versions["sat"], versions["python"])
    assert len(old["files"]) == len({spec["path"] for spec in old["files"]})
    for spec in old["files"]:
        assert_pin(ROOT / spec["path"], spec)
    scripts = sorted((ROOT / "scripts").glob("fg1605_*.py"))
    assert len(scripts) == 7
    old_scripts = []
    for path in scripts:
        ref = FROZEN if path.name in {"fg1605_runtime.py", "fg1605_preflight.py",
                                      "fg1605_panel.py", "fg1605_grade.py"} else EXPORT_FREEZE
        old_scripts.append(verify_commit(path, ref))

    lane3_ref = subprocess.check_output(["git", "-C", str(LANE3), "rev-parse", "HEAD"], text=True).strip()
    source_refs = []
    for name in ("PLAN.md", "SOURCE_RESERVATION.json"):
        rel = f"{RECEIPTS}/{name}"
        archived = subprocess.check_output(["git", "-C", str(LANE3), "show", f"{lane3_ref}:{rel}"])
        assert archived == (ROOT / rel).read_bytes(), rel
        source_refs.append(pin(ROOT / rel))
    archived_cuts = read(OLD / "GENERATOR.json")["cuts"]["899"]
    cuts = masks()
    assert tuple(cuts["899"]) == ARCHIVED[899] == tuple(archived_cuts)
    assert all(tuple(cuts[str(rung)]) == expected for rung, expected in CUTS.items())

    seal_path = OLD / "SEAL_899.json"
    seal_pin = verify_commit(seal_path, "6db7a17ca")
    seal = read(seal_path)
    label = "W4-29-FI1-floor"
    outcome_spec, selected = seal["outcomes"][label], seal["outputs"][label]
    assert_pin(ROOT / outcome_spec["path"], outcome_spec)
    outcome = read(ROOT / outcome_spec["path"])
    assert outcome["selection"] == selected and outcome["rule"] == "R2"
    for spec in (outcome["packet"], outcome["phase_a"]["output"], selected):
        assert_pin(ROOT / spec["path"], spec)
    packet = read(ROOT / outcome["packet"]["path"])
    prior = read(ROOT / outcome["phase_a"]["output"]["path"])["certificate"]
    answer = read(ROOT / selected["path"])["certificate"]
    cropped = prefix_packet(packet)
    assert tuple(map(len, cropped["crib"])) == ARCHIVED[899]
    assert replay(cropped, prior, "W4") == replay(packet, answer, "W4") == 9
    assert all(answer[k] == prior[k] for k in ("q", "T"))
    run, toys = timed("remedy-toys", 600, "lg1603_toys.py")
    fields = ("cases", "impossible", "keys", "endings", "seeds")
    expected = read(OLD / "STAGE0.json")["toys"]
    assert run["status"] == "PASS" and {k: toys[k] for k in fields} == expected
    grader_run, grader = timed("grader-toy", 120, "lg1603_preflight.py", "toy")
    assert grader_run["status"] == "PASS" and grader["text_queries"] == 64
    assert max(run["peak_rss_bytes"], grader_run["peak_rss_bytes"]) < 4 * GIB
    new_files = sorted((ROOT / "scripts").glob("fg1608_*.py"))
    assert len(new_files) == 7
    all_specs = {s["path"]: s for s in (*old["files"], *old_scripts, pins, plan, preflight_receipt,
                  seal_pin, *source_refs, *map(pin, new_files))}
    write(OUT / "PINS.json", dict(files=[all_specs[k] for k in sorted(all_specs)],
                                versions=versions, inherited_files=len(old["files"])))
    checkpoint("STAGE0", status="PASS", files=len(all_specs), inherited_files=len(old["files"]),
               historical_scripts=len(old_scripts), cuts={k: cuts[k] for k in ("899", "770", "640")},
               lane3_commit=lane3_ref, lane3_receipts=source_refs,
               messages_replayed=9, certificate=selected, toys=expected, grader_toys=64)


if __name__ == "__main__":
    setup()
    try:
        preflight()
    except Exception as error:
        checkpoint("STAGE0", status="STAGE0-FAIL", reason=str(error) or type(error).__name__)
        raise
