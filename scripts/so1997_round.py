"""Checkpoint a doubling-budget round-robin over synthetic space sites."""

from argparse import ArgumentParser
from collections import deque
import os
import signal
import subprocess
import sys
from time import sleep

from so1997_run import (
    BINARY, OPTIONS, OUT, ROOT, ROUND_CAP, ROUND_FIRST_CPU, TOYS, WORK, agreement, awake,
    begin, check_witness, checkpoint, environment, execute, explicit_clues, frozen,
    interruptible, launch, paths_for, pin, read, save_case, stop_child, verify, with_site, write,
)


class Rotation:
    def __init__(self, label, group, root, sites, option, *, toy=False):
        self.group = group
        self.label = label
        self.root = root
        self.case = read(ROOT / verify(root)["path"])
        self.option = option
        self.toy = toy
        self.state_path = paths_for(group, label)["input"].with_name("checkpoint.json")
        config = dict(input=root, candidates=sites, option=option, toy=toy)
        self.state = read(self.state_path)
        if self.state is None:
            self.state = dict(config=config, active=sites, cursor=0, next_sites=[], round=0,
                              pending=None, slices=[], spent_cpu=0.0, winner=None, stop=None)
        if self.state["config"] != config:
            raise ValueError(f"Checkpoint configuration changed for {label}")
        if self.state["pending"]:
            # Debit the in-flight allowance at resume and try the same site again.
            interrupted = self.state["pending"]
            self.state["spent_cpu"] += interrupted["cap"]
            self.state["slices"].append(interrupted | {"status": "INTERRUPTED"})
            self.state["pending"] = None
        self.save()

    def save(self):
        write(self.state_path, self.state)

    def start(self, end):
        state = self.state
        if state["stop"]:
            return None
        if state["cursor"] == len(state["active"]):
            state["active"] = state["next_sites"]
            state["next_sites"] = []
            state["round"] += 1
            state["cursor"] = 0
        if not state["active"]:
            state["stop"] = "EXHAUSTED"
        else:
            available = ROUND_CAP - state["spent_cpu"] - 0.25
            if available <= 0:
                state["stop"] = "CPU"
            elif awake() >= end:
                state["stop"] = "AWAKE"
            else:
                site = state["active"][state["cursor"]]
                unit = ROUND_FIRST_CPU << state["round"]
                cap = min(unit, available) if not self.toy else min(30, available)
                ordinal = len(state["slices"])
                paths = paths_for(self.group, f"{self.label}/slices/{ordinal:04d}")
                save_case(paths, with_site(self.case, site))
                state["pending"] = dict(site=site, round=state["round"], cap=cap)
                self.save()
                child = launch(BINARY, paths, cap, end, OPTIONS[self.option], 1,
                               node_cap=unit if self.toy else None)
                return child, paths
        self.save()
        return None

    def finish(self, paths):
        state = self.state
        status = read(paths["receipt"])
        row = state["pending"] | {
            field: status[field] for field in ("status", "cap_reason", "nodes", "mechanical_keys",
                                              "cpu_seconds", "exhausted")
        }
        row["keys"] = pin(paths["keys"])
        state["spent_cpu"] += status["cpu_seconds"]
        state["slices"].append(row)
        state["pending"] = None
        state["cursor"] += 1
        if status["mechanical_keys"]:
            key = read(paths["keys"])
            case = read(paths["input"])
            check_witness(case, key, set())
            state["winner"] = dict(key=row["keys"], site=row["site"],
                                   messages_reencrypted=len(case["ciphertext"]))
            state["stop"] = "KEY"
        elif not status["exhausted"]:
            if status["cap_reason"] == "AWAKE":
                state["stop"] = "AWAKE"
            else:
                state["next_sites"].append(row["site"])
        self.save()

    def result(self, answer_pin=None):
        state = self.state
        winner = state["winner"]
        exact = None
        if winner and answer_pin:
            answer = read(ROOT / verify(answer_pin)["path"])
            key = read(ROOT / verify(winner["key"])["path"])
            exact = agreement(explicit_clues(self.case), key, answer)[0]
        return dict(stop=state["stop"], slices=len(state["slices"]), rounds=state["round"] + 1,
                    cpu_seconds=state["spent_cpu"], candidates=len(state["config"]["candidates"]),
                    winner=winner, exact_characters=exact, read=exact == 1027,
                    checkpoint=pin(self.state_path))


def run(rotations, end, kill_at_capped_slice=False):
    pending, running = deque(rotations), {}
    try:
        while pending or running:
            while pending and len(running) < 2:
                rotation = pending.popleft()
                job = rotation.start(end)
                if job:
                    child, paths = job
                    running[child] = (rotation, paths)
            for child, (rotation, paths) in list(running.items()):
                code = child.poll()
                if code is None:
                    if awake() >= end + 5:
                        raise TimeoutError(f"Round-robin awake deadline for {rotation.label}")
                    continue
                del running[child]
                if code:
                    raise RuntimeError(paths["errors"].read_text())
                rotation.finish(paths)
                if kill_at_capped_slice and rotation.state["slices"][-1]["cap_reason"] == "NODE":
                    # The toy checkpoint and finished child are already durable.
                    assert not running and not rotation.state["pending"]
                    os.kill(os.getpid(), signal.SIGKILL)
                if not rotation.state["stop"]:
                    pending.append(rotation)
            if running:
                sleep(0.02 if kill_at_capped_slice else 0.1)
    finally:
        for child in running:
            stop_child(child)


def toy_setup(end):
    archive = read(TOYS / "TOY_ORACLE.json")["cases"]
    sample = next(r for r in archive if r["role"] == "plant" and r["trial"] == 0
                  and r["mode"] == "space" and r["k"] == 5)
    wire = ROOT / verify(sample["wire"])["path"]
    case = read(wire.with_name("input.json"))
    paths = paths_for("round-toy", "root")
    save_case(paths, case)
    status = execute(BINARY, paths, 30, end, ("root",))
    assert status["status"] == "ROOT_ONLY"
    sites = status["root_space_site_values"]
    assert len(sites) > 1 and case["sites"][-1] == -1
    return pin(paths["input"]), sites


def toy_entry(end, option, group, interrupted):
    root, sites = toy_setup(end)
    rotation = Rotation("toy", group, root, sites, option, toy=True)
    run([rotation], end, kill_at_capped_slice=interrupted)


def toy_resume(end, option):
    def start(group, interrupt=False):
        command = [sys.executable, "-B", __file__, "toy-worker", "--awake-end", str(end),
                   "--option", option, "--group", group]
        if interrupt:
            command.append("--interrupt")
        return subprocess.run(command, timeout=min(100, end - awake())).returncode

    assert start("toy-uninterrupted") == 0
    assert start("toy-resumed", interrupt=True) == -signal.SIGKILL
    interrupted_path = paths_for("toy-resumed", "toy")["input"].with_name("checkpoint.json")
    recovered = read(interrupted_path)
    assert recovered["pending"] is None and recovered["slices"][-1]["cap_reason"] == "NODE"
    killed_path = WORK / "round-toy" / "at-kill.json"
    write(killed_path, recovered)
    assert start("toy-resumed") == 0
    resumed = read(interrupted_path)
    regular_path = paths_for("toy-uninterrupted", "toy")["input"].with_name("checkpoint.json")
    regular = read(regular_path)
    fields = ("site", "round", "status", "cap_reason", "nodes", "mechanical_keys", "exhausted")

    def trace(state):
        return [tuple(row[field] for field in fields) + (row["keys"]["sha256"],)
                for row in state["slices"]]

    assert resumed["stop"] == regular["stop"] == "KEY"
    assert resumed["winner"]["key"]["sha256"] == regular["winner"]["key"]["sha256"]
    assert trace(resumed) == trace(regular)
    checkpoint("ROUND_RESUME_TOY", "PASS", option=option,
               killed_after_slices=len(recovered["slices"]), at_kill=pin(killed_path),
               compared_slices=len(trace(resumed)), resumed=pin(interrupted_path),
               uninterrupted=pin(regular_path), match="slice order, node counts, verdicts and keys")


def main():
    end = begin("STAGE4")
    result = read(OUT / "STAGE3.json")
    assert result["status"] == "PASS" and result["round_gate"]
    assert not (OUT / "STAGE4.json").exists()
    _, commit = frozen()
    picked = result["picked"]
    if not (OUT / "ROUND_RESUME_TOY.json").exists():
        toy_resume(end, picked)
    inputs = read(OUT / "FRESH_INPUTS.json")["metadata"]
    rotations = []
    for label, spec in inputs.items():
        for role in ("root", "unforced_wire"):
            verify(spec[role])
        rotations.append(Rotation(label, "round", spec["unforced_input"], spec["candidates"], picked))
    run(rotations, end)
    checkpoint("ROUND_SEALED", "SEALED",
               cases={rotation.label: pin(rotation.state_path) for rotation in rotations})
    rows = {rotation.label: rotation.result(inputs[rotation.label]["answer"]) for rotation in rotations}
    done = all(r["stop"] != "AWAKE" for r in rows.values())
    passed = sum(r["read"] for r in rows.values())
    checkpoint("STAGE4", ("PASS" if passed >= 3 else "FAIL") if done else "INCOMPLETE",
               picked=picked, reads=passed, plants_run=len(rows), cases=rows, freeze_commit=commit)


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("mode", choices=("run", "toy-worker"))
    parser.add_argument("--awake-end", type=float)
    parser.add_argument("--option", choices=OPTIONS)
    parser.add_argument("--group")
    parser.add_argument("--interrupt", action="store_true")
    args = parser.parse_args()
    interruptible()
    environment(WORK / "tmp")
    if args.mode == "run":
        main()
    else:
        toy_entry(args.awake_end, args.option, args.group, args.interrupt)
