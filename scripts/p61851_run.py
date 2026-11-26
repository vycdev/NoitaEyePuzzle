"""Rebuild and run the message-order W6 practice ladder."""

import argparse
import ctypes
from importlib.metadata import version
import os
from random import Random
import shutil
import signal
import subprocess
import sys
import time

from ft1578_runtime import ROOT, GIB, awake, environment, free_disk, pin, read, task_info, utc, verify, write

WORK = ROOT / "generated/peel6_1851"
OUT = ROOT / "results/peel6_1851_20261126"
OLD = ROOT / "results/ladder6_1828_20261126"
ARCHIVE = ROOT / "generated/ladder6_1828"
TAGS = ("w6-en", "w6-fi", "dev-en", "dev-fi")
CONTROLS = ("w6-en-shuffle", "w6-fi-shuffle")
LIMIT = 5 * GIB
CLOSEOUT = 240
CAPS = {1: 60, 2: 600, 3: 1800, 4: 1800}


def checkpoint(name, **fields):
    start = read(OUT / "START.json")
    elapsed = awake() - start["awake"]
    write(OUT / f"{name}.json", dict(utc=utc(), awake_seconds=round(elapsed, 3),
                                    remaining_awake_seconds=round(12600 - elapsed, 3), **fields))


def stage_begin(number, allowance=12600):
    start = read(OUT / "START.json")["awake"]
    now = awake()
    deadline = min(start + 12600 - CLOSEOUT, (start if number == 0 else now) + allowance)
    assert now < deadline, "Awake deadline reached"
    checkpoint(f"STAGE{number}_START", deadline_awake=deadline, free_bytes=free_disk())
    return deadline


def old_case(index, tag, rung):
    source = tag.removesuffix("-shuffle")
    row = next(case for case in index if case["tag"] == tag and case["rung"] == rung)
    verify(row["request"], ARCHIVE / f"ladder-{rung}-{tag}.request.json")
    request = read(ARCHIVE / f"ladder-{rung}-{tag}.request.json")
    assert request["unknown"] == row["withheld"]
    return source, request


def stage0():
    from wd1806_data import replay

    deadline = stage_begin(0, 1200)
    historical = read(OLD / "STAGE0.json")
    draws_ref = verify(read(OLD / "PROTOCOL.json")["draws"])
    draws = read(OLD / "DRAWS.json")["cases"]
    index = read(OLD / "STAGE2.json")["trials"]
    cases = {}
    for tag in TAGS:
        old = historical["cases"][tag]
        pins = [verify(old[field]) for field in ("packet", "evaluator")]
        packet, key = (read(ROOT / spec["path"]) for spec in pins)
        checked = replay(packet, key, 6)
        requests = {}
        for rung in ("4", "8", "all"):
            _, request = old_case(index, tag, rung)
            excluded = set(draws[tag]["withheld"][rung])
            assert set(request["unknown"]) == excluded and request["q"] == key["q"]
            if rung == "all":
                assert excluded == {x for body in packet["crib"] for x in body[:-1] if x}
                expected_rows = [list(range(packet["n"])) for _ in range(packet["a"])]
            else:
                expected_rows = key["T"]
            assert request["packet"] == dict(packet, moves=[[x, row] for x, row in enumerate(expected_rows)
                                                             if x not in excluded])
            requests[rung] = pin(ARCHIVE / f"ladder-{rung}-{tag}.request.json")
        assert [row[0] for row in packet["moves"]] == [0]
        saved = read(ROOT / requests["all"]["path"])["packet"]
        rebuilt_path = WORK / f"{tag}.rebuild.json"
        write(rebuilt_path, dict(saved, moves=[move for move in saved["moves"] if move[0] == 0]))
        rebuilt = verify(pins[0], rebuilt_path)
        cases[tag] = dict(packet=pins[0], rebuilt=rebuilt, key=pins[1], replay=checked,
                          archive_requests=requests)
        assert awake() < deadline

    shuffles = {}
    proofs = read(OLD / "CONTROL_PROOFS.json")
    for tag in CONTROLS:
        old = historical["shuffled_controls"][tag]
        spec = verify(old["packet"])
        source, request = old_case(index, tag, "all")
        plant = read(ROOT / cases[source]["packet"]["path"])
        key = read(ROOT / cases[source]["key"]["path"])
        rng = Random(old["seed"])
        changes = 0
        for body in plant["crib"]:
            tail = body[1:]
            rng.shuffle(tail)
            changes += sum(left != right for left, right in zip(body[1:], tail, strict=True))
            body[1:] = tail
        assert changes == old["changed"] and plant == read(ROOT / spec["path"])
        # Reproduce the old serialized bytes without touching its archive.
        local = WORK / f"{tag}.rebuild.json"
        write(local, plant)
        rebuilt = verify(spec, local)
        expected_rows = [list(range(plant["n"])) for _ in range(plant["a"])]
        assert set(request["unknown"]) == {x for body in plant["crib"] for x in body[:-1] if x}
        assert request["packet"] == dict(plant, moves=[[x, row] for x, row in enumerate(expected_rows)
                                                        if x not in request["unknown"]])
        assert request["q"] == key["q"]
        proof = proofs[tag]
        a, b = (message - 1 for message in proof["messages"])
        i = proof["clock_after_shared_first_move"]
        left, right = (plant["crib"][m] for m in (a, b))
        assert left[:i] == right[:i] and left[0] == proof["shared_first_letter"]
        assert plant["ciphertext"][a][i] == plant["ciphertext"][b][i] == proof["glyph"]
        assert [plant["sites"][left[i]], plant["sites"][right[i]]] == proof["contradictory_sites"]
        shuffles[tag] = dict(packet=spec, rebuilt=rebuilt, changes=changes, seed=old["seed"], proof=proof,
                             archive_request=pin(ARCHIVE / f"ladder-all-{tag}.request.json"))
        assert awake() < deadline
    overlap = {
        "1806": "Exact conditional single-row projection and all-row chronological prefix SAT, without ordered per-row branching and replay.",
        "1809": "Necessary sparse support and return constraints, without row-by-row exact replay.",
        "1812": "Lazy suffix checks on W4 with hidden plaintext, without W6 row rungs.",
        "1828": "Whole-message glyph-path projections pick rows by projected menu size, without message-order prefix replay.",
        "1841": "Duplicate of lossless time-ordered partial binding carry in step 1345, with a narrower move law and unknown reset names.",
        "1846": "Bounded changes to W4 entries with supplied prefixes, without a W6 withheld-row rung.",
    }
    checkpoint("STAGE0", status="PASS", cases=cases, shuffles=shuffles, draws=draws_ref,
               planted_messages=sum(case["replay"]["messages"] for case in cases.values()),
               exact_duplicate=False, overlap=overlap,
               ledger=pin(ROOT / "notes/IDEAS.md"), research_map=pin(ROOT / "data/research-map.json"))


def build_guard():
    source = ROOT / "scripts/sh1723_footprint.c"
    local = WORK / "footprint.c"
    contents = source.read_text()
    assert contents.count("seconds <= 1500") == 1
    local.write_text(contents.replace("seconds <= 1500", "seconds <= 1800"))
    for flags, name in [((), "footprint"), (("-DSH1723_LIBRARY", "-dynamiclib"), "footprint.dylib")]:
        subprocess.run(["clang", "-O2", *flags, str(local), "-o", str(WORK / name)], check=True, timeout=60)
    smoke = subprocess.run([str(WORK / "footprint"), str(LIMIT), "1800", sys.executable, "-B",
                            __file__, "smoke"], capture_output=True, check=True, timeout=30)
    assert smoke.stdout.decode().strip() == f"FOOTPRINT_ACTIVE {LIMIT}"
    return dict(original=pin(source), adapted=pin(local), launcher=pin(WORK / "footprint"),
                library=pin(WORK / "footprint.dylib"), confirmed_bytes=LIMIT)


def confirm_footprint():
    limit = ctypes.CDLL(str(WORK / "footprint.dylib")).sh1723_footprint_limit
    limit.restype = ctypes.c_uint64
    assert limit() == LIMIT
    print(f"FOOTPRINT_ACTIVE {LIMIT}", flush=True)


def worker(request, result):
    confirm_footprint()
    from p61851_solver import search

    allowed = {request, result, result.with_suffix(".json.tmp")}

    def guard(event, args):
        if event == "open" and isinstance(args[0], (str, bytes, os.PathLike)):
            path = ROOT.joinpath(os.fsdecode(args[0])).resolve()
            protected = ("data", "generated", "notes", "raw", "results", "scratch")
            if path not in allowed and (
                any(path.is_relative_to(ROOT / folder) for folder in protected)
                or any(part.startswith(ROOT.name + "-lane") for part in path.parts)
            ):
                raise PermissionError(f"Unexported puzzle data: {path}")
        if event in {"subprocess.Popen", "os.exec", "os.posix_spawn", "os.fork"}:
            raise PermissionError("Single-process puzzle solver")

    sys.addaudithook(guard)
    data = read(request)
    stop = data["cpu_budget"] - .20
    report = lambda state: write(result, state)
    report(search(data["packet"], data["q"], data["unknown"], stop, report))


def request_for(tag, rung, cap):
    stage = read(OUT / "STAGE0.json")
    if tag.startswith("fresh-"):
        request = read(WORK / f"{tag}.source-request.json")
    elif tag in CONTROLS:
        spec = stage["shuffles"][tag]["archive_request"]
        verify(spec)
        request = read(ROOT / spec["path"])
        if rung == "8":
            # Apply the matching plant's exact eight-row draw to the same old shuffle.
            source = tag.removesuffix("-shuffle")
            spec = stage["cases"][source]["archive_requests"]["8"]
            verify(spec)
            plant = read(ROOT / spec["path"])
            request.update(unknown=plant["unknown"], packet=dict(request["packet"], moves=plant["packet"]["moves"]))
    else:
        spec = stage["cases"][tag]["archive_requests"][rung]
        verify(spec)
        request = read(ROOT / spec["path"])
    return {key: request[key] for key in ("packet", "q", "unknown")} | {"cpu_budget": cap}


class Worker:
    def __init__(self, directory, tag, rung, budget):
        free_disk()
        self.tag, self.rung, self.budget = tag, rung, budget
        self.request = directory / f"{tag}.request.json"
        self.result = directory / f"{tag}.worker.json"
        self.log = directory / f"{tag}.log"
        self.started = awake()
        self.peak = self.threads = 0
        self.done = False
        write(self.request, request_for(tag, rung, budget))
        argv = [str(WORK / "footprint"), str(LIMIT), str(budget), sys.executable, "-B", __file__,
                "worker", str(self.request), str(self.result)]
        with self.log.open("x") as log:
            self.process = subprocess.Popen(argv, stdout=log, stderr=subprocess.STDOUT)

    def poll(self, deadline):
        def reap(flags):
            return os.wait4(self.process.pid, flags)

        pid, status, usage = reap(os.WNOHANG)
        reason = None
        if not pid:
            rss, _, threads = task_info(self.process.pid)
            self.peak, self.threads = max(self.peak, rss), max(self.threads, threads)
            if awake() < deadline:
                return None
            self.process.kill()
            pid, status, usage = reap(0)
            reason = "AWAKE_CAP"
        self.done = True
        self.process.returncode = code = os.waitstatus_to_exitcode(status)
        progress = read(self.result) or {}
        cpu = usage.ru_utime + usage.ru_stime
        self.peak = max(self.peak, usage.ru_maxrss)
        assert f"FOOTPRINT_ACTIVE {LIMIT}\n" in self.log.read_text(), self.log
        if reason is None:
            if code == 0:
                reason = progress["status"]
            elif code in (-signal.SIGPROF, -signal.SIGXCPU):
                reason = "CPU_CAP"
            elif code == -signal.SIGKILL and self.peak >= .90 * LIMIT:
                reason = "MEMORY_CAP"
            else:
                raise RuntimeError(f"Unexpected worker exit {code}, see {self.log}")
        measured = dict(cpu_seconds=round(cpu, 6), cpu_budget=self.budget,
                        awake_seconds=round(awake() - self.started, 6), peak_rss_bytes=self.peak,
                        max_sampled_threads=self.threads, returncode=code, reaped=True)
        return self.grade(progress) | measured | dict(tag=self.tag, rung=self.rung, status=reason,
                                                      request=pin(self.request), log=pin(self.log))

    def grade(self, progress):
        from wd1806_data import replay

        if "solution" not in progress:
            return progress
        data = read(self.request)
        packet = data["packet"]
        key = [list(range(packet["n"])) for _ in range(packet["a"])]
        for row, pull in [*packet["moves"], *progress["solution"]]:
            key[row] = pull
        checked = replay(packet, dict(q=data["q"], plaintext=packet["crib"], T=key), 6)
        stage = read(OUT / "STAGE0.json")
        source = self.tag.removesuffix("-shuffle")
        path = WORK / f"{source}.key.json" if source.startswith("fresh-") else ROOT / stage["cases"][source]["key"]["path"]
        planted = read(path)["T"]
        changed = [row for row, pull in progress["solution"] if pull != planted[row]]
        return progress | dict(replay=checked, changed_withheld_rows=changed,
                               equivalent_alternative=bool(changed))


def run_panel(number, schedule, deadline, attempt=1):
    directory = WORK / f"stage{number}-{attempt}"
    directory.mkdir()
    jobs = []
    trials = []
    pending = iter(schedule)
    try:
        while True:
            for job in jobs[:]:
                row = job.poll(deadline)
                if row is not None:
                    jobs.remove(job)
                    trials.append(row)
                    print(row["tag"], row["status"], row["cpu_seconds"], row.get("max_settled"), flush=True)
                    write(directory / "progress.json", trials)
            while len(jobs) < 2 and awake() < deadline:
                entry = next(pending, None)
                if entry is None:
                    break
                jobs.append(Worker(directory, *entry, CAPS[number]))
            if not jobs:
                break
            time.sleep(.5)
    finally:
        for job in jobs:
            if not job.done:
                job.process.kill()
                _, status, _ = os.wait4(job.process.pid, 0)
                job.process.returncode = os.waitstatus_to_exitcode(status)
    return sorted(trials, key=lambda row: [tag for tag, _ in schedule].index(row["tag"]))


def panel(number, attempt):
    if number == 1 and attempt == 2:
        deadline = read(OUT / "STAGE1_START.json")["deadline_awake"]
    else:
        deadline = stage_begin(number, 3600 if number == 1 else 12600)
    if number == 1:
        from p61851_checks import finite_checks

        guard = build_guard()
        toys = finite_checks()
        schedule = [(tag, "4") for tag in TAGS] + [(tag, "all") for tag in CONTROLS]
    else:
        protocol_path = OUT / "PROTOCOL.json"
        frozen = read(protocol_path)
        relative = str(protocol_path.relative_to(ROOT))
        pushed = subprocess.check_output(["git", "show", f"origin/main:{relative}"])
        assert pushed == protocol_path.read_bytes(), "Protocol must be pushed before the pilot"
        if number > 2:
            assert read(OUT / f"STAGE{number-1}.json")["status"] == "PASS"
        if number == 4:
            assert read(OUT / "STAGE4_START.json")["remaining_awake_seconds"] >= 3000
        for file in (*frozen["code"], *frozen["input_requests"], frozen["guard"]["launcher"],
                     frozen["guard"]["library"], frozen["preflight"], frozen["validation"]):
            verify(file)
        if number == 2:
            schedule = [(tag, "8") for tag in (*TAGS, CONTROLS[0])]
        elif number == 3:
            schedule = [(tag, "all") for tag in (*TAGS, *CONTROLS)]
        else:
            schedule = [(tag, "all") for tag in ("fresh-en", "fresh-fi")]
    trials = run_panel(number, schedule, deadline, attempt)
    plants = [row for row in trials if row["tag"] not in CONTROLS]
    controls = [row for row in trials if row["tag"] in CONTROLS]
    exact = sum(row["status"] == "SOLVED" and "replay" in row for row in plants)
    accepted_control = {"KEYLESS"} if number == 3 else {"KEYLESS", "CPU_CAP", "MEMORY_CAP"}
    auxiliary = dict(guard=guard, toys=toys, attempt=attempt) if number == 1 else {}
    passed = (len(trials) == len(schedule) and exact >= {1: 4, 2: 3, 3: 3, 4: 2}[number]
              and all(row["status"] in accepted_control and "solution" not in row for row in controls))
    checkpoint(f"STAGE{number}" if attempt == 1 else f"STAGE{number}_FIX",
               status="PASS" if passed else "FAIL", exact=exact, trials=trials, **auxiliary)


def freeze(attempt):
    validation = read(OUT / ("STAGE1.json" if attempt == 1 else "STAGE1_FIX.json"))
    assert validation["status"] == "PASS"
    stage = read(OUT / "STAGE0.json")
    archive_requests = [spec for case in stage["cases"].values() for spec in case["archive_requests"].values()]
    archive_requests += [case["archive_request"] for case in stage["shuffles"].values()]
    code = ["p61851_run.py", "p61851_solver.py", "p61851_checks.py", "ld1828_solver.py", "wd1806_oracle.py",
            "wd1806_data.py", "ft1578_runtime.py", "sh1723_footprint.c"]
    protocol = dict(
        step=1851, scope="Opened synthetic 83-card W6 with 1027 known letters, reset and read sites supplied",
        order="Order withheld rows by first observable update at (position, message index). At each depth examine each message through the read at its own next unopened update.",
        branching="Depth-first with CaDiCaL projecting necessary constraints under ancestor row literals. Extract only the current row. Replay newly available prefix cells exactly before recursing. Learn projected failed-glyph route clauses, then block exhausted row assignments under fixed ancestors.",
        pruning="1828 held-frame projection, fixed-arc closure, exact one- and two-action paths, touch clauses and exact three-action paths. Longer routes are checked by physical prefix replay.",
        caps_cpu_s=CAPS, hard_awake_seconds=12600, max_workers=2, max_footprint_bytes=LIMIT,
        shuffled_input="Stage 1 and 3 both archived floor shuffles. Stage 2 the archived English shuffle with its matching plant's eight rows withheld.",
        gates="Four control keys in Stage 1 and both top controls keyless or capped. At least three exact Stage 2 plant replays and empty matched control. At least three exact Stage 3 plant replays and both controls proved keyless. Stage 4 requires Stage 3 and 50 awake minutes remaining.",
        code=[pin(ROOT / "scripts" / name) for name in code], input_requests=archive_requests,
        guard=validation["guard"], python=sys.version.split()[0], pysat=version("python-sat"),
        preflight=pin(OUT / "STAGE0.json"),
        validation=pin(OUT / ("STAGE1.json" if attempt == 1 else "STAGE1_FIX.json")),
    )
    smoke = subprocess.run([str(WORK / "footprint"), str(LIMIT), "1800", sys.executable, "-B",
                            __file__, "smoke"], capture_output=True, check=True, timeout=30)
    assert smoke.stdout.decode().strip() == f"FOOTPRINT_ACTIVE {LIMIT}"
    protocol["guard"]["upper_cpu_cap_smoke"] = 1800
    write(OUT / "PROTOCOL.json", protocol)
    shutil.copyfile(OUT / "PROTOCOL.json", WORK / "PROTOCOL.json")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action")
    parser.add_argument("args", nargs="*")
    options = parser.parse_args()
    action = options.action
    if action == "smoke":
        confirm_footprint()
        return
    environment(WORK / "tmp")
    if action == "worker":
        worker(*(ROOT / name for name in options.args))
    elif action == "0":
        stage0()
    elif action == "freeze":
        freeze(int(options.args[0]) if options.args else 1)
    else:
        panel(int(action), int(options.args[0]) if options.args else 1)


if __name__ == "__main__":
    main()
