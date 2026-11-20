"""Resume a bounded 31-card puzzle search made of disjoint initial-deck branches."""
from contextlib import contextmanager
import fcntl
from hashlib import sha256
from itertools import zip_longest
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

import es1487_engine as engine
import es1487_watch as watch
from lj1499_watch import Child
from cl1466_engine import load_case
from ds1484_packets import replay
from es1487_deck31 import intake
from es1487_run import CAP_TEXT, PANEL, THRESHOLDS
from lr1434_score import Model, select
from sc1409_replay_io import pin, read, verify, write
from sc1409_replay_sat import awake

HERE = Path("scripts/es1487_long.py")
OUT, WORK, PYTHON = watch.OUT, watch.WORK, watch.PYTHON
PLAN = OUT / "LONGJOB_PLAN.json"
TEST = WORK / "longjob_parallel_test"
CASE_SECONDS = 8 * 3600
JOB_HOURS = 44
FROZEN_REVISION = "55efd8e7d4912ca5e206c4b9dcfea747519592e5"


def prepare():
    pilot = read(OUT / "DECK31.json")
    assert pilot["long_job_eligible"] and not PLAN.exists()
    previous = read(OUT / "DECK31_INPUTS.json")
    entries, root_timing = intake(tuple(label for label in PANEL if label not in previous["cases"]))
    entries.update(previous["cases"])
    partitions = {}
    for label, entry in entries.items():
        case = load_case(verify(entry["clause"])["path"])
        root = read(verify(entry["root"])["path"])
        masks = root["root_domains"][case.n*case.a:case.n*(case.a+1)]
        slot = max(range(case.n), key=lambda i: masks[i].bit_count())
        glyphs = [i for i in range(case.n) if masks[slot] >> i & 1]
        assert len(glyphs) >= 18, (label, slot, len(glyphs))
        # Reserve one minute per case for watchdog polling and process reaping.
        cap = (CASE_SECONDS - 60) // len(glyphs)
        partitions[label] = [dict(id=f"{label}_{glyph:02d}", label=label, slot=slot,
                                  glyph=glyph, seconds=cap) for glyph in glyphs]
    tasks = [task for group in zip_longest(*(partitions[label] for label in PANEL))
             for task in group if task is not None]
    watch.checkpoint("LONGJOB_PLAN", status="FROZEN", arm=pilot["arm"], cases=entries, tasks=tasks,
                     pilot=pin(OUT / "DECK31.json"), case_seconds=CASE_SECONDS, max_hours=JOB_HOURS,
                     workers=2, text_cap_per_branch=CAP_TEXT, C1=pin(THRESHOLDS), root_timing=root_timing,
                     partition="One branch for each allowed glyph at the widest initial-deck slot. Branches are disjoint and cover the root domain.",
                     final_pool="Apply C1 to the first 400 unique legal texts in fixed branch/attempt/encounter order.",
                     source_pins=[pin(HERE), pin(Path("scripts/es1487_engine.py")), pin(Path("scripts/es1487_watch.py"))])


def solve_shard(packet, root, target, deadline, invoked, arm, slot, glyph):
    original = engine.build

    def forced(solver, case, root, arm):
        model = original(solver, case, root, arm)
        with model.formula.section("initial_deck_branch"):
            model.formula.add(model.names.forward[int(slot)][int(glyph)])
        return model

    engine.build = forced
    started = awake()
    engine.solve(load_case(packet), read(root), Path(target), float(deadline), CAP_TEXT, started, float(invoked), arm)


def output(work, name):
    return work / "outputs" / f"{name}.json"


def records(work, attempt):
    path = output(work, attempt["job"])
    if not path.is_file():
        return []
    result = read(path)
    assert result["replay_rejections"] == 0
    startup = result.get("solver_startup_seconds", 0)
    return [row for row in result["certificates"] if row["seconds"] + startup <= attempt["seconds"]
            and row["peak_rss_bytes"] < 4 * watch.GIB]


def compare(packet, answer, known):
    return sum(a == b for a, b in zip(replay(packet, answer), known, strict=True)) if known else None


class Search:
    def __init__(self, plan, work, workers, remaining):
        self.plan, self.work, self.workers = plan, work, workers
        self.remaining = remaining
        self.tasks = {task["id"]: task for task in plan["tasks"]}
        self.progress = work / "PROGRESS.json"
        self.live = {}
        self.stopping = False
        self.last = 0
        self.saved = read(self.progress) if self.progress.is_file() else {
            "protocol_sha256": plan["protocol_sha256"], "active": {}, "units": {}, "finished": False,
        }
        assert self.saved["protocol_sha256"] == plan["protocol_sha256"]

    def request_stop(self, signum, frame):
        # Finish registering or reaping a child before unwinding the loop.
        self.stopping = True

    def checkpoint(self):
        self.last = awake()
        units = self.saved["units"]
        active = self.saved["active"]
        self.saved["remaining_branches"] = {
            label: sum(task["label"] == label and not units.get(task["id"], {}).get("done")
                       for task in self.tasks.values()) for label in self.plan["cases"]
        }
        self.saved["case_awake_seconds"] = {
            label: sum(row["charged"] for ident, row in units.items() if self.tasks[ident]["label"] == label)
            for label in self.plan["cases"]
        }
        self.saved["certificates_observed"] = {
            label: sum(row["certificates"] for ident, row in units.items() if self.tasks[ident]["label"] == label)
            for label in self.plan["cases"]
        }
        self.saved["best_certified_characters"] = {
            label: max((row["best"] for ident, row in units.items() if self.tasks[ident]["label"] == label
                        and row["best"] is not None), default=None) for label in self.plan["cases"]
        }
        for row in active.values():
            row["elapsed_at_checkpoint"] = min(row["seconds"], max(0., self.last - row["started"]))
        self.saved["checkpoint_utc"] = watch.utc()
        write(self.progress, self.saved)

    def branch(self, ident):
        return self.saved["units"].setdefault(ident, {
            "charged": 0., "attempts": [], "done": False, "certificates": 0, "best": None,
        })

    def finish(self, ident, timing=None, interrupted=False, charge=None):
        attempt = self.saved["active"].pop(ident)
        row = self.branch(ident)
        if timing:
            assert timing["reaped"]
            spent = timing["awake_seconds"]
            status = timing["watchdog"] or "reaped"
        else:
            spent = charge
            status = "interrupted_reaped" if interrupted else "interrupted_before_timing"
        attempt.update(charged=spent, status=status)
        row["charged"] += spent
        row["attempts"].append(attempt)
        row["done"] = bool(timing) or self.tasks[ident]["seconds"] - row["charged"] < 1
        label = self.tasks[ident]["label"]
        entry = self.plan["cases"][label]
        selected = records(self.work, attempt)
        row["certificates"] += len(selected)
        if selected and entry["answer"]:
            packet = load_case(entry["clause"]["path"]).packet()
            known = replay(packet, read(verify(entry["answer"])["path"]))
            best = max(compare(packet, item["witness"], known) for item in selected)
            row["best"] = max(row["best"] or 0, best)
        self.checkpoint()

    def recover(self):
        now = awake()
        for ident, attempt in list(self.saved["active"].items()):
            timing = output(self.work, attempt["job"] + ".timing")
            if timing.is_file():
                self.finish(ident, timing=read(timing))
            else:
                # A crash can leave the elapsed tail unrecorded. Charge it
                # conservatively, including the whole branch after a reboot.
                elapsed = now - attempt["started"]
                charged = min(attempt["seconds"], elapsed) if elapsed >= 0 else attempt["seconds"]
                self.finish(ident, charge=max(charged, attempt.get("elapsed_at_checkpoint", 0)))

    def launch(self, ident):
        task = self.tasks[ident]
        row = self.branch(ident)
        budget = task["seconds"] - row["charged"]
        if budget < 1:
            row["done"] = True
            self.checkpoint()
            return
        name = f"long_{ident}_{len(row['attempts']):02d}"
        entry = self.plan["cases"][task["label"]]
        self.saved["active"][ident] = dict(job=name, started=awake(), seconds=budget)
        self.checkpoint()
        job = watch.Job(name, budget, lambda begun: [PYTHON, "-B", HERE, "--solve-shard",
                       entry["clause"]["path"], entry["root"]["path"], output(self.work, name),
                       begun + budget - .8, begun, self.plan["arm"], task["slot"], task["glyph"]])
        self.live[ident] = Child(job, self.work, self.remaining)

    def run(self):
        if self.saved["finished"]:
            assert (self.work / "RESULT.json").is_file()
            return 0
        self.recover()
        pending = iter(ident for ident in self.tasks if not self.saved["units"].get(ident, {}).get("done"))
        try:
            while not self.stopping:
                while not self.stopping and len(self.live) < self.workers:
                    ident = next(pending, None)
                    if ident is None:
                        break
                    self.launch(ident)
                if not self.live:
                    break
                for ident, child in list(self.live.items()):
                    timing = child.poll()
                    if timing:
                        del self.live[ident]
                        self.finish(ident, timing=timing)
                if awake() - self.last >= 20:
                    self.checkpoint()
                if self.live:
                    time.sleep(.2)
        finally:
            for ident, child in list(self.live.items()):
                child.stop()
                self.finish(ident, interrupted=True, charge=awake() - child.began)
                del self.live[ident]
        if self.stopping:
            return 75
        self.finalize()
        return 0

    def finalize(self):
        assert not self.saved["active"] and all(row["done"] for row in self.saved["units"].values())
        cases = {}
        for label, entry in self.plan["cases"].items():
            case = load_case(entry["clause"]["path"])
            packet = case.packet()
            truth = read(verify(entry["answer"])["path"]) if entry["answer"] else None
            known = replay(packet, truth) if truth else None
            pool = {}
            all_distinct = set()
            for ident, task in self.tasks.items():
                if task["label"] != label:
                    continue
                for attempt in self.branch(ident)["attempts"]:
                    for record in records(self.work, attempt):
                        digest = record["text_sha256"]
                        all_distinct.add(digest)
                        if len(pool) < CAP_TEXT:
                            pool.setdefault(digest, record)
            candidates = list(pool.values())
            for record in candidates:
                replay(packet, record["witness"])
            indices, scores = select(Model(case), candidates, read(THRESHOLDS)["scoring_rule"]["thresholds"])
            index = indices["C1"]
            chosen = None if index is None else dict(scores[index],
                correct=compare(packet, candidates[index]["witness"], known), exact_messages=9)
            cases[label] = dict(certificates=len(all_distinct), scored=len(candidates), C1=chosen,
                                readable=sum(row["old4"] >= -2.46 for row in scores),
                                best_certified_characters=self.saved["best_certified_characters"][label])
        assert all(item <= self.plan["case_seconds"] for item in self.saved["case_awake_seconds"].values())
        write(self.work / "RESULT.json", dict(cases=cases, case_awake_seconds=self.saved["case_awake_seconds"],
                   protocol_sha256=self.plan["protocol_sha256"], workers=self.workers, finished=True))
        self.saved["finished"] = True
        self.checkpoint()


@contextmanager
def lock(path):
    with path.open("a") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def verify_sources(plan):
    for item in plan["source_pins"] + [plan["C1"]]:
        if item["path"] == str(HERE) and pin(HERE)["sha256"] != item["sha256"]:
            # The plan pins the pre-repair runner. Verify those historical
            # bytes without rewriting the plan or its checkpoint digest.
            frozen = subprocess.check_output(
                ["git", "show", f"{FROZEN_REVISION}:{HERE}"], timeout=25
            )
            assert len(frozen) == item["bytes"] and sha256(frozen).hexdigest() == item["sha256"]
        else:
            verify(item)


def remaining_clock(job_name, state_path):
    began = awake()
    if not job_name:
        return lambda: JOB_HOURS * 3600 - (awake() - began)
    current = read(state_path)
    assert current["name"] == job_name and Path(current["clone"]).resolve() == Path.cwd()
    deadline = min(current["deadline"], current["accepted"] + JOB_HOURS * 3600)
    # The launcher enforces an absolute wall deadline across all restarts.
    # Also keep a local awake ceiling if the system's wall clock moves back.
    local_cap = min(JOB_HOURS * 3600, deadline - time.time())
    return lambda: min(local_cap - (awake() - began), deadline - time.time())


def runtime(test=False):
    plan = read(PLAN)
    plan["protocol_sha256"] = pin(PLAN)["sha256"]
    verify_sources(plan)
    home = TEST if test else WORK
    if test:
        plan["cases"] = {"en1": plan["cases"]["en1"]}
        branches = [task for task in plan["tasks"] if task["label"] == "en1"]
        planted = read(verify(plan["cases"]["en1"]["answer"])["path"])
        correct = next(task for task in branches if task["glyph"] == planted["q"][task["slot"]])
        other = next(task for task in branches if task != correct)
        plan["tasks"] = [dict(task, seconds=cap) for task, cap in zip(
            (other, correct), (55, 125), strict=True)]
        plan["case_seconds"] = 185
        plan["protocol_sha256"] += ":test"
    for entry in plan["cases"].values():
        verify(entry["clause"])
        verify(entry["root"])
    workers = int(os.environ.get("LONGJOB_WORKERS", "2"))
    assert 1 <= workers <= 2
    watch.WORK = home
    watch.setup()
    remaining = remaining_clock(os.environ.get("LONGJOB_NAME"), Path.home() / "eyeloop/longjob/current.json")
    with lock(home / "runner.lock"):
        runner = Search(plan, home, workers, remaining)
        for sig in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
            signal.signal(sig, runner.request_stop)
        return runner.run()


def test_resume():
    assert not (TEST / "PROGRESS.json").exists()
    TEST.mkdir(exist_ok=True)
    path = TEST / "PROGRESS.json"
    args = [str(PYTHON), "-B", str(HERE), "--test-driver"]
    environment = dict(os.environ, LONGJOB_WORKERS="2")
    began = awake()
    peak_active = 0
    with (TEST / "driver.log").open("w") as stream:
        process = subprocess.Popen(args, stdout=stream, stderr=subprocess.STDOUT, env=environment)
        try:
            while awake() - began < 185:
                assert process.poll() is None
                if path.is_file():
                    state = read(path)
                    done = {name: row for name, row in state["units"].items() if row["done"]}
                    active = state["active"]
                    peak_active = max(peak_active, len(active))
                    if len(done) == len(active) == 1 and awake() - next(iter(active.values()))["started"] >= 55:
                        process.send_signal(signal.SIGTERM)
                        assert process.wait(timeout=25) == 75
                        break
                time.sleep(.5)
            else:
                raise RuntimeError("Timed out waiting for a finished and an active branch")
        finally:
            if process.poll() is None:
                process.terminate()
                process.wait(timeout=25)
        interrupted = read(path)
        assert not interrupted["active"]
        completed, = done
        pending, = active
        assert interrupted["units"][completed] == done[completed]
        assert interrupted["units"][pending]["attempts"][-1]["status"] == "interrupted_reaped"
        completing = subprocess.run(args, stdout=stream, stderr=subprocess.STDOUT, env=environment, timeout=150)
        assert completing.returncode == 0
    after = read(path)
    assert after["finished"] and after["units"][completed] == done[completed]
    attempts = after["units"][pending]["attempts"]
    assert len(attempts) == 2 and attempts[0]["job"] != attempts[1]["job"]
    assert sum(row["charged"] for row in attempts) <= 125.5
    assert peak_active == 2
    watch.checkpoint("LONGJOB_RESUME_TEST", status="PASS", completed_before_signal=completed,
                     interrupted_branch=pending, finished_branch_repeated=False, peak_active=peak_active,
                     interruption=interrupted["units"][pending]["attempts"][0],
                     resumed_attempt=attempts[-1], total_awake_seconds=awake() - began,
                     final_progress=pin(path), final_result=pin(TEST / "RESULT.json"))


if __name__ == "__main__":
    command, *arguments = sys.argv[1:]
    if command == "--solve-shard":
        solve_shard(*arguments)
    elif command in {"--resume", "--test-driver"}:
        sys.exit(runtime(command == "--test-driver"))
    else:
        watch.setup()
        watch.initialize_clock()
        {"prepare": prepare, "test": test_resume}[command]()
