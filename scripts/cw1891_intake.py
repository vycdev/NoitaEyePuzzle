"""Copy or reconstruct the opened step 1876 and 1887 practice inputs."""

from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import json
import re
import resource
import shutil
import time
from unittest.mock import patch

import lw1780_data
from ctw1873_practice import random_prefixes, seed as seed1873
from cz1759_sources import normalize
from el1774_model import Practice
from fs1883_geometry import forks
from lw1780_layout import physical
from nj1775_model import bank

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/cribworth_1891_20261127"
INPUTS = OUT / "generated/inputs"
LANE2 = ROOT.parent / "NoitaEyePuzzle-lane2"
CP = "results/copypilot_1876_20261126"
CT = "results/copytiew4_1873_20261126"
FL = "results/finladder_1887_20261127"
CC = "results/chartcheck_1886_20261127"
ES = "results/eyesupply_1884_20261127"
LANGUAGE = dict(EN0="English", EN1="English", FI0="Finnish", FA="Finnish", FB="Finnish")
PRACTICE_FRAME = "results/commtrim_1761_20261125/PROTOCOL.json"


def read(path):
    return json.loads(path.read_bytes())


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def report(label, value):
    path = OUT / f"cw1891_{label}.json"
    path.write_bytes(encoded(value))
    return path


def pin(path):
    data = path.read_bytes()
    return dict(path=str(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path),
                bytes=len(data), sha256=sha256(data).hexdigest())


def check_bytes(data, spec):
    if (len(data), sha256(data).hexdigest()) != (spec["bytes"], spec["sha256"]):
        raise ValueError(f"Input pin mismatch: {spec['path']}")


def clock():
    start = read(OUT / "cw1891_CLOCK_START.json")
    elapsed = time.clock_gettime(time.CLOCK_UPTIME_RAW) - start["start_uptime_raw"]
    if elapsed >= start["awake_limit_seconds"]:
        raise TimeoutError("Step 1891 has reached the two-hour awake cap")
    return dict(utc=datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
                awake_seconds=round(elapsed, 3),
                remaining_awake_seconds=round(start["awake_limit_seconds"] - elapsed, 3))


def cpu():
    return time.process_time() + sum(sum(resource.getrusage(mode)[:2]) for mode in
                                     (resource.RUSAGE_CHILDREN,))


def begin(stage):
    report(f"{stage}_START", clock())
    print(stage, "start", clock()["utc"], flush=True)


class Intake:
    def __init__(self):
        self.files = {}

    def save(self, name, spec, source=None, data=None):
        if data is None:
            data = source.read_bytes()
        check_bytes(data, spec)
        path = INPUTS / f"cw1891_{name}.json"
        path.write_bytes(data)
        self.files[name] = dict(local=pin(path), archived=spec,
                                source=str(source) if source else "deterministic reconstruction")
        return read(path)

    def original(self, name, spec):
        return self.save(name, spec, LANE2 / spec["path"])

    def english_pilot_inputs(self):
        entries = read(ROOT / CP / "cp1876_STAGE1_INPUTS.json")["inputs"]
        unpaired = read(ROOT / CT / "ctw1873_STAGE1.json")["cases"]
        books = read(ROOT / CT / "ctw1873_SOURCES.json")["books"]
        allocation_spec = read(ROOT / CP / "cp1876_STAGE2.json")["plan"]
        plan = self.original("1876_allocation_plan", allocation_spec)
        for name in ("EN0", "EN1", "FI0"):
            tag = name.lower()
            packets = {
                arm: self.original(f"{name}_{arm}", entries[f"{tag}-{arm}"]["packet"])
                for arm in ("untied", "tied")
            }
            old = unpaired[tag]
            self.original(f"{name}_windows", old["files"]["windows"])
            book = books[tag]
            raw = (LANE2 / book["raw"]["path"]).read_bytes()
            check_bytes(raw, book["raw"])
            _, body, _ = re.split(r"^\*\*\* (?:START|END) OF [^\n]+\*\*\*\s*$",
                                   raw.decode("utf-8-sig"), maxsplit=2, flags=re.M)
            prose = normalize(body)
            assert sha256(prose.encode()).hexdigest() == book["normalized_sha256"]
            model = Practice(read(ROOT / PRACTICE_FRAME)["framing"], {book["id"]: prose})
            with patch.object(lw1780_data, "bank", lambda _, master: bank("floor", master)):
                packet, truth, _ = lw1780_data.draw(model, book, seed1873(tag, "deck"), old["cuts"])
            assert packet == packets["untied"]
            self.save(f"{name}_answer", old["files"]["key"], data=encoded(truth))
            for quota in (480, 600):
                expected = plan[tag][str(quota)]["random_cuts"]
                assert expected == [random_prefixes(model.lengths, quota,
                                    seed1873(tag, f"cp1876/random/N{quota}/{i}")) for i in range(20)]
        self.original("EN0_archive_shuffle", entries["en0-shuffle"]["packet"])

    def finnish_ladder_inputs(self):
        original = read(ROOT / FL / "fl1887_STAGE1.json")["decks"]
        freeze = read(ROOT / FL / "fl1887_FREEZE.json")["declarations"]
        for name in ("FA", "FB"):
            assert original[name] == freeze[name]
            restore_dir = LANE2 / "generated/expose_1890/inputs"
            for kind in ("answer", "windows"):
                self.save(f"{name}_{kind}", original[name][kind],
                          restore_dir / f"ex1890_{name}.{kind}.json")
            for quota in (360, 480, 600):
                for kind in ("packet", "mask"):
                    spec = original[name]["rungs"][str(quota)][kind]
                    path = LANE2 / spec["path"]
                    if not path.exists():
                        path = restore_dir / f"ex1890_{name}-{quota}-frozen.{kind}.json"
                    self.save(f"{name}_{quota}_{kind}", spec, path)


def input_json(name):
    return read(INPUTS / f"cw1891_{name}.json")


def get_packet(tag):
    return input_json(f"{tag}_tied" if tag in ("EN0", "EN1", "FI0") else f"{tag}_600_packet")


def check_practice_inputs(intake):
    result = {}
    for tag in LANGUAGE:
        packet = get_packet(tag)
        truth = input_json(f"{tag}_answer")
        windows = input_json(f"{tag}_windows")["trimmed"]
        text = truth["plaintext"]
        replay = physical(packet, truth, frozen_law=False)
        assert replay == dict(messages=9, letters=1027, forward=True, decoded=True, reverse=True)
        assert forks(text) == forks(packet["ciphertext"])
        edges = {tuple(sorted(((a, u + i), (b, v + i))))
                 for a, u, b, v, length in windows for i in range(length)}
        false_edges = [edge for edge in sorted(edges)
                       if len({text[m][i] for m, i in edge}) != 1]
        result[tag] = dict(replay=replay, detected_links=len(edges),
                           false_detected_links=len(false_edges),
                           shared_openings_replayed=36, sites=packet["sites"])
    return result


def ledger_receipts():
    names = (
        "notes/IDEAS.md", "notes/COPYPILOT_20261126.md", "notes/FINLADDERW4_20261127.md",
        "notes/EYESUPPLY_20261127.md", "notes/CHARTCHECK_20261127.md",
        "notes/CRIBALLOC29_20261122.md", "notes/CRIBSHAPE83_20261125.md",
        "notes/SEALCRIB720_20261125.md", "notes/CRIBREACH_20261125.md",
        "data/research-map.json",
    )
    return [pin(ROOT / name) for name in names]


if __name__ == "__main__":
    begin("INTAKE")
    free = shutil.disk_usage(ROOT).free
    if free < 6 * 2**30:
        raise RuntimeError("Fewer than 6 GiB free")
    assert INPUTS.is_dir()
    intake = Intake()
    intake.english_pilot_inputs()
    intake.finnish_ladder_inputs()
    result = check_practice_inputs(intake)
    began_with = ledger_receipts()
    report("INTAKE", dict(**clock(), cpu_seconds=round(cpu(), 6), free_bytes=free,
                          practice=result, files=intake.files, ledger=began_with,
                          identical_exchange_rate_found=False))
    print(result)
