"""Run the opened correctness checks and the committed six-sheet fresh pilot."""

from collections import deque
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

from dr2012_model import LENGTHS, MIN_CORRECT, replay, trace
from ec2122_common import OUT, ROOT, SIZES, WORK, awake, begin, check, checkpoint, input_p37, p37, setup
from ec2122_packets import committed, freeze, git, release, seal
from ft1578_runtime import interruptible, pin, read, verify, write
import sf2097_search as reader


CORRECTNESS = ("W4", "tree-shuffle", "glyph-shuffle", "FI2")


def commit(paths, message):
    relative = [str(path.relative_to(ROOT)) for path in paths]
    git("add", "--", *relative)
    git("diff", "--cached", "--check", "--", *relative)
    subprocess.run([sys.executable, "-B", "scripts/check_artifact_budget.py"], check=True, timeout=30, cwd=ROOT)
    git("commit", "-m", message, "--", *relative)


def queue(sheets, directory, config_path, deadline):
    """Use two concurrent sheet workers, with one active solver per sheet."""
    directory.mkdir(parents=True, exist_ok=True)
    jobs = deque(sheets.items())
    active = {}
    results = {}
    try:
        while jobs or active:
            if awake() >= deadline:
                break
            while jobs and len(active) < 2:
                name, spec = jobs.popleft()
                target = directory / name
                target.mkdir()
                write(target / "dispatch.json", dict(spec=spec, config=str(config_path), deadline=deadline))
                with (target / "worker.log").open("wb") as log:
                    process = subprocess.Popen([sys.executable, "-B", __file__, "sheet", str(target)],
                                               stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
                active[name] = process, target
            for name, (process, target) in list(active.items()):
                if process.poll() is None:
                    continue
                del active[name]
                result = target / "result.json"
                results[name] = (pin(result) if process.returncode == 0 and result.is_file() else
                                 dict(error=process.returncode, log=pin(target / "worker.log")))
            write(directory / "progress.json", dict(complete=results, pending=[name for name, _ in jobs],
                                                     active=list(active)))
            if jobs or active:
                time.sleep(.75)
    finally:
        for process, _ in active.values():
            process.terminate()
        for name, (process, target) in active.items():
            try:
                process.wait(timeout=6)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()
            path = target / "result.json"
            if process.returncode == 0 and path.exists():
                results[name] = pin(path)
            else:
                results[name] = dict(error="STAGE_AWAKE_LIMIT", log=pin(target / "worker.log"),
                                     last_progress=read(target / "progress.json"))
        results.update({name: dict(error="STAGE_AWAKE_LIMIT_BEFORE_DISPATCH") for name, _ in jobs})
    return results


def sheet(directory):
    from ec2122_engine import solve_packet

    job = read(directory / "dispatch.json")
    config = read(Path(job["config"]))
    config = config.get("solver", config)
    solve_packet(directory, job["spec"], config, job["deadline"])


def checked_proofs(result):
    rows = {}
    for width, proof in result["proofs"].items():
        row = dict(status=proof["status"], cpu_s=proof.get("cpu_s"),
                   reason=proof.get("reason"), cap_cpu_s=proof.get("cap_cpu_s"))
        if proof["status"] == "KEYLESS":
            cert = proof["certificate"]
            log = ROOT / verify(cert["checker_log"])["path"]
            assert "s VERIFIED" in log.read_text()
            row["lrats"] = cert
            row["checker_verified"] = True
        rows[width] = row
    return rows


def evaluate(spec, truth, output):
    if "error" in output:
        return dict(cpu_s=None, read=False, correct=None, verdict="INCOMPLETE", detail=output)
    packet = read(ROOT / verify(spec)["path"])
    result = read(ROOT / verify(output)["path"])
    if result["status"] in ("STAGE_AWAKE_LIMIT", "CPU_OVERRUN"):
        verdict = "INCOMPLETE" if result["status"] == "STAGE_AWAKE_LIMIT" else "CPU OVERRUN"
        return dict(cpu_s=result["cpu_s"], read=False, correct=None, verdict=verdict, detail=output)
    proofs = checked_proofs(result)
    keyless = sum(row.get("checker_verified", False) for row in proofs.values())
    row = dict(cpu_s=result["cpu_s"], read=False, correct=None, checked_sizes=keyless,
               proof_cpu_s=result["proof_cpu_s"], reader_cpu_s=result["reader_cpu_s"],
               keyless_by_size=proofs, selected_size=None, output=output)
    chosen = result["key"]
    if truth is None:
        row.update(verdict="KEYLESS" if keyless == len(SIZES) and chosen is None else
                   "WITNESS" if chosen else "OPEN")
        return row
    planted = truth["plaintext"]
    assert packet["ciphertext"] == truth["glyphs"]
    assert replay(truth["key"], planted, packet["ciphertext"]) == LENGTHS
    row.update(true_size=truth["size"], book=truth["source"]["book"], verdict="NO READ")
    if chosen:
        scored = reader.score(dict(key=chosen), truth)
        cert = read(ROOT / verify(scored["certified_key"])["path"])
        assert replay(cert["key"], cert["plaintext"], packet["ciphertext"]) == LENGTHS
        assert trace(cert["key"], packet["ciphertext"]) == cert["plaintext"]
        assert scored["correct"] == sum(LENGTHS) - len(scored["differences"])
        row.update(read=scored["correct"] >= MIN_CORRECT, correct=scored["correct"],
                   exact_reencrypted_bodies=len(LENGTHS), selected_size=scored["recovered_size"],
                   certified_differences=scored["differences"], recovery=pin(ROOT / scored["certified_key"]["path"]))
        row["verdict"] = "READ" if row["read"] else "NO READ"
    return row


def opened(deadline, config_path):
    from ec2122_engine import toy_check

    toy = toy_check(deadline, read(config_path), WORK / "stage2-toy")
    control_specs = {label: input_p37(label) for label in CORRECTNESS}
    outputs = queue(control_specs, WORK / "correctness", config_path, deadline)
    historical = p37()["FI2"]
    cert = read(ROOT / verify(historical["recovery_certificate"])["path"])
    truth = dict(cert, size=historical["true_size"], glyphs=read(
        ROOT / verify(control_specs["FI2"])["path"])["ciphertext"], source=dict(book=51618))
    rows = {label: evaluate(control_specs[label], truth if label == "FI2" else None, outputs[label])
            for label in CORRECTNESS}
    approved = rows["FI2"]["correct"] == sum(LENGTHS) and all(
        rows[label]["verdict"] == "KEYLESS" for label in CORRECTNESS[:-1])
    return checkpoint("STAGE2_CORRECTNESS", status="PASS" if approved else "FAIL",
                      toy=toy, rows=rows, passed=approved)


def pilot():
    from ec2122_engine import configuration

    diagnostic = read(OUT / "STAGE1_CAUSE.json")
    assert diagnostic["status"] == "COMPLETE"
    deadline = begin(2)
    config = configuration(diagnostic)
    config_path = OUT / "CS2122_V1.json"
    write(config_path, config)
    # Leave room to seal and independently replay results within the stage.
    dispatch_deadline = deadline - 120
    precheck = opened(dispatch_deadline, config_path)
    # The fresh protocol remains fixed regardless of the opened results.
    # A correctness failure is included in the pilot bar.
    if awake() >= dispatch_deadline:
        return checkpoint("STAGE2", status="INCOMPLETE", reason="Stage limit reached during opened checks",
                          correctness=pin(OUT / "STAGE2_CORRECTNESS.json"))
    freeze("pilot", dispatch_deadline, config)
    protocol_path = OUT / "PILOT_PROTOCOL.json"
    scripts = sorted((ROOT / "scripts").glob("ec2122_*.py"))
    receipts = sorted(OUT.glob("*.json"))
    commit(scripts + receipts, "Preregister cs2122-v1 synthetic English crib pilot")
    manifest_path = seal("pilot", dispatch_deadline)
    manifest = read(manifest_path)
    assert not (OUT / "PILOT_OUTPUTS.json").exists()
    order = manifest["opaque_order"]
    outputs = queue({label: manifest["packets"][label] for label in order}, WORK / "pilot" / "solve",
                    protocol_path, dispatch_deadline)
    incomplete = any("error" in spec for spec in outputs.values())
    checkpoint("PILOT_OUTPUTS", status="SEALED_PARTIAL" if incomplete else "SEALED", rows=outputs,
               packets=pin(manifest_path), evaluator_opened=False)
    sealed = OUT / "PILOT_OUTPUTS.json"
    commit([manifest_path, sealed], "Seal cs2122-v1 pilot outputs before grading")
    vault, output_commit = release(manifest, sealed)
    rows = {}
    for tag in order:
        label = vault["identities"][tag]
        rows[label] = evaluate(manifest["packets"][tag], vault["answers"].get(label), outputs[tag]) | {"tag": tag}
    english = sum(rows[label]["read"] for label in ("EN1", "EN2", "EN3", "EN4"))
    finnish = rows["FI1"]["read"]
    tree = rows["tree-shuffle"]["verdict"] == "KEYLESS"
    incomplete |= any(row["verdict"] == "INCOMPLETE" for row in rows.values())
    suite = precheck["passed"] and english >= 3 and finnish and tree and not incomplete
    check(deadline)
    status = "PASS" if suite else "INCOMPLETE" if incomplete else "FAIL"
    return checkpoint("STAGE2", status=status, eng_reads=english,
                      fin_read=finnish, tree_keyless=tree, rows=rows, correctness_pass=precheck["passed"],
                      output_commit=output_commit, evaluator_opened=True, eye_glyphs_accessed=False)


def price(config):
    from statistics import mean

    precheck = read(OUT / "STAGE2_CORRECTNESS.json")
    pilot = read(OUT / "STAGE2.json")
    assert precheck["passed"] and pilot["tree_keyless"]
    controls = {label: precheck["rows"][label]["cpu_s"] for label in CORRECTNESS[:-1]}
    controls["fresh-tree-shuffle"] = pilot["rows"]["tree-shuffle"]["cpu_s"]
    previous = read(ROOT / "results/w4proof_2110_20261130/EYE_PRICE.json")
    panels, patterns = previous["panels"], previous["patterns_per_panel"]
    cap = config["sheet_cpu_s"]
    ideal = panels * patterns * cap / 7200
    return checkpoint("EYE_PRICE", status="PROJECTION_ONLY", control_s=controls, panels=panels,
                      patterns_per_panel=patterns, workers=2, cap_cpu_s=cap,
                      direct_mean_ideal_hours=panels * patterns * mean(controls.values()) / 7200,
                      direct_slowest_ideal_hours=panels * patterns * max(controls.values()) / 7200,
                      direct_hard_cap_ideal_hours=ideal,
                      basis="If a cs2122-v1 control-like CPU cost transfers to every one of 8,240 openings "
                            "in each of the target and both null panels. Ideal two-worker throughput. "
                            "No Eye input or opening bank access.")


def gate():
    assert read(OUT / "STAGE2.json")["status"] == "PASS"
    deadline = begin(3)
    config = read(OUT / "CS2122_V1.json")
    freeze("P38", deadline, config)
    protocol_path = OUT / "P38_PROTOCOL.json"
    commit([protocol_path], "Freeze P38 cs2122-v1 before drawing synthetic sheets")
    manifest_path = seal("P38", deadline)
    costing = price(config)
    check(deadline)
    checkpoint("STAGE3", status="SEALED_UNRUN", packets=pin(manifest_path),
               price=pin(OUT / "EYE_PRICE.json"), ideal_mean_hours=costing["direct_mean_ideal_hours"],
               solver_calls=0)


if __name__ == "__main__":
    setup()
    interruptible()
    match sys.argv[1:]:
        case ["pilot"]:
            pilot()
        case ["p38"]:
            gate()
        case ["sheet", path]:
            sheet(Path(path))
        case _:
            raise SystemExit("Use pilot or p38")
