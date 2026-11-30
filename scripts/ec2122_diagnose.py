"""Run the frozen supplied-size reader and measure the unchanged CNF construction."""

from collections import Counter
from itertools import groupby
import ctypes
import os
import subprocess
import sys
import time
from unittest.mock import patch

import sf2097_search as reader
from cp2106_engine import cpu
from cp2106_model import Formula, trie
from ec2122_common import BUILD, FROZEN, GRADED, LANE1, OUT, ROOT, WORK, awake, begin, check, checkpoint, input_p37, p37, setup
from ft1578_runtime import pin, read, task_info, verify, write
from wp2110_engine import NoSolver
from wp2110_model import CribTransport

DEV = LANE1 / "results/sizefreecrib_2097_20261129"
P31 = LANE1 / "results/cribgate_2100_20261129"


def load(spec, base=ROOT):
    return read(base / verify(spec, base / spec["path"])["path"])


def supply(name, deadline):
    truth = p37()[name]
    directory = WORK / "supply" / name
    with patch.multiple(reader, BUILD=BUILD, time_left=lambda: deadline - awake() + reader.RESERVE):
        result = reader.solve(directory / "slice-000", input_p37(name), truth["true_size"], 1200)
    if result["key_size"] is not None:
        # Copy the phase result into a separate result directory before grading.
        result.update(slice="slice-000", continuous=True)
    else:
        result.update(slice=None, continuous=True)
    write(directory / "summary.json", result)


def pair(commands, deadline):
    children = {}
    try:
        for label, argv in commands.items():
            path = WORK / f"{label}.log"
            with path.open("wb") as log:
                children[label] = subprocess.Popen([sys.executable, "-B", *argv], stdout=log,
                                                   stderr=subprocess.STDOUT)
        while any(child.poll() is None for child in children.values()):
            check(deadline)
            time.sleep(.5)
    finally:
        for child in children.values():
            if child.poll() is None:
                child.terminate()
            try:
                child.wait(timeout=4)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()
    return {label: child.returncode for label, child in children.items()}


class ProfileTransport(CribTransport):
    def __init__(self, case, formula, guard):
        self.phases = Counter()
        self.counts = Counter()
        self.initializing = True
        before = cpu()
        super().__init__(case, formula, guard)
        self.phases["base"] = cpu() - before - sum(self.phases.values())
        self.counts["base"] = self.f.clauses - sum(self.counts.values())
        self.initializing = False

    def measure(self, name, method, *args):
        before, clauses = cpu(), self.f.clauses
        out = method(*args)
        self.phases[name] += cpu() - before
        self.counts[name] += self.f.clauses - clauses
        return out

    def anchor(self, index):
        phase = "crib_anchors" if self.initializing else "refinement_anchors"
        return self.measure(phase, super().anchor, index)

    def short_relations(self):
        return self.measure("suffix_window_relations", super().short_relations)

    def all_different(self):
        return self.measure("all_different", super().all_different)

    def crib_relations(self):
        return self.measure("crib_relations", super().crib_relations)


def profile(name, size, deadline, refinements=()):
    packet = load(input_p37(name))
    path = WORK / "profile.cnf"
    before = cpu()
    try:
        with path.open("w", buffering=1 << 20) as stream:
            formula = Formula(NoSolver(), stream)
            model = ProfileTransport(dict(packet, width=size), formula, lambda: check_time(deadline))
            for index in refinements:
                model.refine(index)
            formula.finish()
        return dict(sheet=name, size=size, shape=model.shape(), cnf_bytes=path.stat().st_size,
                    cpu_s=cpu() - before, phases_cpu_s=dict(model.phases), phases_clauses=dict(model.counts),
                    refinements=len(refinements), cnf_sha256=pin(path)["sha256"])
    finally:
        path.unlink(missing_ok=True)


def check_time(deadline):
    if awake() >= deadline:
        raise TimeoutError("Stage 1 ended during build profiling")


def features(label, packet, is_read, seconds, size, language):
    space = packet["reader_count"] - 1
    cribs = packet["pattern"]
    _, _, labels, clash = trie(packet["ciphertext"], cribs)
    assert not clash and all(len(line) == 30 for line in cribs)
    letters = set(token for line in cribs for token in line) - {space}
    return dict(sheet=label, language=language, size=size, read=is_read, cpu_s=seconds,
                spaces=[line.count(space) for line in cribs], spaces_unique=sum(x == space for x in labels.values()),
                word_lengths=[[sum(1 for _ in run) for is_space, run in groupby(line, lambda x: x == space)
                               if not is_space] for line in cribs],
                letters=len(letters), equality_classes=len(set(labels.values())),
                trie_crib_cells=len(labels))


def feature_table():
    rows = []
    for source, row in p37().items():
        if row["role"] == "plant":
            rows.append(features("P37 " + source, load(input_p37(source)), row["read"], row["cpu_s"],
                                 row["true_size"], source[:2]))
    manifest = read(P31 / "P31_PACKETS.json")
    grading = read(P31 / "STAGE2.json")
    for source in ("EN1", "EN2", "FI1", "FI2"):
        row = grading["results"][source]
        packet = load(manifest["packets"][row["opaque"]], LANE1)
        rows.append(features("P31 " + source, packet, row["read"], row["cpu_s"],
                             row["planted_size"], source[:2]))
    for row in read(DEV / "BASELINE.json")["cases"]:
        packet = load(row["input"], LANE1)
        rows.append(features("2097 baseline " + row["sheet"], packet, row["read"],
                             row["cpu_s"], row["planted_width"], "EN"))
    dev = read(DEV / "STAGE2.json")["true"]
    manifest = read(DEV / "generated/profile/inputs.json")["true"]
    for source, row in dev.items():
        packet = load(manifest[source], LANE1)
        rows.append(features("2097 " + source, packet, row["read"], row["cpu_s"], row["planted_size"],
                             "EN" if source in ("D1", "D3") else "FI"))
    return rows


def historic():
    outputs = read(GRADED / "P37_OUTPUTS.json")["outputs"]
    results = {}
    for name, row in p37().items():
        result_path = ROOT / outputs[row["opaque"]]["output"]["path"]
        results[name] = {}
        for size, proof in load(outputs[row["opaque"]]["output"])["proofs"].items():
            rec = result_path.parent / "proof" / size / "receipt.json"
            rounds = proof.get("rounds", [])
            results[name][size] = dict(status=proof["status"], reason=proof.get("reason"),
                cpu_s=proof.get("cpu_s"), allocation=proof.get("cap_cpu_s"), rounds=len(rounds),
                new_anchors=len(proof.get("extra_anchors", [])),
                first_clauses=rounds[0]["shape"]["clauses"] if rounds else None,
                last_clauses=rounds[-1]["shape"]["clauses"] if rounds else None,
                build_cpu_s=sum(r["build_cpu_s"] for r in rounds),
                search_cpu_s=sum(r.get("search_cpu_s", 0) for r in rounds),
                checker_cpu_s=sum(r.get("checker_cpu_s", 0) for r in rounds),
                receipt=pin(rec) if rec.is_file() else None)
    return results


def watchdog_sample():
    # Compare the historical sampler to Darwin's reap accounting on our own child.
    argv = [sys.executable, "-B", "-c",
            "import hashlib; hashlib.pbkdf2_hmac('sha256', b'sample', b'clock', 2000000)"]
    peak_sample = 0
    samples = 0
    missing = 0
    child = subprocess.Popen(argv)
    try:
        while True:
            pid, status, usage = os.wait4(child.pid, os.WNOHANG)
            if pid:
                child.returncode = os.waitstatus_to_exitcode(status)
                break
            _, spent, _ = task_info(child.pid)
            if spent is None:
                missing += 1
            else:
                samples += 1
                peak_sample = max(peak_sample, spent)
            time.sleep(.04)
    finally:
        if child.returncode is None:
            child.kill()
            child.wait()
    timebase = (ctypes.c_uint32 * 2)()
    assert ctypes.CDLL(None).mach_timebase_info(ctypes.byref(timebase)) == 0
    ratio = timebase[0] / timebase[1]
    return dict(max_sampled_cpu_s=peak_sample, wait4_cpu_s=usage.ru_utime + usage.ru_stime,
                mach_timebase=list(timebase), converted_sample_cpu_s=peak_sample * ratio,
                valid_samples=samples, missing_samples=missing, returncode=child.returncode)


def diagnose():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    deadline = begin(1)
    commands = {f"supply-{name}": [__file__, "supply", name, str(deadline - 60)] for name in ("EN1", "EN2")}
    exits = pair(commands, deadline - 60)
    if any(exits.values()):
        raise RuntimeError(f"Supplied-size worker exited unsuccessfully: {exits}")
    results = {}
    vault = read(FROZEN / "P37_PACKETS.json")["evaluator"]
    answers = load(vault)["answers"]
    for name in ("EN1", "EN2"):
        row = read(WORK / "supply" / name / "summary.json")
        # The reader grader accepts a result envelope with the picked row.
        picked = row
        scored = reader.score(dict(key=picked if row["witness"] else None), answers[name])
        results[name] = picked | {k: v for k, v in scored.items() if k != "key"}
    checkpoint("STAGE1_SUPPLY", status="COMPLETE", rows=results)
    rows = [profile(name, size, deadline) for size in (8, 12, 16) for name in ("EN2", "FI2")]
    checkpoint("STAGE1_BUILD", status="COMPLETE", rows=rows)
    checkpoint("STAGE1", status="COMPLETE", supply=results, profiles=rows, features=feature_table(),
               p35="Never drawn: step 2103 stopped before P35 sealing.", historical_proof=historic(),
               sampler=watchdog_sample())


if __name__ == "__main__":
    setup()
    from ft1578_runtime import interruptible

    interruptible()
    if sys.argv[1:] == ["diagnose"]:
        diagnose()
    else:
        mode, sheet, end = sys.argv[1:]
        assert mode == "supply"
        supply(sheet, float(end))
