"""Supervise and grade the frozen v4 900-letter synthetic puzzle panel."""

import hashlib
import os
from pathlib import Path
import random
import stat
import subprocess
import sys
import time

from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
from ji1728_precheck import OUT as PRIOR

OUT = ROOT / "results/sealed83_900_1731_20261124"
WORK = ROOT / "generated/sealed83_900_1731"
PROTOCOL = PRIOR / "SEALED_900_PROTOCOL.json"
INPUTS = PRIOR / "SEALED_900_INPUTS.json"
DEFAULT_ORDER = ("en0", "fi-shuffle", "fi0", "en-shuffle", "en1", "fi1")
RESERVE = 900


def remaining():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"] - awake()


def checkpoint(label, **fields):
    start = read(OUT / "START.json")
    row = dict(utc=utc(), awake_seconds=round(awake() - start["start_awake"], 3),
               remaining_awake_seconds=round(remaining(), 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, fields.get("status"), row["remaining_awake_seconds"], flush=True)
    return row


def git(*args, check=True):
    return subprocess.run(["git", "-c", "pack.threads=1", "-c", "gc.auto=0", *args],
                          check=check, capture_output=True, cwd=ROOT, timeout=45)


def confirm_pushed(path, revision="origin/main"):
    relative = path.relative_to(ROOT)
    assert git("show", f"{revision}:{relative}").stdout == path.read_bytes(), relative
    return git("log", "-1", "--format=%H", revision, "--", str(relative)).stdout.decode().strip()


def checked(spec):
    return ROOT / verify(spec)["path"]


def answer_hash(spec):
    """Give only this descriptor read access, and hash bytes with the path relocked."""
    path = ROOT / spec["path"]
    assert stat.S_IMODE(path.stat().st_mode) == 0 and not os.access(path, os.R_OK), path
    path.chmod(stat.S_IRUSR)
    try:
        descriptor = path.open("rb")
    finally:
        path.chmod(0)
    with descriptor as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
        assert digest == spec["sha256"] and os.fstat(stream.fileno()).st_size == spec["bytes"], path
    return spec


def precheck():
    from ds1484_packets import encrypt
    from nj1606_common import LENGTHS, check_packet, grade, mask, replay
    from rr1702_inputs import generate_key
    from sc1409_replay_io import text_hash
    from sh1727_panel import probe

    checkpoint("STAGE0_START", status="RUNNING", free_bytes=free_disk())
    git("fetch", "origin", "main")
    intake = read(INPUTS)
    seal_commit = confirm_pushed(INPUTS)
    assert intake["evaluator_answer_reopens"] == intake["solver_runs"] == 0
    freeze_commit = intake["protocol_commit"]
    assert confirm_pushed(PROTOCOL, freeze_commit) == freeze_commit
    confirm_pushed(PROTOCOL)
    protocol = read(PROTOCOL)
    assert protocol["status"] == "FROZEN_BEFORE_DRAW"
    markdown = checked(protocol["protocol"])
    confirm_pushed(markdown, freeze_commit)
    for spec in protocol["code"]:
        confirm_pushed(checked(spec), freeze_commit)
    for name in ("continuation", "inherited", "memory_correction", "read_compatibility",
                 "opened_feasibility", "original"):
        checked(protocol[name])
    inherited = read(checked(protocol["inherited"]))
    correction = read(checked(protocol["memory_correction"]))
    for spec in (*inherited["code"].values(), *inherited["assets"].values(), *inherited["launcher"],
                 inherited["schedule"], *correction["code"], *correction["assets"]):
        checked(spec)
    assert set(intake["inputs"]) == set(DEFAULT_ORDER)
    assert set(intake["evaluator_commitments"]) == set(DEFAULT_ORDER) - {"en-shuffle", "fi-shuffle"}
    for pair in intake["inputs"].values():
        packet = read(checked(pair["packet"]))
        check_packet(packet, 83)
        assert [sum(x is not None for x in body) for body in packet["crib"]] == protocol["framing"]["supplied_cuts"]
        assert read(checked(pair["root"]))["root_consistent"]
    hashes = {tag: answer_hash(spec) for tag, spec in intake["evaluator_commitments"].items()}

    opened = read(checked(protocol["opened_feasibility"]))["outcomes"]
    opened_inputs = read(PRIOR / "STAGE3_INPUTS.json")["inputs"]
    replays = {}
    for tag in ("en900", "fi900"):
        specs = opened_inputs[tag]
        packet, truth = (read(checked(specs[k])) for k in ("packet", "answer"))
        old = opened[tag]["reading"]
        key = read(checked(old["witness"]))
        replay_row = replay(packet, key, "L1249") | {"text_sha256": text_hash(key["plaintext"])}
        result = grade(packet, truth, key, "L1249")
        assert replay_row == old["replay"] and result["correct"] == 1027 and not result["residuals"]
        replays[tag] = dict(replay=replay_row, correct=result["correct"], residuals=0, witness=old["witness"])

    readers = [83 * x // 27 for x in range(27)]
    rng = random.Random(1731900)
    text = [[rng.randrange(27) for _ in range(length)] for length in LENGTHS]
    key = generate_key(83, readers, 1731083) | {"plaintext": text}
    case = dict(n=83, a=27, sites=readers, names=[], moves=[[0, list(range(83))]],
                ciphertext=encrypt(text, key["q"], key["T"], readers), crib=text)
    fresh = replay(mask(case, protocol["framing"]["supplied_cuts"]), key, "L1249")
    tests = {mib: probe(mib, "footprint-probe", awake() + 30) for mib in (64, 256)}
    checkpoint("STAGE0", status="PASS", free_bytes=free_disk(), protocol=pin(PROTOCOL),
               protocol_commit=freeze_commit, intake=pin(INPUTS), intake_commit=seal_commit,
               code_pins=len(protocol["code"]), verified_input_pairs=len(intake["inputs"]),
               answer_hashes=hashes, evaluator_answer_reopens=0, opened_replays=replays,
               fresh_replay=fresh, fresh_seeds=dict(text=1731900, key=1731083), footprint_controls=tests)


def publish(title, paths):
    git("add", "--", *paths)
    subprocess.run([sys.executable, "-B", "scripts/check_artifact_budget.py"], check=True)
    git("commit", "-m", title)
    for attempt in range(4):
        result = git("push", "origin", "main", check=False)
        print(result.stderr.decode().strip(), flush=True)
        if result.returncode == 0:
            return {path.name: confirm_pushed(path) for path in paths}
        if attempt < 3:
            git("pull", "--rebase", "origin", "main")
    raise RuntimeError("Could not push the decision to origin/main after four attempts")


class Panel:
    def __init__(self):
        import ji1728_revision
        import ji1728_run
        import sh1723_run
        from ji1728_continue import CPU as continuation_cpu
        from ji1728_joint import PROPOSAL_CPU, START_CPU

        self.protocol = read(PROTOCOL)
        self.intake = read(INPUTS)
        self.order = tuple(self.protocol.get("case_order", DEFAULT_ORDER))
        assert len(self.order) == len(self.intake["inputs"]) and set(self.order) == set(self.intake["inputs"])
        self.pairs = {tag: tuple(checked(row[key]) for key in ("packet", "root"))
                      for tag, row in self.intake["inputs"].items()}
        proposer = self.protocol["proposer"]
        assert (START_CPU, continuation_cpu, PROPOSAL_CPU) == tuple(
            proposer[key] for key in ("joint_cpu_seconds_each", "extra_cpu_seconds", "cpu_seconds_total"))
        assert tuple(proposer["legacy_order"]) == ji1728_run.V3_ORDER
        self.starts = (16, 17, 18, *proposer["legacy_order"])
        self.allocations = {16: START_CPU, 17: START_CPU, 18: continuation_cpu}
        self.proposal_budget = PROPOSAL_CPU
        self.reader_budget = sh1723_run.READ_CPU
        reader = self.protocol["reader"]
        assert self.reader_budget == reader["cpu_seconds_total"]
        assert sh1723_run.PHASE_CAPS == tuple(zip(reader["phase_order"], reader["phase_caps_cpu_seconds"], strict=True))
        assert (reader["proposal_workers"], reader["reading_workers"]) == (2, 1)
        self.cutoff = awake() + remaining() - RESERVE
        self.admission_required = self.proposal_budget + self.reader_budget + RESERVE
        self.resolved = {}
        self.states = {}
        self.active = {}
        self.front = 0
        self.frozen = sh1723_run
        self.inherited = ji1728_run
        ji1728_revision.configure()
        self.frozen.SOLVER = WORK / "workers"
        self.frozen.SOLVER.mkdir(exist_ok=True)
        self.frozen.deadline = lambda _: self.cutoff + 300
        self.frozen.wait = self.wait_reader
        command = self.frozen.command

        def launch(phase, cap, *args):
            argv = command(phase, cap, *args)
            if phase == "joint":
                # Use the frozen worker with this study's temporary directory.
                argv[5] = str(Path(__file__).resolve())
            return argv

        self.frozen.command = launch

    def record(self, tag):
        state = self.states[tag]
        write(WORK / f"{tag}.progress.json", state)

    def admit(self, tag):
        left = remaining()
        if left < self.admission_required:
            return False
        self.states[tag] = dict(admitted_utc=utc(), admitted_remaining_awake_seconds=round(left, 3),
                                starts=[], cpu_seconds=0.0, selection=None)
        self.record(tag)
        print(tag, "admitted", round(left, 1), flush=True)
        return True

    def collect(self, tag, finished, output, index):
        state = self.states[tag]
        row = self.inherited.proposal_row(self.pairs[tag][0], output, index, finished)
        trace = output.with_suffix(".trace.json")
        if trace.exists():
            row["trace"] = pin(trace)
        state["starts"].append(row)
        state["cpu_seconds"] += finished["cpu_seconds"]
        self.record(tag)
        print(tag, "start", index, finished["status"], finished["cpu_seconds"], row.get("hits"), flush=True)
        if finished["status"] == "ERROR":
            raise RuntimeError(f"Proposal worker failed: {finished['log']['path']}")
        if finished["status"] == "SESSION_LIMIT":
            return
        if len(state["starts"]) == len(self.starts):
            self.select(tag)

    def select(self, tag):
        state = self.states[tag]
        assert state["cpu_seconds"] <= self.proposal_budget, state["cpu_seconds"]
        selected = self.inherited.choose(state["starts"])
        state["selection"] = selected
        self.record(tag)
        checkpoint(f"PROPOSALS_{tag}", status="SELECTED", **state)

    def pump(self, slots):
        for tag, (worker, output, index) in list(self.active.items()):
            done = worker.poll(awake() >= self.cutoff)
            if done is not None:
                del self.active[tag]
                self.collect(tag, done, output, index)
        if awake() >= self.cutoff:
            return
        for tag in self.order[self.front:self.front + 2]:
            if len(self.active) >= slots:
                break
            if tag in self.active:
                continue
            if tag not in self.states and not self.admit(tag):
                break
            state = self.states[tag]
            if state["selection"] is not None:
                continue
            index = self.starts[len(state["starts"])]
            output = self.frozen.SOLVER / f"{tag}-v4-start{index:02d}.json"
            pair = self.pairs[tag]
            if index < 16:
                cap = self.inherited.legacy_cap(state["cpu_seconds"], index)
                if cap <= 0:
                    self.select(tag)
                    continue
                phase, args = "proposal", (*pair, self.frozen.SCHEDULE, output, index, cap)
            elif index == 18:
                cap = self.allocations[index]
                base = next(row for row in state["starts"] if row["index"] == 17 and "hits" in row)
                phase, args = "continue", (*pair, checked(base["proposal"]), checked(base["soft"]), output)
            else:
                cap = self.allocations[index]
                phase, args = "joint", (*pair, output, index, cap)
            assert not output.exists(), output
            self.active[tag] = (self.frozen.Worker(output.stem, phase, cap, args), output, index)

    def wait_reader(self, worker, deadline):
        try:
            while True:
                result = worker.poll(awake() >= deadline)
                if result is not None:
                    return result
                self.pump(1)
                time.sleep(.5)
        finally:
            if worker.child.returncode is None:
                worker.poll(True)

    def stop_workers(self):
        for tag, (worker, output, index) in list(self.active.items()):
            del self.active[tag]
            timing = worker.poll(True)
            self.collect(tag, timing, output, index)

    def session(self):
        path = OUT / "SESSION.json"
        assert not path.exists()
        checkpoint("SESSION", status="FROZEN_BEFORE_SEARCH", order=self.order,
                   protocol=pin(PROTOCOL), input_commitments=pin(INPUTS),
                   supervisor=pin(Path(__file__).resolve()), proposal_cpu_seconds=self.proposal_budget,
                   reading_cpu_seconds=self.reader_budget, reserve_awake_seconds=RESERVE,
                   admission_awake_seconds=self.admission_required, session=1,
                   evaluator_answer_reopens=0)
        initial = ("START", "STAGE0_START", "STAGE0", "SESSION")
        commit = publish("Freeze the sealed 83-card 900-letter session order",
                         [ROOT / ".gitignore", Path(__file__).resolve(),
                          *(OUT / f"{name}.json" for name in initial)])[path.name]
        self.session_commit = commit
        checkpoint("STAGE1_START", status="RUNNING", session_commit=commit,
                   order=self.order, free_bytes=free_disk())

    def read_panel(self):
        self.session()
        try:
            for self.front, tag in enumerate(self.order):
                while awake() < self.cutoff:
                    state = self.states.get(tag)
                    if state and state["selection"] is not None:
                        break
                    self.pump(2)
                    if tag not in self.states:
                        return self.close_stage("TIME_LIMIT")
                    time.sleep(.5)
                else:
                    return self.close_stage("TIME_LIMIT")
                if awake() + self.reader_budget >= self.cutoff:
                    return self.close_stage("TIME_LIMIT")
                selected = state["selection"]
                print(tag, "reader started", selected["index"], selected["hits"], flush=True)
                result = self.frozen.read_case(tag, 1, self.pairs[tag], selected)
                if result is None:
                    return self.close_stage("TIME_LIMIT")
                assert result["status"] in {"CERTIFIED", "TIME_CAP", "MEMORY_CAP", "PROVED_KEYLESS"}
                decision = OUT / f"DECISION_{tag}.json"
                proposals = OUT / f"PROPOSALS_{tag}.json"
                checkpoint(decision.stem, **result, case=tag, session_commit=self.session_commit,
                           proposal_cpu_seconds=state["cpu_seconds"], selection_index=selected["index"],
                           supplied_replay=selected["hits"], archived_loss=selected["loss"],
                           proposal_summary=pin(proposals), **self.intake["inputs"][tag],
                           evaluator_answer_reopens=0)
                self.resolved[tag] = publish(f"Seal the 900-letter {tag} puzzle decision", [proposals, decision])[decision.name]
            return self.close_stage("SEALED")
        finally:
            self.stop_workers()

    def close_stage(self, status):
        self.stop_workers()
        pending = [tag for tag in self.order if tag not in self.resolved]
        assert (status == "SEALED") == (not pending)
        audit = dict(status=status, decision_commits=self.resolved, pending=pending,
                     session_commit=self.session_commit, evaluator_answer_reopens=0)
        self.frozen.lock_check(self.intake["evaluator_commitments"])
        checkpoint("STAGE1", **audit)
        if pending:
            progress = {tag: pin(WORK / f"{tag}.progress.json") for tag in pending if tag in self.states}
            checkpoint("SESSION1", **audit, order=self.order, progress=progress,
                       input_commitments=pin(INPUTS), protocol=pin(PROTOCOL),
                       remaining_proposal_cpu_seconds={tag: self.proposal_budget - self.states[tag]["cpu_seconds"]
                                                       for tag in progress},
                       phase_checkpoints={tag: pin(self.frozen.SOLVER / f"{tag}.phases.json") for tag in progress
                                          if (self.frozen.SOLVER / f"{tag}.phases.json").exists()},
                       answers_locked=True)
            publish("Checkpoint the sealed 900-letter panel for lane 1 session 2",
                    [OUT / f"{name}.json" for name in ("STAGE1_START", "STAGE1", "SESSION1")])
        return not pending


def main():
    environment(WORK / "tmp")
    interruptible()
    if sys.argv[1] == "precheck":
        try:
            precheck()
        except Exception as error:
            checkpoint("STAGE0", status="FAIL", reason=f"{type(error).__name__}: {error}")
            raise
    elif sys.argv[1] == "joint-worker":
        from ji1728_run import worker_joint

        limit, packet, root, output, index, cap = sys.argv[2:]
        worker_joint(int(limit), *map(Path, (packet, root, output)), int(index), float(cap))
    elif sys.argv[1] == "run":
        assert read(OUT / "STAGE0.json")["status"] == "PASS"
        Panel().read_panel()
    else:
        raise ValueError(sys.argv[1])


if __name__ == "__main__":
    main()
