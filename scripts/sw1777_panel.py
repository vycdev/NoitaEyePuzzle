"""Run the committed W4 practice packets in two workers, sealing each outcome."""
from collections import deque
import os
from pathlib import Path
from time import sleep

from fp1737_checks import pre_read
from hw1772_run import TERMINAL
from ji1728_run import choose, proposal_row
from s83_1739_calibrate import check_work
from se1731_panel import checked, confirm_pushed, git, publish
from sw1777_integrity import INPUTS, OUT, PROTOCOL, RESERVE, WORK, awake, begin, checkpoint
from sw1777_integrity import good_worker, inherited, packet_paths, pin, read, remaining, setup, write


def result_path(tag):
    return OUT / f"DECISION_{tag}.json"


def until_closeout():
    return remaining() > RESERVE


class Packet:
    def __init__(self, tag, protocol, inputs):
        self.tag = tag
        self.entry = inputs[tag]
        self.packet, self.prefix, self.root = packet_paths(self.entry)
        self.shuffle = tag.endswith("-shuffle")
        self.source = tag.removesuffix("-shuffle")
        if self.shuffle:
            assert self.entry["proposal_signature"] == inputs[self.source]["proposal_signature"]
        self.starts = protocol["start_order"]
        self.phases = protocol["phases"]
        self.budget = protocol["reader_cpu"]
        self.schedule = read(inherited.frozen.SCHEDULE)["starts"]
        self.state_path = self.file("state.json")
        self.state = read(self.state_path) or dict(starts={}, selection=None, trials=[], finish=None)
        self.job = None

    def file(self, suffix):
        return WORK / "solve" / f"{self.tag}.{suffix}"

    def save(self):
        write(self.state_path, self.state)

    def start_proposal(self, index):
        output = self.file(f"start{index:02d}.json")
        for stale in (output, output.with_suffix(".npz"), output.with_suffix(".trace.json")):
            stale.unlink(missing_ok=True)
        base = ()
        if index == 18:
            row = self.state["starts"]["17"]
            base = checked(row["proposal"]), checked(row["soft"])
        args = ("B", self.prefix, self.root, output, index, *base)
        self.job = inherited.Worker(output.stem, "proposal", None, args), index, output

    def collect_proposal(self, index, output, timing):
        row = proposal_row(self.prefix, output, index, timing)
        if output.with_suffix(".trace.json").exists():
            row["trace"] = pin(output.with_suffix(".trace.json"))
        check_work(row, self.schedule)
        self.state["starts"][str(index)] = row
        self.save()
        print(self.tag, "start", index, "hits", row["hits"], "CPU", timing["cpu_seconds"], flush=True)

    def select(self):
        if self.shuffle:
            row = read(result_path(self.source))
            assert row and confirm_pushed(result_path(self.source))
            assert self.entry["proposal_signature"] == row["proposal_signature"]
            selection = row["selection"]
        else:
            selection = choose(self.state["starts"].values())
        checked(selection["proposal"])
        checked(selection["soft"])
        self.state["selection"] = selection
        self.save()

    @property
    def read_cpu(self):
        return sum(trial["timing"]["cpu_seconds"] for trial in self.state["trials"])

    def start_reader(self):
        trials = self.state["trials"]
        phase, cap = self.phases[len(trials)]
        cap = min(cap, self.budget - self.read_cpu)
        if cap <= .05:
            self.finish("TIME_CAP")
            return
        selection = self.state["selection"]
        proposal = next((row["reranked"] for row in reversed(trials) if "reranked" in row),
                        selection["proposal"])
        output = self.file(phase + ".json")
        for stale in (output, output.with_suffix(".proposal.json")):
            stale.unlink(missing_ok=True)
        horizon = awake() + min(2 * cap, remaining() - RESERVE)
        args = ("B", self.packet, self.root, checked(proposal), checked(selection["soft"]),
                output, horizon, os.getpid())
        self.job = inherited.Worker(output.stem, phase, cap, args), phase, output

    def finish(self, status, key=None):
        from sc1409_replay_io import text_hash
        from w83_1758_common import replay

        witness, physical = None, None
        if key:
            physical = replay(read(self.packet), key, 4) | {"text_sha256": text_hash(key["plaintext"])}
            path = self.file("witness.json")
            write(path, key)
            witness = pin(path)
        self.state["finish"] = dict(status=status, witness=witness, replay=physical)
        self.save()

    def collect_reader(self, phase, output, timing):
        raw = read(output) or {}
        status = raw.get("status")
        if timing["status"] != "FINISHED" and status not in TERMINAL:
            status = timing["status"]
        if not status or status == "ERROR":
            raise RuntimeError(f"Missing reader status for {self.tag} {phase}: {timing['log']['path']}")
        trial = dict(phase=phase, status=status, timing=timing,
                     output=pin(output) if output.exists() else None)
        if phase == "v2" and status in {"IMPROVED", "UNCHANGED"}:
            trial["reranked"] = pin(output.with_suffix(".proposal.json"))
        self.state["trials"].append(trial)
        print(self.tag, phase, status, timing["cpu_seconds"], flush=True)
        if status in {"LEGAL_KEY", "REPLAY"}:
            key = raw["key"] if status == "LEGAL_KEY" else raw["certificate"]["witness"]
            self.finish("CERTIFIED", key)
        elif status in TERMINAL:
            self.finish("PROVED_KEYLESS")
        elif phase == "engine":
            self.finish("MEMORY_CAP" if status == "MEMORY_CAP" else "TIME_CAP")
        else:
            self.save()

    def reap(self):
        child, phase, output = self.job
        timing = child.poll()
        if timing is None:
            return
        self.job = None
        good_worker(timing)
        if timing["status"] == "SESSION_LIMIT":
            self.record_interruption(phase, timing)
            raise TimeoutError(f"Awake deadline reached during {self.tag} {phase}")
        if isinstance(phase, int):
            self.collect_proposal(phase, output, timing)
        else:
            self.collect_reader(phase, output, timing)

    def record_interruption(self, phase, timing):
        self.state.setdefault("interruptions", []).append(dict(phase=phase, timing=timing))
        self.save()

    def stop(self):
        if self.job:
            child, phase, _ = self.job
            self.record_interruption(phase, child.poll(True))
            self.job = None

    def advance(self):
        if self.state["finish"]:
            return
        if not self.state["selection"]:
            if not self.shuffle:
                for index in self.starts:
                    if str(index) not in self.state["starts"]:
                        self.start_proposal(index)
                        return
            self.select()
        self.start_reader()

    def seal(self):
        selection = self.state["selection"]
        guess = read(checked(selection["proposal"]))
        reach = pre_read(read(self.packet), guess)
        proposal_cpu = sum(row["timing"]["cpu_seconds"] for row in self.state["starts"].values())
        physical = self.state["finish"]["replay"]
        checkpoint(f"DECISION_{self.tag}", **self.state["finish"], packet_tag=self.tag, shuffle=self.shuffle,
                   packet=self.entry["packet"], proposal_signature=self.entry["proposal_signature"],
                   decision_locked_before_oracle=True, selection=selection,
                   fixed_starts_completed=len(self.starts), reused_from=self.source if self.shuffle else None,
                   pre_read=reach, supplied_replay=guess["prefix_hits"],
                   letters_proposed=physical["letters"] if physical else reach["hidden_positions"],
                   hidden_letters_proposed=physical["letters"] - 840 if physical else reach["hidden_positions"],
                   proposal_cpu_seconds=proposal_cpu, read_cpu_seconds=self.read_cpu,
                   total_worker_cpu_seconds=proposal_cpu + self.read_cpu,
                   full_reader_allowance=self.read_cpu >= self.budget - .05,
                   phased_trials=self.state["trials"], state=pin(self.state_path))
        revision = publish(f"Seal W4 840-letter decision for {self.tag}", [result_path(self.tag)])
        print(self.tag, "pushed", revision[result_path(self.tag).name], flush=True)


def verify_or_push_pending(order):
    decided = {}
    for tag in order:
        path = result_path(tag)
        if not path.exists():
            continue
        try:
            decided[tag] = confirm_pushed(path)
        except Exception:
            if git("diff", "--quiet", "HEAD", "--", path, check=False).returncode == 0 and (
                    git("ls-files", "--", path).stdout):
                git("pull", "--rebase", "origin", "main")
                git("push", "origin", "main")
            else:
                publish(f"Seal W4 840-letter decision for {tag}", [path])
            decided[tag] = confirm_pushed(path)
    return decided


def resume_state(order):
    progress = {}
    for tag in order:
        path = WORK / "solve" / f"{tag}.state.json"
        if path.exists():
            row = read(path)
            progress[tag] = dict(state=pin(path), completed_starts=list(row["starts"]),
                                 completed_phases=[t["phase"] for t in row["trials"]],
                                 interrupted_phases=[r["phase"] for r in row.get("interruptions", [])],
                                 terminal=row["finish"]["status"] if row["finish"] else None)
    return progress


def search():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    protocol, inputs = read(PROTOCOL), read(INPUTS)["inputs"]
    order = protocol["order"]
    if not (OUT / "STAGE1_START.json").exists():
        begin("STAGE1")
    decided = verify_or_push_pending(order)
    waiting = deque(tag for tag in order if tag not in decided)
    active = {}
    try:
        while waiting or active:
            if not until_closeout():
                raise TimeoutError("Reached the awake deadline reserve")
            while waiting and len(active) < protocol["workers"]:
                tag = waiting[0]
                if tag.endswith("-shuffle") and tag.removesuffix("-shuffle") not in decided:
                    break
                waiting.popleft()
                active[tag] = Packet(tag, protocol, inputs)
            if not active:
                raise RuntimeError("Frozen proposal reuse dependency is unavailable")
            for tag, packet in list(active.items()):
                if packet.job:
                    packet.reap()
                if packet.state["finish"]:
                    packet.seal()
                    decided[tag] = confirm_pushed(result_path(tag))
                    del active[tag]
            if until_closeout():
                for packet in active.values():
                    if not packet.job:
                        packet.advance()
            if active:
                sleep(.5)
    except BaseException as error:
        for packet in active.values():
            packet.stop()
        checkpoint("STAGE1", status="TIME_LIMIT" if isinstance(error, TimeoutError) else "INCOMPLETE",
                   reason=repr(error), decisions_pushed=decided, exact_local_progress=resume_state(order),
                   waiting=[tag for tag in order if tag not in decided],
                   resume_command="python -B scripts/sw1777_panel.py", answers_parsed=0)
        raise
    checkpoint("STAGE1", status="COMPLETE", decisions_pushed=decided, answers_parsed=0)
    publish("Record all six pushed W4 840-letter decisions", [OUT / "STAGE1.json"])


if __name__ == "__main__":
    setup()
    search()
