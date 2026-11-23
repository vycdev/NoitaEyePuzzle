"""Serial controller for the opened step 1655 width-five practice panel."""
from argparse import ArgumentParser
from collections import Counter
from importlib.metadata import version
import os
from pathlib import Path
import resource
from shutil import disk_usage
import subprocess
from time import sleep

from cw1655_worker import coordinates
from fm1577_common import GIB, LENGTHS, PYTHON, ROOT, awake, read, utc, write
from gp1581_runtime import pin, same_bytes
from sc1409_sat import SEED
from sl1653_worker import clues, matches
import wf1641_fullcrop as stock

OUT = ROOT / "results/widthfivecube29_1655_20261123"
WORK = ROOT / "generated/wfcube1655"
SUPPORT = ROOT / "results/supportladder5_1653_20261123"
ROOTS = ("EN0", "EN1", "FI1")
LETTERS = {"EN0": [26, 4, 19], "EN1": [26, 4, 19], "FI1": [26, 0, 19]}
HARD = 14_400
DISPATCH = 9_600
PLANT = 2_700
SHUFFLE = 450
RESERVE = 240
MIN_DISK = 6 * GIB
SCRIPTS = ("cw1655_checks.py", "cw1655_worker.py", "cw1655_run.py")


class DispatchBlocked(RuntimeError):
    pass


def elapsed():
    return awake() - read(OUT / "START.json")["start_awake"]


def checkpoint(name, **fields):
    seconds = elapsed()
    result = dict(utc=utc(), awake_seconds=round(seconds, 3),
                  remaining_seconds=round(HARD - seconds, 3), **fields)
    write(OUT / f"{name}.json", result)
    print(name, result["awake_seconds"], result.get("status", ""), flush=True)
    return result


def environment():
    env = os.environ.copy()
    for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
        env[key] = "1"
    for key in ("TMPDIR", "TMP", "TEMP"):
        env[key] = str(WORK / "tmp")
    env.update(PYTHONDONTWRITEBYTECODE="1", XDG_CACHE_HOME=str(WORK / "cache"),
               PYTHONPYCACHEPREFIX=str(WORK / "cache/pyc"), MallocSpaceEfficient="1")
    return env


def resources():
    rows = [read(path) for path in sorted(OUT.glob("RUN_*.json"))]
    return dict(children=len(rows), cpu_seconds=round(sum(row["cpu_seconds"] for row in rows), 3),
                dispatch_seconds=round(sum(row["dispatch_seconds"] for row in rows), 3),
                peak_rss_bytes=max((row["peak_rss_bytes"] for row in rows), default=0))


def launch(label, budget, script, *args, stage_stop=None):
    output = WORK / "outputs" / f"{label}.json"
    log = WORK / "logs" / f"{label}.log"
    assert not output.exists()
    free = disk_usage(WORK).free
    checkpoint(f"ARM_{label}_START", free_bytes=free, budget=budget, script=script)
    if free < MIN_DISK:
        raise DispatchBlocked(f"{label} requires 6 GiB free before child launch")
    left = min(HARD - elapsed() - RESERVE, DISPATCH - resources()["dispatch_seconds"])
    if left < budget and (stage_stop is None or left < stage_stop - awake()):
        raise DispatchBlocked(f"{label} cannot fit its budget within the task and dispatch limits")
    with log.open("x") as stream:
        start = awake()
        stop = min(start + budget, start + left, stage_stop if stage_stop is not None else float("inf"))
        if stop <= start:
            raise DispatchBlocked(f"{label} has no time left in its stage")
        child = subprocess.Popen([str(PYTHON), "-B", str(ROOT / "scripts" / script),
                                  str(output), str(stop), *map(str, args)],
                                 stdout=stream, stderr=subprocess.STDOUT, env=environment())
        killed = False
        try:
            while True:
                pid, state, usage = os.wait4(child.pid, os.WNOHANG)
                if pid:
                    break
                until = stop - awake()
                if until <= 0:
                    killed = True
                    child.kill()
                    _, state, usage = os.wait4(child.pid, 0)
                    break
                sleep(min(.5, until))
        except BaseException:
            child.kill()
            _, state, usage = os.wait4(child.pid, 0)
            raise
        finally:
            child.returncode = os.waitstatus_to_exitcode(state)

    duration = awake() - start
    raw = read(output) if output.exists() else {}
    state = "TIME_CAP" if killed else "ERROR" if child.returncode else raw.get("status", "ERROR")
    grade = None
    if state == "SAT":
        packet = read(args[0])
        key = raw["certificate"]
        assert key["plaintext"] == packet["crib"]
        grade = stock.verify_key(packet, key)
        assert grade["exact_bodies"] == 9 and grade["exact_letters"] == 1027
        if script == "sl1653_worker.py":
            assert matches(key["T"], read(args[1]))
    public = {name: val for name, val in raw.items() if name != "certificate"}
    if state == "ERROR":
        public["error_tail"] = log.read_text()[-3500:]
    filters = raw.get("filters", {})
    durations = raw.get("leaf_slice_seconds", {})
    run = checkpoint(f"RUN_{label}", status=state, requested_budget_seconds=budget,
                     available_budget_seconds=round(stop-start, 3),
                     dispatch_seconds=round(duration, 3), cpu_seconds=round(usage.ru_utime+usage.ru_stime, 3),
                     peak_rss_bytes=usage.ru_maxrss, watchdog_killed=killed,
                     exit=child.returncode, reaped=True, output_pin=pin(output) if raw else None,
                     independent_replay=grade, leaves=filters.get("leaves"),
                     row_only=filters.get("row_only"), row_rejected=filters.get("row_rejected"),
                     propagation_prefixes=len(raw.get("propagation_prefixes", ())),
                     sat_prefixes=len(raw.get("sat_refutations", ())),
                     open_leaves=len(raw["open_leaves"]) if raw.get("open_leaves") is not None else None,
                     longest_leaf_slice_total_seconds=max(durations.values(), default=0.),
                     detail=public)
    return run


def pinned_inputs():
    checked_files = {}
    previous = read(SUPPORT / "INPUTS.json")["roots"]
    original = read(stock.OUT / "FREEZE.json")
    assert original["seed"] == SEED and original["sat"] == version("python-sat")
    for spec in (*original["verified_solver_files"], *original["old_receipts"], original["adapter"]):
        stock.checked(spec)
    for tag in ROOTS:
        history = read(stock.OUT / f"{tag}_INPUTS.json")["worker_inputs"]
        for name in (tag, tag + "-shuffle"):
            spec = previous[tag]["packets"][name]
            current = ROOT / spec["path"]
            if current.is_file():
                path = stock.checked(spec, ROOT / f"generated/supportladder1653/inputs/{name}.json")
            else:
                prior = read(stock.PRIOR / "INPUTS.json")["cases"][tag]
                kind = "plant" if name == tag else "control"
                masked = read(stock.checked(prior[kind], stock.INPUT_ROOT / f"packets/{name}.json"))
                answer = read(stock.checked(prior["answer"], stock.INPUT_ROOT / f"answers/{tag}.json"))
                path = WORK / "inputs" / f"{name}.json"
                write(path, stock.full_crop(masked, answer["plaintext"]))
            derived = pin(path)
            assert same_bytes(derived, history[name]) and same_bytes(derived, spec)
            data = read(path)
            assert data["n"] == 29 and data["a"] == 27 and data["sites"] == original["readers"]
            assert not data["names"] and not data["moves"] and list(map(len, data["crib"])) == list(LENGTHS)
            counts = Counter(x for body in data["crib"] for x in body)
            assert sorted(counts, key=lambda x: (-counts[x], x))[:3] == LETTERS[tag]
            assert all(type(x) is int and 0 <= x < data["a"] for x in counts)
            checked_files[name] = derived
        assert read(ROOT / checked_files[tag]["path"])["crib"] == read(
            ROOT / checked_files[tag + "-shuffle"]["path"])["crib"]
    checkpoint("INPUTS", status="MATCHED_1641_AND_1653", inputs=checked_files,
               old_solver_files=original["verified_solver_files"], letters=LETTERS)
    return {tag: ROOT / spec["path"] for tag, spec in checked_files.items()}


def oracle_rungs(packet):
    # The known support projection is needed only for this diagnostic rung.
    # It never enters the withheld-support search's argument list.
    prior = read(SUPPORT / "INPUTS.json")["roots"]["EN0"]["source_and_key"]
    source = read(stock.checked(prior, stock.INPUT_ROOT / "answers/EN0.json"))
    assert source["plaintext"] == read(packet)["crib"]
    files = []
    for k in (1, 2):
        path = WORK / "inputs" / f"EN0-k{k}-clues.json"
        write(path, clues(source["T"], LETTERS["EN0"][:k]))
        files.append(path)
    stage_start = awake()
    checkpoint("STAGE2_START", status="STARTED", limit_seconds=600, start_awake=stage_start,
               hint_files=[pin(path) for path in files])
    arms = [launch(f"EN0-k{k}", 300, "sl1653_worker.py", packet, path, stage_stop=stage_start+600)
            for k, path in enumerate(files, 1)]
    status = "MEASURED" if all(r["status"] in {"SAT", "TIME_CAP"} for r in arms) else "ERROR"
    checkpoint("STAGE2", status=status, elapsed_stage_seconds=round(awake()-stage_start, 3),
               rungs=[{name: run[name] for name in ("status", "dispatch_seconds", "cpu_seconds",
                       "available_budget_seconds", "independent_replay")} for run in arms])
    if status != "MEASURED":
        raise DispatchBlocked("The true-site oracle reported a worker error or unexpected contradiction")
    return arms[0]["status"] == "SAT"


def freeze(top_first):
    path = OUT / "FREEZE.json"
    assert not path.exists()
    checkpoint("FREEZE", status="FROZEN", letters=LETTERS, oracle_rule="letter_26_first" if top_first else
               "top_three", letter_26_first=top_first, flag_count=8, per_letter=8 if top_first else 3,
               rank="descending (1 + moved trail length) * (1 + stationary trail length), then "
                    "descending supplied count, ascending letter ID and ascending site",
               allow_viable_fewer=True, branch_order=[0, 1],
               conflict_ladder=[8, 32, 128, 512, 2048], tail="repeat 2048", per_leaf_awake_seconds=12,
               slice="one native limited solve per leaf per round, retire after 12 cumulative native "
                     "awake seconds with allowance for the last call to finish",
               decisions="max(12000, 2 * formula variable count)",
               row_check="1653 support_sets projection across all leaves, then intersect with prefix propagation",
               matched="exact plant coordinates on matching shuffled ciphertext, chosen with the same fixed rule",
               key_clues=None, known_letters=1027, readers="floor", cards=29, width=5,
               seed=SEED, sat=version("python-sat"), workers=1,
               plant_budget_seconds=PLANT, shuffle_budget_seconds=SHUFFLE,
               stage4_rule="both English plants SAT, both shuffles produce no key, at least 3600 awake "
                           "seconds and room for both complete dispatch allowances",
               inputs=read(OUT / "INPUTS.json")["inputs"],
               code=[pin(ROOT / "scripts" / name) for name in (*SCRIPTS, "sl1653_space.py",
                     "sl1653_worker.py", "cu1651_worker.py")])
    return path


def arm_summary(run):
    fields = ("status", "dispatch_seconds", "cpu_seconds", "peak_rss_bytes", "leaves",
              "open_leaves", "row_only", "row_rejected", "propagation_prefixes",
              "sat_prefixes", "independent_replay")
    return {field: run[field] for field in fields} | dict(
        time_to_read_seconds=run["detail"].get("verification_seconds"))


def pair(tag, packets, frozen):
    plant = launch(tag, PLANT, "cw1655_worker.py", packets[tag], frozen, tag, "-")
    if "split" not in plant["detail"]:
        raise DispatchBlocked(f"{tag} did not produce a split to match in the shuffle")
    coords = coordinates(plant["detail"]["split"])
    path = WORK / "inputs" / f"{tag}-flags.json"
    write(path, dict(coordinates=coords))
    control = launch(tag + "-shuffle", SHUFFLE, "cw1655_worker.py",
                     packets[tag + "-shuffle"], frozen, tag, path)
    assert coordinates(control["detail"].get("split", [])) == coords or control["status"] == "TIME_CAP"
    result = dict(plant=arm_summary(plant), shuffle=arm_summary(control), flags=coords)
    checkpoint(f"PAIR_{tag}", status="MEASURED", **result)
    return result


def panel():
    packets = pinned_inputs()
    frozen = freeze(oracle_rungs(packets["EN0"]))
    checkpoint("STAGE3_START", status="STARTED", roots=ROOTS[:2], freeze=pin(frozen))
    english = {tag: pair(tag, packets, frozen) for tag in ROOTS[:2]}
    checkpoint("STAGE3", status="MEASURED", roots=english)
    awake_left = HARD - elapsed()
    dispatch_left = DISPATCH - resources()["dispatch_seconds"]
    both_read = all(row["plant"]["status"] == "SAT" for row in english.values())
    controls = all(row["shuffle"]["status"] in {"UNSAT", "TIME_CAP"} for row in english.values())
    both_over = all(row["plant"]["status"] == "TIME_CAP" and row["plant"]["leaves"] and
                    row["plant"]["open_leaves"] > .1 * row["plant"]["leaves"] for row in english.values())
    checkpoint("STAGE4_START", status="CONDITION_CHECKED", both_read=both_read,
               shuffle_pass=controls, both_capped_over_ten_percent=both_over,
               awake_available=awake_left, dispatch_available=dispatch_left)
    if both_read and controls and awake_left >= 3_600 and dispatch_left >= PLANT + SHUFFLE:
        checkpoint("STAGE4", status="MEASURED", roots={"FI1": pair("FI1", packets, frozen)})
    else:
        checkpoint("STAGE4", status="SKIPPED", both_english_read=both_read,
                   both_shuffles_no_key=controls, at_least_60_minutes=awake_left >= 3_600,
                   dispatch_room=dispatch_left >= PLANT + SHUFFLE, explicit_stop=both_over)


def run():
    started = read(OUT / "STAGE1_START.json")
    result = launch("EXACT", 1_500, "cw1655_checks.py", stage_stop=started["start_awake"] + 1_500)
    checkpoint("STAGE1", status=result["status"], elapsed_stage_seconds=awake()-started["start_awake"],
               exact=result["detail"].get("cases"), custody=resources())
    if result["status"] == "PASS":
        panel()
    else:
        checkpoint("STOP", status="STAGE1_STOP", worker_status=result["status"])


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--after-exact", action="store_true")
    args = parser.parse_args()
    try:
        if args.after_exact:
            assert read(OUT / "STAGE1.json")["status"] == "PASS"
            panel()
        else:
            run()
    except DispatchBlocked as error:
        checkpoint("STOP", status="BLOCKED", reason=str(error))
    finally:
        own = resource.getrusage(resource.RUSAGE_SELF)
        checkpoint("DISPATCH_CLOSE", **resources(), controller_cpu_seconds=own.ru_utime+own.ru_stime,
                   controller_peak_rss_bytes=own.ru_maxrss)
