"""Recover evicted witnesses from opened, graded native streams by sealed ordinal."""
from dataclasses import dataclass
from pathlib import Path
import json
import time

from fg1412_common import runtime_packet
from ps1472_runtime import OUT, ROOT, WORK, OwnedChild, checked, checkpoint, ensure, load, pin, setup, write
from sg1470_common import ASSETS, FG, ST
from sg1470_gate import Job

VERSE = ROOT / "results/styletrans29_1465_20261119"
F1 = ST / "PINS.json"
DEST = WORK / "refill"


@dataclass(frozen=True)
class Spec:
    label: str
    language: str
    packet: Path
    metadata: Path
    binary: Path
    flags: tuple
    cutoff: float


def cases():
    inputs = {row["case"]: row for row in load(FG / "SEALED_INPUTS.json")["rows"]}
    binary = next(row for row in load(FG / "RUN_FREEZE.json")["assets"]
                  if Path(row["path"]).name == "refill")
    for row in load(FG / "JOB_SEALED_OUTPUTS.json")["case_seals"]:
        case = row["case"]
        if case in ("en1", "fi1"):
            seal = load(checked(row["file"]))
            meta = next(item for item in seal["files"] if item["path"].endswith(".certificates.jsonl"))
            yield Spec(f"1412_{case}", case[:2], checked(inputs[case]["input"]),
                       checked(meta), checked(binary), (), 14400)
    f1 = checked(load(F1)["binary"])
    for revision, directory, receipt, cutoff in (
        (1465, VERSE, "PILOT_SEAL", 600),
        (1465, VERSE, "PANEL_SEAL", 1200),
        (1468, ST, "PANEL_RAW_SEAL", 1200),
    ):
        sealed = load(directory / f"{receipt}.json")["cases"]
        for case, row in sealed.items():
            # Only named cases with published grades. No sealed en2/en3.
            if case not in (("fi0", "fi1", "fi2", "fi3") if revision == 1465 else ("en0", "en1")):
                continue
            meta = next(item for item in row["outputs"] if item["path"].endswith(".certificates.jsonl"))
            yield Spec(f"{revision}_{row['tag']}", case[:2], checked(row["input"]), checked(meta),
                       f1, ("--frontier-3215",), cutoff)


def native_signature(item):
    return tuple(item[key] for key in ("rank", "text_sha256", "old4", "S"))


def archived_rows(spec):
    with spec.metadata.open() as stream:
        return [row for row in map(json.loads, stream) if row["seconds"] <= spec.cutoff]


def retained_ordinal(spec, directory):
    """Salvage a complete verified prefix after an interrupted monitor."""
    native = directory / "native.json"
    meta = directory / "native.json.certificates.jsonl"
    witnesses = directory / "native.json.alltexts.jsonl"
    samples = directory / "worker/rss.json"
    if not all(path.exists() for path in (native, meta, witnesses)):
        return None
    expected = [native_signature(row) for row in archived_rows(spec)]
    result = load(native)
    if not samples.exists() and (result["status"] == "CAPPED" or result["distinct_texts"] < len(expected)):
        return None
    from itertools import islice

    with meta.open() as stream:
        actual = [native_signature(row) for row in islice(map(json.loads, stream), len(expected))]
    if len(actual) < len(expected):
        return None
    ensure(actual == expected, f"{spec.label}: salvaged ordinal prefix differs")
    rss = load(samples)[-1][-1] if samples.exists() else result["peak_rss_bytes"]
    return dict(expected=len(expected), matched=len(actual), complete=True,
                child=None, terminal_native=pin(native), native_peak_rss_bytes=rss,
                original_launch=pin(directory / "worker/launch.json"),
                post_wait4_rss=pin(samples) if samples.exists() else None,
                monitoring_note="Archive controller stopped after native output. Full archived ordinal prefix verified.",
                witnesses=pin(witnesses), metadata=pin(spec.metadata), source=pin(spec.packet))


class Replay:
    def __init__(self, spec):
        self.spec = spec
        self.directory = DEST / spec.label
        retries = 0
        while self.directory.exists():
            retries += 1
            self.directory = DEST / f"{spec.label}_retry{retries}"
        self.directory.mkdir(parents=True)
        self.target = self.directory / "native.json"
        self.meta = self.directory / "native.json.certificates.jsonl"
        self.witnesses = self.directory / "native.json.alltexts.jsonl"
        packet = self.directory / "input.txt"
        rows = archived_rows(spec)
        self.expected = [native_signature(row) for row in rows]
        last_seconds = max(row["seconds"] for row in rows)
        # The clock is for this reconstruction only. The archived ordinal
        # prefix and scores, including the original times, define the pool.
        cap = int(last_seconds * 1.5 + 90)
        runtime_packet(spec.packet, packet, cap - 2, spec.language, ASSETS)
        arguments = [spec.binary, packet, self.target, *spec.flags, "--retain-all"]
        self.child = OwnedChild(Job(self.directory / "worker", cap, lambda _: arguments))
        self.matched = self.offset = 0

    def read_new(self):
        if not self.meta.exists():
            return
        with self.meta.open("rb") as stream:
            stream.seek(self.offset)
            while self.matched < len(self.expected):
                line = stream.readline()
                if not line.endswith(b"\n"):
                    break
                actual = native_signature(json.loads(line))
                ensure(actual == self.expected[self.matched],
                       f"{self.spec.label}: archived certificate ordinal {self.matched+1} changed")
                self.matched += 1
                self.offset = stream.tell()

    def poll(self):
        self.read_new()
        if self.matched == len(self.expected):
            self.child.kill()
        result = self.child.poll()
        if result is None:
            return None
        self.read_new()
        return dict(expected=len(self.expected), matched=self.matched, child=result,
                    complete=self.matched == len(self.expected),
                    witnesses=pin(self.witnesses) if self.witnesses.exists() else None,
                    metadata=pin(self.spec.metadata), source=pin(self.spec.packet))


def run():
    restart = (OUT / "STAGE0_REFILL_START.json").exists()
    checkpoint("STAGE0_REFILL_RESUME" if restart else "STAGE0_REFILL_START", status="REPLAYING_OPENED_ORDINALS")
    all_specs = sorted(cases(), key=lambda row: row.metadata.stat().st_size, reverse=True)
    specs_by_name = {spec.label: spec for spec in all_specs}
    progress = OUT / "REFILL_PROGRESS.json"
    previous = load(progress) if progress.exists() else {}
    results = {}
    for label, row in previous.items():
        if row["complete"]:
            checked(row["witnesses"])
            checked(row["metadata"])
            results[label] = row
    specs = [spec for spec in all_specs if spec.label not in results]
    active = {}
    try:
        while specs or active:
            while specs and len(active) < 2:
                spec = specs.pop(0)
                recovered = retained_ordinal(spec, DEST / spec.label)
                if spec.label == "1465_pilot_fi0" and "1465_panel_fi0" in results:
                    panel = specs_by_name["1465_panel_fi0"]
                    pilot_rows = [native_signature(row) for row in archived_rows(spec)]
                    panel_rows = [native_signature(row) for row in archived_rows(panel)[:len(pilot_rows)]]
                    witness = results[panel.label]
                    if pilot_rows == panel_rows and witness["matched"] >= len(pilot_rows):
                        recovered = dict(expected=len(pilot_rows), matched=len(pilot_rows), complete=True,
                            child=None, native_prefix_of=panel.label, witnesses=witness["witnesses"],
                            metadata=pin(spec.metadata), source=pin(spec.packet))
                if recovered is not None:
                    results[spec.label] = recovered
                    write(progress, results)
                    print(spec.label, recovered["matched"], "verified retained prefix", flush=True)
                    continue
                active[spec.label] = Replay(spec)
            for label, replay in list(active.items()):
                outcome = replay.poll()
                if outcome is not None:
                    del active[label]
                    results[label] = outcome
                    write(progress, results)
                    print(label, outcome["matched"], outcome["expected"], flush=True)
            if active:
                time.sleep(.5)
    finally:
        for replay in active.values():
            replay.child.stop()
    checkpoint("STAGE0_REFILL", status="COMPLETE", runs=results,
               complete=sum(row["complete"] for row in results.values()))


if __name__ == "__main__":
    setup()
    run()
