"""Replay the step 1635 width-five prefix worker with full practice text."""
from collections import Counter
from importlib.metadata import version
from itertools import permutations, product
import os
from pathlib import Path
from shutil import disk_usage
import signal
import subprocess
import sys
from time import sleep

from cf1583_pins import cuts_of, matched, shape
from cf1583_worker import prefix_packet
from cl1466_engine import LayoutCase
from fm1577_common import GIB, LENGTHS, PYTHON, ROOT, awake, read, replay, utc, write
from fm1577_toys import check_rows, packet
from gp1581_runtime import pin
import lg1603_runtime as runtime
from sc1409_sat import SEED
from wf1635_checks import oracle, physical_decode, physical_encode, prefix_projection
from wf1635_inputs import exercised_five
from wf1635_search import move_width

PRIOR = ROOT / "results/widthfive960_1635_20261122"
OUT = ROOT / "results/fullwidthfive_1641_20261122"
WORK = ROOT / "generated/fullwidthfive1641"
INPUT_ROOT = ROOT / "generated/wf1635"
TAGS = ("FI0", "EN0", "EN1", "FI1")
BUDGET = 900
RESERVE = 300


def full_crop(masked, source):
    for crib, line, cipher in zip(masked["crib"], source, masked["ciphertext"], strict=True):
        assert len(crib) == len(line) == len(cipher)
        assert all(type(letter) is int and 0 <= letter < masked["a"] for letter in line)
        assert all(x is None or x == letter for x, letter in zip(crib, line, strict=True))
    result = masked | {"crib": source}
    assert prefix_packet(result) == result
    return result


def tiny():
    # Check the complete projected key sets with both five-site shapes. The
    # three free names and the free row are enumerated without using the SAT
    # transport or its width predicate.
    q, readers = [2, 5, 1, 3, 0, 4], [0, 2, 4]
    text = [[1, 1, 0, 2, 1, 2, 0, 1, 0, 2, 1],
            [0, 2, 1, 2, 0, 1, 1, 0, 2, 1, 0],
            [2, 1, 2, 0, 0, 1, 2, 2, 1, 0, 2]]
    cycle5, cycle32 = [1, 2, 3, 4, 0, 5], [1, 2, 0, 4, 3, 5]
    universe = list(permutations(range(6)))
    bank = [list(row) for row in universe if sum(i != old for i, old in enumerate(row)) <= 5]
    records = []
    with move_width(5):
        assert check_rows(6, readers, universe, "W5") == [455] * 3
        for label, row, other in (("5", cycle5, cycle32), ("3+2", cycle32, cycle5)):
            names = {slot: q[slot] for slot in (1, 3, 4)}
            fixed = {0: other, 2: list(range(6))}
            candidates = []
            for order, free in product(permutations((q[0], q[2], q[5])), bank):
                deck = q[:]
                deck[0], deck[2], deck[5] = order
                candidates.append((deck, [fixed[0], free, fixed[2]]))
            cipher = physical_encode(text, q, [fixed[0], row, fixed[2]], readers)
            for control in (False, True):
                probe = [body[:] for body in cipher]
                if control:
                    line = probe[0]
                    at = next(i for i in range(3, len(line)) if line[i] != line[-1])
                    line[at], line[-1] = line[-1], line[at]
                masked = LayoutCase(6, 3, names, fixed, probe,
                                    [body[:3] + [None] * 8 for body in text], "-", "-", readers)
                adapted = full_crop(packet(masked), text)
                assert adapted["ciphertext"] == probe and adapted["crib"] == text
                complete = LayoutCase(6, 3, names, fixed, probe, adapted["crib"], "-", "-", readers)
                expected = oracle(complete, candidates)
                actual = list(prefix_projection(complete)) if expected else []
                if not expected:
                    import cf1583_worker
                    result = cf1583_worker.search("prefix", adapted, complete)
                    assert result["status"] == "UNSAT" and result["certificate"] is None
                assert len(actual) == len(expected) and set(actual) == expected
                assert bool(expected) != control
                records.append(dict(shape=label, control=control, enumerated=len(candidates),
                                    legal_keys=len(expected), full_letters=33))
    return dict(cases=records, matrix_rows_checked=2160, six_site_rows_rejected=795)


def checked(spec, expected=None):
    path = ROOT / spec["path"]
    if expected is not None:
        assert path == expected and path.resolve() == expected, path
    assert pin(path) == spec, path
    return path


def freeze():
    old = read(PRIOR / "FREEZE.json")
    assert SEED == 1409
    assert old["readers"] == [29 * letter // 27 for letter in range(27)]
    # Include actual Python imports from the local solver stack plus the
    # native library. Do not open the historical corpus/geometry pins.
    imported = {str(Path(mod.__file__).resolve()) for mod in tuple(sys.modules.values())
                if getattr(mod, "__file__", None)}
    relevant = [spec for spec in old["files"] if str(ROOT / spec["path"]) in imported]
    for spec in relevant:
        checked(spec)
    paths = {row["path"] for row in relevant}
    assert {"scripts/wf1635_search.py", "scripts/cf1583_worker.py",
            "scripts/fm1577_encoding.py", "scripts/ck1571_transport.py"} <= paths
    assert any("pysolvers." in path for path in paths)
    assert version("python-sat") == old["versions"]["sat"]
    return dict(seed=SEED, readers=old["readers"], solver=pin(ROOT / "scripts/wf1635_search.py"),
                verified_solver_files=relevant, adapter=pin(Path(__file__).resolve()),
                old_receipts=[pin(PRIOR / file) for file in ("FREEZE.json", "INPUTS.json", "RETENTION.json")],
                old_cuts=old["cuts"], full_cuts=LENGTHS, known=1027, width=5, budget_seconds=BUDGET,
                python=sys.version, sat=version("python-sat"), key_hint=None, workers=1,
                dispatch="FI0 plant then FI0 shuffle; require exact replay and UNSAT before EN0, EN1, FI1")


def verify_key(data, key):
    with move_width(5):
        assert replay(data, key, "W5") == len(data["ciphertext"])
    q, rows, source = (key[field] for field in ("q", "T", "plaintext"))
    assert physical_encode(source, q, rows, data["sites"]) == data["ciphertext"]
    case = LayoutCase(**(data | {"names": dict(data["names"]), "moves": dict(data["moves"])}))
    assert physical_decode(case, q, rows) == source
    return dict(exact_bodies=len(source), exact_letters=sum(map(len, source)),
                exercised_five_site_rows=len(exercised_five(key, data["sites"])))


def inputs(tag, frozen):
    pins = read(PRIOR / "INPUTS.json")["cases"][tag]
    kept = {spec["path"]: spec for spec in read(PRIOR / "RETENTION.json")["files"]}

    def load(spec, relative):
        assert spec == kept[spec["path"]]
        return read(checked(spec, INPUT_ROOT / relative))

    plant = load(pins["plant"], f"packets/{tag}.json")
    crop = load(pins["crop"], f"packets/{tag}-prefix.json")
    control = load(pins["control"], f"packets/{tag}-shuffle.json")
    answer = load(pins["answer"], f"answers/{tag}.json")
    assert set(plant) == set(control) == {"n", "a", "sites", "names", "moves", "ciphertext",
                                           "crib", "lm", "source_model"}
    for data in (plant, control):
        shape(data)
        assert data["names"] == data["moves"] == []
        assert data["lm"] == data["source_model"] == "-"
        assert cuts_of(data["crib"]) == frozen["old_cuts"]
        assert prefix_packet(data) == crop
    matched(plant, control, frozen["old_cuts"])
    changed = [sum(x != y for x, y in zip(left, right, strict=True))
               for left, right in zip(plant["ciphertext"], control["ciphertext"], strict=True)]
    assert changed == [row["changed"] for row in pins["shuffle"]]
    source = answer["plaintext"]
    paired = [full_crop(data, source) for data in (plant, control)]
    worker_files = {}
    for suffix, data in zip(("", "-shuffle"), paired, strict=True):
        target = WORK / "inputs" / f"{tag}{suffix}.json"
        write(target, data)
        worker_files[tag + suffix] = pin(target)
    check = None
    if tag == "FI0":
        spec = kept["generated/wf1635/outputs/FI0-prefix.json"]
        saved = load(spec, "outputs/FI0-prefix.json")
        assert saved["status"] == "SAT"
        check = dict(certificate=spec, **verify_key(crop, saved["certificate"]))
        assert check["exact_bodies"] == 9 and check["exact_letters"] == 960
    return dict(old_inputs={name: pins[name] for name in ("plant", "crop", "control", "answer")},
                worker_inputs=worker_files, exact_old_crop=True, suffix_multisets_matched=9,
                changed_suffix_positions=changed, saved_prefix_replay=check)


def checkpoint(name, **fields):
    start = read(OUT / "START.json")
    elapsed = awake() - start["start_awake"]
    result = dict(utc=utc(), awake_seconds=round(elapsed, 3),
                  remaining_awake_seconds=round(start["hard_awake_seconds"] - elapsed, 3), **fields)
    write(OUT / f"{name}.json", result)
    print(name, result["awake_seconds"], result.get("status", ""), flush=True)
    return result


def begin(name, seconds=0):
    disk = disk_usage(WORK).free
    result = checkpoint(name + "_START", status="RUNNING", disk_free_bytes=disk,
                        reserved_awake_seconds=seconds)
    if disk < 6 * GIB:
        raise OSError("Less than 6 GiB of free disk before dispatch")
    if result["remaining_awake_seconds"] < seconds + RESERVE:
        raise TimeoutError(f"{name} cannot fit its budget before closeout")


def solve(label, spec):
    begin(label, BUDGET)
    path = checked(spec, WORK / "inputs" / f"{label}.json")
    output = WORK / "outputs" / f"{label}.json"
    log = WORK / "logs" / f"{label}.log"
    assert not output.exists()
    with log.open("x") as stream:
        started = awake()
        stop = started + BUDGET
        child = subprocess.Popen(
            [str(PYTHON), "-B", str(ROOT / "scripts/wf1635_search.py"), str(output),
             str(stop), "prefix", "5", str(path), "-", str(WORK), label[:2].lower()],
            stdout=stream, stderr=subprocess.STDOUT, env=runtime.environment())
        try:
            while True:
                pid, state, usage = os.wait4(child.pid, os.WNOHANG)
                if pid:
                    timed_out = False
                    break
                left = stop - awake()
                if left <= 0:
                    child.kill()
                    _, state, usage = os.wait4(child.pid, 0)
                    timed_out = True
                    break
                sleep(min(.25, left))
        except BaseException:
            child.kill()
            _, state, usage = os.wait4(child.pid, 0)
            raise
        finally:
            child.returncode = os.waitstatus_to_exitcode(state)
        seconds = awake() - started
    raw = read(output) if output.exists() else {}
    status = ("TIME_CAP" if timed_out or seconds >= BUDGET else
              "ERROR" if child.returncode else raw.get("status", "ERROR"))
    seal = checkpoint(label + "_RUN", status=status, cap_seconds=BUDGET,
                      seconds=round(seconds, 3), cpu_seconds=round(usage.ru_utime + usage.ru_stime, 3),
                      peak_rss_bytes=usage.ru_maxrss, exit=child.returncode, reaped=True, input=spec,
                      output=pin(output) if output.exists() else None,
                      **{k: raw[k] for k in ("build_seconds", "initial_cnf", "sat",
                                            "initial_assumptions") if k in raw})
    if status == "ERROR":
        raise RuntimeError(f"{label} worker exited {child.returncode}: {log.read_text()[-2000:]}")
    assert status in ("SAT", "UNSAT", "TIME_CAP")
    if status == "SAT":
        assert raw["initial_assumptions"] == 0 and raw["certificate"]["plaintext"] == read(path)["crib"]
        grade = verify_key(read(path), raw["certificate"])
        assert grade["exact_bodies"] == 9 and grade["exact_letters"] == 1027
        seal = checkpoint(label + "_REPLAY", status="PASS", output=seal["output"], **grade)
        return "SAT", seal
    return status, None


def main():
    def interrupt(sig, _frame):
        raise SystemExit(128 + sig)

    for sig in (signal.SIGTERM, signal.SIGINT):
        signal.signal(sig, interrupt)
    runtime.WORK = WORK
    runtime.configure_worker()
    before = "FREEZE"
    try:
        begin(before)
        frozen = freeze()
        checkpoint(before, status="FROZEN", **frozen)
        before = "TINY"
        begin(before)
        checkpoint(before, status="PASS", **tiny())
        outcomes = {}
        for tag in TAGS:
            before = tag + "_INPUTS"
            begin(before, 2 * BUDGET)
            prepared = inputs(tag, frozen)
            checkpoint(before, status="PASS", **prepared)
            pair = {}
            for label, spec in prepared["worker_inputs"].items():
                before = label
                status, grade = solve(label, spec)
                pair[label] = dict(status=status, replay=grade)
                if tag == "FI0" and status != ("SAT" if label == tag else "UNSAT"):
                    break
            outcomes[tag] = pair
            pilot_pass = pair[tag]["status"] == "SAT" and pair.get(tag + "-shuffle", {}).get("status") == "UNSAT"
            if tag == "FI0" and not pilot_pass:
                checkpoint("RESULT", status="PILOT_STOP", outcomes=outcomes, gate_credit=0)
                return
            if tag == "FI0":
                checkpoint("PILOT", status="PASS")
        checkpoint("RESULT", status="PANEL_COMPLETE", outcomes=outcomes, gate_credit=0)
    except Exception as exc:
        checkpoint("STOP", status="STAGE_FAILED", stage=before, reason=str(exc))
        raise


if __name__ == "__main__":
    main()
