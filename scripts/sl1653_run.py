"""Run the width-five practice support ladder on the pinned step 1641 packets."""
from collections import Counter
from importlib.metadata import version
from math import comb, prod
import os
import resource
from shutil import disk_usage
import subprocess
from time import sleep

from cf1583_pins import matched, shape
from cf1583_worker import prefix_packet
from fm1577_common import GIB, PYTHON, ROOT, awake, read, utc, write
from gp1581_runtime import pin, same_bytes
from sc1409_sat import SEED
from sl1653_worker import clues, matches
import wf1641_fullcrop as stock

OUT = ROOT / "results/supportladder5_1653_20261123"
WORK = ROOT / "generated/supportladder1653"
ROOTS = ("EN0", "EN1", "FI1")
DONORS = {"EN0": "EN1", "EN1": "EN0", "FI1": "FI0"}
RUNGS = (13, 6, 3)
ARM_CAP = 450
WRONG_CAP = 120
CLOSEOUT = 300
LIMIT = 10_800


def checkpoint(label, **fields):
    start = read(OUT / "START.json")["start_awake"]
    elapsed = awake() - start
    row = dict(utc=utc(), awake_seconds=round(elapsed, 3),
               remaining_awake_seconds=round(LIMIT - elapsed, 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, row["awake_seconds"], row.get("status", ""), flush=True)
    return row


def remaining():
    return read(OUT / "START.json")["start_awake"] + LIMIT - awake()


def begin(label, budget=0):
    free = disk_usage(WORK).free
    status = "STARTED"
    if free < 6 * GIB:
        status = "BLOCKED_DISK"
    if remaining() < budget + CLOSEOUT:
        status = "BLOCKED_TIME"
    checkpoint(label + "_START", status=status, free_disk_bytes=free, reserved_seconds=budget)
    return status


def environment():
    env = os.environ.copy()
    env.update({key: "1" for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                                      "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS")})
    env.update({key: str(WORK / "tmp") for key in ("TMPDIR", "TMP", "TEMP")})
    env.update(PYTHONDONTWRITEBYTECODE="1", XDG_CACHE_HOME=str(WORK / "cache"),
               PYTHONPYCACHEPREFIX=str(WORK / "cache/pyc"), MallocSpaceEfficient="1")
    return env


def launch(label, cap, script, *args):
    status = begin(label, cap)
    if status != "STARTED":
        return checkpoint("RUN_" + label, status=status, budget_seconds=cap), {}
    output = WORK / "outputs" / f"{label}.json"
    log = WORK / "logs" / f"{label}.log"
    assert not output.exists()
    with log.open("x") as stream:
        start = awake()
        stop = start + cap
        child = subprocess.Popen([str(PYTHON), "-B", str(ROOT / "scripts" / script),
                                  str(output), str(stop), *map(str, args)],
                                 stdout=stream, stderr=subprocess.STDOUT, env=environment())
        timed_out = False
        try:
            while True:
                pid, state, usage = os.wait4(child.pid, os.WNOHANG)
                if pid:
                    break
                left = stop - awake()
                if left <= 0:
                    timed_out = True
                    child.kill()
                    _, state, usage = os.wait4(child.pid, 0)
                    break
                sleep(min(.25, left))
        except BaseException:
            child.kill()
            _, state, usage = os.wait4(child.pid, 0)
            raise
        finally:
            child.returncode = os.waitstatus_to_exitcode(state)
        seconds = awake() - start
    raw = read(output) if output.exists() else {}
    status = ("TIME_CAP" if timed_out else "ERROR" if child.returncode
              else raw.get("status", "ERROR"))
    details = {field: raw[field] for field in ("build_seconds", "initial_cnf", "sat",
               "first_candidate_seconds", "elapsed_seconds", "initial_assumptions") if field in raw}
    if status == "ERROR":
        details["error_log"] = log.read_text()[-3000:]
    run = checkpoint("RUN_" + label, status=status, seconds=round(seconds, 3),
                     budget_seconds=cap, cpu_seconds=round(usage.ru_utime + usage.ru_stime, 3),
                     peak_rss_bytes=usage.ru_maxrss, reaped=True, exit=child.returncode,
                     output_sha=pin(output) if output.exists() else None, **details)
    if status == "ERROR":
        raise RuntimeError(f"{label} worker error: {details['error_log']}")
    return run, raw


def prepare():
    original = read(stock.OUT / "FREEZE.json")
    prior = read(stock.PRIOR / "INPUTS.json")["cases"]
    retained = {spec["path"]: spec for spec in read(stock.PRIOR / "RETENTION.json")["files"]}
    for spec in (*original["verified_solver_files"], *original["old_receipts"], original["adapter"]):
        stock.checked(spec)
    assert SEED == original["seed"] and version("python-sat") == original["sat"]

    def load(tag, kind, path):
        spec = prior[tag][kind]
        assert spec == retained[spec["path"]]
        return read(stock.checked(spec, stock.INPUT_ROOT / path))

    answers = {tag: load(tag, "answer", f"answers/{tag}.json") for tag in (*ROOTS, "FI0")}
    prepared = {}
    for tag in ROOTS:
        original_inputs = read(stock.OUT / f"{tag}_INPUTS.json")
        plant = load(tag, "plant", f"packets/{tag}.json")
        control = load(tag, "control", f"packets/{tag}-shuffle.json")
        crop = load(tag, "crop", f"packets/{tag}-prefix.json")
        assert all(prior[tag][key] == spec for key, spec in original_inputs["old_inputs"].items())
        matched(plant, control, original["old_cuts"])
        cases = {}
        for name, data in ((tag, plant), (tag + "-shuffle", control)):
            shape(data)
            assert data["sites"] == [29 * x // 27 for x in range(27)]
            assert data["names"] == data["moves"] == [] and prefix_packet(data) == crop
            full = stock.full_crop(data, answers[tag]["plaintext"])
            path = WORK / "inputs" / f"{name}.json"
            write(path, full)
            cases[name] = pin(path)
            assert same_bytes(cases[name], original_inputs["worker_inputs"][name]), name
        replay = stock.verify_key(read(stock.checked(cases[tag])), answers[tag])
        freq = Counter(x for body in answers[tag]["plaintext"] for x in body)
        assert replay["exact_letters"] == sum(freq.values()) == 1027
        assert replay["exact_bodies"] == 9
        rank = sorted(range(27), key=lambda x: (-freq[x], x))
        prepared[tag] = dict(packets=cases, source_and_key=prior[tag]["answer"],
                             planted_replay=replay, rank=rank, counts=[freq[x] for x in rank],
                             original_inputs=pin(stock.OUT / f"{tag}_INPUTS.json"))
    return answers, prepared, prior["FI0"]["answer"]


def solve(label, spec, rows, letters, cap=ARM_CAP, ordered=False):
    hint = clues(rows, letters, ordered)
    hint_path = WORK / "inputs" / f"{label}-clues.json"
    write(hint_path, hint)
    path = stock.checked(spec)
    run, raw = launch(label, cap, "sl1653_worker.py", path, hint_path)
    grade = None
    if run["status"] == "SAT":
        data, key = read(path), raw["certificate"]
        assert raw["initial_assumptions"] == 0
        assert key["plaintext"] == data["crib"] and matches(key["T"], hint)
        grade = stock.verify_key(data, key)
        assert grade["exact_bodies"] == 9 and grade["exact_letters"] == 1027
    if run["status"] == "UNSAT":
        assert raw["certificate"] is None and raw["initial_assumptions"] == 0
    return dict(label=label, status=run["status"], seconds=run.get("seconds"),
                budget_seconds=cap, k=len(letters), ordered=ordered, letters=letters,
                packet=spec, hints=pin(hint_path), independent_replay=grade,
                worker_receipt=pin(OUT / f"RUN_{label}.json"))


def panel(answers, prepared, pilot):
    results = {}
    for tag in ROOTS:
        item = prepared[tag]
        trials = []
        picked = pilot if tag == "EN0" else None
        for k in RUNGS:
            trial = solve(f"{tag}-k{k}", item["packets"][tag], answers[tag]["T"], item["rank"][:k])
            trials.append(trial)
            assert trial["status"] != "UNSAT", "True key rejected after replay and exact parity"
            if trial["status"] != "SAT":
                break
            picked = trial
        results[tag] = dict(trials=trials, smallest_solved=picked)
        checkpoint(f"LADDER_{tag}", status="MEASURED", **results[tag])

    # Prioritize matched shuffles for all roots before the wrong-support controls.
    for tag, row in results.items():
        picked = row["smallest_solved"]
        if picked is None:
            row.update(shuffle=None, wrong=None)
            continue
        letters = picked["letters"]
        row["shuffle"] = solve(f"{tag}-shuffle-k{len(letters)}", prepared[tag]["packets"][tag + "-shuffle"],
                               answers[tag]["T"], letters)
    for tag, row in results.items():
        picked = row["smallest_solved"]
        if picked is None:
            continue
        donor, letters = DONORS[tag], picked["letters"]
        if remaining() < CLOSEOUT + WRONG_CAP:
            row["wrong"] = dict(status="SKIPPED_TIME", donor=donor)
            continue
        right = clues(answers[tag]["T"], letters)
        wrong = clues(answers[donor]["T"], letters)
        differences = sum(left != other for left, other in zip(right["supports"], wrong["supports"], strict=True))
        assert differences
        row["wrong"] = dict(donor=donor, differing_supports=differences,
                            **solve(f"{tag}-wrong-k{len(letters)}", prepared[tag]["packets"][tag],
                                    answers[donor]["T"], letters, WRONG_CAP))
    return results


def handoff(pilot, results):
    by_size = {size: comb(29, size) for size in (0, 2, 3, 4, 5)}
    per_letter = sum(by_size.values())
    spaces = {}
    for tag, row in results.items():
        picked = row["smallest_solved"]
        if picked is None:
            continue
        hints = read(stock.checked(picked["hints"]))
        sizes = [len(sites) for _, sites in hints["supports"]]
        k = len(sizes)
        spaces[tag] = dict(k=k, letters=picked["letters"], unrestricted_count_per_letter=per_letter,
                           unrestricted_product=per_letter**k, planted_sizes=sizes,
                           count_per_letter_at_planted_size=[by_size[size] for size in sizes],
                           product_at_planted_sizes=prod(by_size[size] for size in sizes))
    if not results and pilot["status"] == "SAT":
        raise AssertionError("Pilot passed but the ladder was not recorded")
    eligible = [tag for tag, space in spaces.items() if space["k"] <= 6]
    return dict(legal_per_letter_by_size=by_size, unrestricted_per_letter=per_letter,
                spaces=spaces, eligible_for_proposal=eligible, proposal_required=len(eligible) >= 2)


def main():
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    assert begin("STAGE1", 180) == "STARTED"
    run, parity = launch("parity", 180, "sl1653_checks.py")
    checkpoint("STAGE1", status=run["status"], **{k: v for k, v in parity.items() if k != "status"})
    if run["status"] != "PASS":
        return
    assert begin("STAGE2", ARM_CAP) == "STARTED"
    answers, prepared, fi0 = prepare()
    checkpoint("INPUTS", status="MATCHED_1641", roots=prepared, finnish_wrong_support_donor=fi0,
               seed=SEED, pilot_cap_seconds=ARM_CAP, rung_caps_seconds=ARM_CAP,
               wrong_control_cap_seconds=WRONG_CAP, rungs=RUNGS, donors=DONORS,
               solver_files=[pin(ROOT / "scripts" / name) for name in
                             ("sl1653_checks.py", "sl1653_worker.py", "sl1653_run.py")])
    tag = "EN0"
    path = prepared[tag]["packets"][tag]
    rows, letters = answers[tag]["T"], prepared[tag]["rank"]
    pilot = solve("EN0-all-supports", path, rows, letters)
    assert pilot["status"] != "UNSAT"
    endpoint = None
    if pilot["status"] == "TIME_CAP":
        endpoint = solve("EN0-ordered-endpoints", path, rows, letters, ordered=True)
        assert endpoint["status"] != "UNSAT"
    checkpoint("STAGE2", status=pilot["status"], pilot=pilot, ordered_endpoint_fallback=endpoint)

    status = begin("STAGE3")
    results = panel(answers, prepared, pilot) if pilot["status"] == "SAT" and status == "STARTED" else {}
    checkpoint("STAGE3", status="MEASURED" if results else "SKIPPED", roots=results,
               pilot_status=pilot["status"], stage_start_status=status)
    begin("STAGE4")
    checkpoint("STAGE4", status="MEASURED", **handoff(pilot, results))


if __name__ == "__main__":
    main()
