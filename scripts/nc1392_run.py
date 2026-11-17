"""Reproduce the frozen Stage 0 checks for the synthetic Noita card puzzle."""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

import fg1386_run as frozen

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "generated/nc1392"
FAIR = ROOT / "results/fairgate_1386_20261117"
FRESH = ROOT / "generated/fg1389"
FRESH_RECEIPTS = ROOT / "results/freshgate716_1389_20261117"
DEV = ROOT.parent / "NoitaEyePuzzle-lane3/generated/el1378"
DEV_RECEIPTS = ROOT / "results/engladder_1378_20261117"
FREEZE = FAIR / "GATE_FREEZE.json"
BASE = ROOT / "generated/fg1386/refill"
STAGE_CAP = 1200
DISK_FLOOR = 6 * 2**30


def read(path):
    return json.loads(path.read_text())


def write(path, item):
    path.write_text(json.dumps(item, indent=2, sort_keys=True) + "\n")


def records(path):
    if path.exists():
        with path.open() as stream:
            for line in stream:
                if line.endswith("\n"):
                    yield json.loads(line)


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def assert_pin(pin, path=None):
    path = path or ROOT / pin["path"]
    actual = frozen.pin(path)
    if any(actual[key] != pin[key] for key in ("bytes", "sha256")):
        raise ValueError(f"Frozen pin mismatch for {path}")
    return actual


class Replay:
    def __init__(self, path):
        self.path = path.resolve()
        parent = WORK / "replays"
        if self.path == parent or not self.path.is_relative_to(parent):
            raise ValueError(f"Choose an unused directory below {parent}")
        self.inputs = self.path / "inputs"
        self.outputs = self.path / "outputs"
        self.tmp = self.path / "tmp"
        self.cache = self.path / "cache"
        os.environ.update(TMPDIR=str(self.tmp), TEMP=str(self.tmp), TMP=str(self.tmp),
                          XDG_CACHE_HOME=str(self.cache), CLANG_MODULE_CACHE_PATH=str(self.cache / "clang"))

    def init(self):
        self.path.mkdir(parents=True)
        for path in (self.inputs, self.outputs, self.tmp, self.cache):
            path.mkdir()
        (WORK / ".gitignore").write_text("*\n")
        write(self.path / "START.json", dict(
            start_utc=utc(), start_awake=awake(), free_bytes=shutil.disk_usage(ROOT).free,
            stage_cap_seconds=STAGE_CAP, workers=2,
        ))

    def elapsed(self):
        return awake() - read(self.path / "START.json")["start_awake"]

    def log(self, name, **fields):
        with (self.path / f"{name}.jsonl").open("a") as stream:
            stream.write(json.dumps(dict(utc=utc(), awake_seconds=self.elapsed(), **fields)) + "\n")

    def checkpoint(self, name, **fields):
        write(self.path / f"{name}.json", dict(utc=utc(), awake_seconds=self.elapsed(), **fields))

    def output(self, tag, suffix=""):
        return self.outputs / f"{tag}.json{suffix}"

    def run(self, tag, path, max_seconds):
        free = shutil.disk_usage(ROOT).free
        self.log("CLOCK", stage=f"before_{tag}", free_bytes=free)
        allowed = min(max_seconds, STAGE_CAP - self.elapsed())
        if free < DISK_FLOOR or allowed <= 0:
            raise RuntimeError(f"Cannot launch {tag}: free={free}, remaining seconds={allowed}")
        command = [BASE, path, self.output(tag)]
        start = awake()
        stop_reason = None
        with (self.tmp / f"{tag}.log").open("w") as stream:
            child = subprocess.Popen(command, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
            self.log("CHILDREN", event="launch", tag=tag, pid=child.pid, args=list(map(str, command)))
            try:
                child.wait(timeout=max(0, allowed - (awake() - start)))
            except subprocess.TimeoutExpired:
                stop_reason = "WATCHDOG"
                child.kill()
            finally:
                if child.poll() is None:
                    child.kill()
                child.wait()
        item = dict(tag=tag, pid=child.pid, returncode=child.returncode,
                    seconds=awake() - start, stop_reason=stop_reason)
        self.log("CHILDREN", event="reap", **item)
        return item

    def reference(self):
        assert_pin(read(FREEZE)["binary"])
        seal = read(FAIR / "SEAL_OFF_REPLAY_en0.json")["files"][0]
        source = ROOT / seal["path"]
        assert_pin(seal, source)
        path = self.inputs / "reference.txt"
        path.write_bytes(source.read_bytes())
        child = self.run("reference", path, STAGE_CAP)
        observation_path = self.output("reference", ".observation.json")
        observation = read(observation_path) if observation_path.exists() else None
        first = next(records(self.output("reference", ".certificates.jsonl")), {})
        historical = read(FAIR / "OFF_REPLAY.json")
        passed = (child["returncode"] == 0 and observation == historical["observation"]
                  and first.get("text_sha256") == historical["first_certificate_sha256"])
        self.checkpoint("REFERENCE", status="PASS" if passed else "FAIL",
                        observation=observation, first_certificate=first, child=child)
        return passed

    def roundtrip(self):
        pincheck = read(FRESH_RECEIPTS / "PIN_CHECK.json")
        verified = [assert_pin(pin) for pin in [pincheck["freeze"], *pincheck["pins"]]]
        verified += [assert_pin(pin) for pin in read(FAIR / "REPRODUCE.json")["sources"]]
        for row in read(FRESH_RECEIPTS / "SEALED_INPUTS.json")["rows"]:
            for pin in (row["input"], row.get("answer")):
                if pin:
                    verified.append(assert_pin(pin))
        case = FRESH / "inputs/en1.txt"
        truth = read(FRESH / "answers/en1.json")
        packet = frozen.parse(case)
        frozen.verify(truth, packet)
        header, *lines = case.read_text().splitlines()
        fields = header.split()
        fields[3:5] = ["15", "0"]
        lines[:28] = [" ".join(map(str, row)) for row in [truth["q"], *truth["T"]]]
        lines[-2] = "0"
        path = self.inputs / "round_en1.txt"
        path.write_text("\n".join([" ".join(fields), *lines]) + "\n")
        child = self.run("round_en1", path, 23)
        result = read(self.output("round_en1"))
        candidates = list(records(self.output("round_en1", ".texts.jsonl")))
        assert child["returncode"] == 0 and result["distinct_texts"] == len(candidates) == 1
        witness = candidates[0]["witness"]
        frozen.verify(witness, packet)
        assert witness["plaintext"] == truth["plaintext"]
        self.checkpoint("ROUNDTRIP", status="PASS", known_key_messages=9, known_key_characters=1027,
                        verified_pins=verified, child=child)

    def audit(self):
        pins = {item["path"]: item for item in read(DEV_RECEIPTS / "BULK_MANIFEST.json")["files"]}
        packet_file = DEV / "inputs/DECODE_en0.txt"
        truth_file = DEV / "outputs/ROUND_en0.json.texts.jsonl"
        for path in (packet_file, truth_file):
            assert_pin(pins[f"generated/el1378/{path.relative_to(DEV)}"], path)
        seed = read(FAIR / "SEAL_OFF_REPLAY_en0.json")
        sealed_expansions = next(pin for pin in seed["files"] if pin["path"].endswith(".expansions.jsonl"))
        sealed_certificates = next(pin for pin in seed["files"] if pin["path"].endswith(".certificates.jsonl"))
        assert_pin(sealed_expansions)
        assert_pin(sealed_certificates)
        rows = 0
        with self.output("reference", ".expansions.jsonl").open("rb") as trial, (
            ROOT / sealed_expansions["path"]
        ).open("rb") as historical:
            for current in trial:
                previous = historical.readline()
                if not current.endswith(b"\n"):
                    assert previous.startswith(current)
                    break
                assert current == previous
                rows += 1
        meta = list(records(self.output("reference", ".certificates.jsonl")))
        expected = list(records(ROOT / sealed_certificates["path"]))
        fields = ("rank", "text_sha256", "S", "old4")
        assert len(meta) <= len(expected)
        assert all(tuple(x[k] for k in fields) == tuple(y[k] for k in fields)
                   for x, y in zip(meta, expected))
        correct = None
        if meta:
            witness = next(row["witness"] for row in records(self.output("reference", ".texts.jsonl"))
                           if row["rank"] == 1)
            truth = next(records(truth_file))["witness"]
            packet = frozen.parse(packet_file)
            frozen.verify(truth, packet)
            frozen.verify(witness, packet)
            text = frozen.flat(witness["plaintext"])
            assert hashlib.sha256(text).hexdigest() == meta[0]["text_sha256"]
            correct = sum(x == y for x, y in zip(text, frozen.flat(truth["plaintext"])))
        self.checkpoint("PARTIAL_AUDIT", aligned_branch_log_rows=rows, aligned_certificates=len(meta),
                        first_certificate_correct=correct, first_certificate_replayed=correct is not None)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["init", "reference", "roundtrip", "audit"])
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    replay = Replay(args.path)
    result = getattr(replay, args.action)()
    if result is False:
        raise SystemExit("Full frozen reference replay did not pass within Stage 0.")
