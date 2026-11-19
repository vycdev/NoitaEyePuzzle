"""Run finite and opened full-size proof controls under the local watchdog."""
from pathlib import Path
import sys

from pf1474_common import (
    OUT, PROOF_CAP, PYTHON, ROOT, WORK,
    checkpoint, children, clean, job, load, pin, setup, supervise, verify_key, write,
)
from pf1474_engine import distance, hidden_positions
from cl1466_engine import load_case
from nm1399_run import physical
from sc1409_replay_io import text_hash

ENGINE = ROOT / "scripts/pf1474_engine.py"


def proof_job(packet, root, candidate, directory, radius=20, safety_witness=None, *, fixed=False):
    output = directory / "result.json"
    args = ["--safety-phase-witness", safety_witness] if safety_witness else []
    if fixed:
        args.append("--fix-safety-witness")
    command = lambda start: [PYTHON, "-B", ENGINE, "--prove", packet, root, candidate, radius,
                             output, start + PROOF_CAP - .65, *args]
    return job(directory, PROOF_CAP, command), output


def proof_result(report, output, case, reference, radius=20):
    saved = load(output) if output.exists() else {}
    state = saved.get("status")
    if not report["watchdog"]:
        clean(report)
    if report["watchdog"] or state in ("TIMEOUT", "RUNNING"):
        status = "TIMEOUT"
    else:
        assert state in ("SAT", "UNSAT"), saved
        status = state
    delta = None
    if status == "SAT":
        key = saved["far"]
        delta = check_far(case, reference, key, radius)
        assert delta == saved["distance"] and text_hash(key["plaintext"]) == saved["far_sha256"]
    return dict(status=status, distance=delta, seconds=report["awake_seconds"],
                solver_seconds=saved.get("seconds"), cnf=saved.get("cnf"), pure=saved.get("pure"),
                peak_rss_bytes=report["peak_rss_bytes"], watchdog=report["watchdog"],
                child=pin(output.parent / "child.json"), result=pin(output) if output.exists() else None)


def check_far(case, reference, key, radius):
    physical(case.packet(), key, key["plaintext"], case.names, case.moves)
    verify_key(case, key)
    delta = distance(hidden_positions(case), reference, key["plaintext"])
    assert delta > radius
    return delta


def run_controls(label):
    from pf1474_archives import struct_archive

    packet, source, root, truth, cap = struct_archive(label)
    case = load_case(packet)
    hidden = hidden_positions(case)
    reference = truth["plaintext"]
    raw = load(source)
    records = [row["witness"] for row in raw["certificates"]
               if row["seconds"] + raw["solver_startup_seconds"] <= cap
               and row["peak_rss_bytes"] < 4*(1 << 30)]
    wrong = max(records, key=lambda key: distance(hidden, reference, key["plaintext"]))
    verify_key(case, wrong)
    planted_distance = check_far(case, wrong["plaintext"], truth, 20)
    folder = WORK / "safety" / ("1470_" + label)
    folder.mkdir(parents=True, exist_ok=True)
    truth_text, wrong_text, far_key = (folder / f"{tag}.json" for tag in ("truth", "wrong", "far"))
    write(truth_text, reference)
    write(wrong_text, wrong["plaintext"])
    write(far_key, truth)
    rows = {}
    for tag, candidate in (("truth", truth_text), ("wrong", wrong_text)):
        # A fixed far key certifies the existential safety control in the
        # same formula. Selection itself never supplies a witness to SAT.
        support = far_key if tag == "wrong" else None
        task, output = proof_job(packet, root, candidate, folder / tag, safety_witness=support,
                                 fixed=support is not None)
        prior = task.directory / "child.json"
        report = load(prior) if prior.exists() else (yield task)
        rows[tag] = proof_result(report, output, case, load(candidate))
    assert rows["wrong"]["status"] == "SAT", rows["wrong"]
    result = dict(**rows, wrong_to_plant=planted_distance, wrong_fixed_witness=True)
    checkpoint(f"SAFETY_{label.upper()}", status="PASS", result=result)
    return result


def stage1():
    assert load(OUT / "STAGE0.json")["status"] == "PASS"
    if not (OUT / "STAGE1_START.json").exists():
        checkpoint("STAGE1_START", status="RUNNING")
    toys = WORK / "toys.json"
    if not toys.exists():
        result, = children(job(WORK / "toy_child", 240,
                               [PYTHON, "-B", ROOT / "scripts/pf1474_toys.py", toys]))
        clean(result)
    if not (OUT / "TOYS.json").exists():
        write(OUT / "TOYS.json", dict(load(toys), child=pin(WORK / "toy_child/child.json")))
    labels = ("en0", "fi1")
    results = dict(zip(labels, supervise(*(run_controls(label) for label in labels)), strict=True))
    checkpoint("STAGE1", status="PASS", toys=pin(OUT / "TOYS.json"), safety=results)


if __name__ == "__main__":
    setup()
    stage1()
