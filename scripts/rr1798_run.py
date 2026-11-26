"""Clock, pinned practice assets, and frozen reader for the W4 row repair."""
from pathlib import Path
from random import Random
from shutil import copy2
import sys
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
import na1790_panel as archive
import rg1797_run as prior
from se1731_panel import checked, confirm_pushed, git

OUT = ROOT / "results/rowrepair_1798_20261126"
WORK = ROOT / "generated/rowrepair_1798"
LIBRARY = WORK / "assets/rowgen.dylib"
GEN = ROOT / "results/rowgen_1797_20261126"
GEN_REV = "96aeb5cb2"
STAGE_LIMIT = 14400


def remaining():
    return read(OUT / "START.json")["start_awake"] + STAGE_LIMIT - awake()


def checkpoint(label, **fields):
    left = remaining()
    row = dict(utc=utc(), awake_seconds=round(STAGE_LIMIT - left, 3),
               remaining_awake_seconds=round(left, 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, fields.get("status"), row["awake_seconds"], flush=True)
    return row


def configure():
    environment(WORK / "tmp")
    with patch.multiple(prior, WORK=WORK, OUT=OUT, remaining=remaining, checkpoint=checkpoint):
        runner, runtime = prior.configure()
    command = runtime.stock.frozen.command

    def local_worker(phase, cap, *args):
        argv = command(phase, cap, *args)
        entry = argv.index(str(Path(prior.__file__).resolve()))
        argv[entry] = str(Path(__file__).resolve())
        return argv

    runtime.stock.frozen.command = local_worker
    return runner, runtime


def stage0(runtime):
    from nj1775_model import bank
    from rg1797_dev import DEV, local_data
    from rg1797_rows import Enumerator, constraints

    free = free_disk()
    checkpoint("STAGE0_START", status="RUNNING", free_disk_bytes=free)
    git("fetch", "origin", "main")
    assert confirm_pushed(prior.FREEZE) == archive.FREEZE
    freeze = read(prior.FREEZE)
    code = {spec["path"]: spec for spec in freeze["code"] + freeze["inherited_code"]}
    assert len(code) == 119
    for spec in code.values():
        archive.same_as_commit(checked(spec), archive.FREEZE)

    generator_path = GEN / "GENERATOR.json"
    revision = confirm_pushed(generator_path)
    assert revision.startswith(GEN_REV)
    generator = read(generator_path)
    assert generator["list_cap"] == 4096
    for spec in generator["sources"]:
        archive.same_as_commit(checked(spec), revision)
    assets = []
    for spec in read(GEN / "BUILD.json")["assets"] + [generator["library"]]:
        source = checked(spec)
        destination = WORK / "assets" / source.name
        copy2(source, destination)
        assets.append(verify(spec, destination))
    checkpoint("BUILD", status="REUSED", assets=assets, generator_commit=revision,
               reader_commit=archive.FREEZE)

    packet, answer, *_ = local_data(DEV[0])
    data, truth = read(packet), read(answer)
    reach_path = GEN / "REACH.json"
    assert confirm_pushed(reach_path) == revision
    reference = read(reach_path)["historical_cases"]["opened-en0"]["modes"]["oracle"]
    native = Enumerator(LIBRARY)
    replay = {}
    for x, record in sorted(reference["rows"].items(), key=lambda item: int(item[0])):
        x = int(x)
        problem = constraints(data, {y: row for y, row in enumerate(truth["T"]) if y != x}, x)
        rows, detail = native.list(problem)
        count = native.count(problem) if rows is None else len(rows)
        listed = rows is not None and truth["T"][x] in rows
        assert problem.accepts(truth["T"][x])
        assert count == record["exact_domain_size"] and listed == record["planted_listed"]
        replay[x] = dict(exact_domain_size=count, listed=listed, status=detail["status"])
    listed = sum(row["listed"] for row in replay.values())
    assert listed == reference["listed"] == 5 and len(replay) == 9

    with patch.multiple(archive, WORK=WORK, Random=lambda seed: Random(seed + 1798)), \
         patch("nj1775_model.bank", lambda _, seed: bank("floor", seed + 1798)):
        control = archive.control(runtime)
    control["seeds"] = {key: value + 1798 for key, value in control["seeds"].items()}
    assert control["replay"] == dict(decoded=True, forward=True, reverse=True, letters=1027, messages=9)
    assert STAGE_LIMIT - remaining() < 1200
    checkpoint("STAGE0", status="PASS", code_count=len(code), free_disk_bytes=free,
               reach=dict(listed=listed, missing=len(replay), rows=replay), known_key=control)


if __name__ == "__main__":
    action = sys.argv[1]
    if action == "worker":
        with patch.object(prior, "WORK", WORK):
            prior.worker(*sys.argv[2:])
    elif action == "stage0":
        try:
            _, runtime = configure()
            stage0(runtime)
        except Exception as error:
            checkpoint("STAGE0", status="FAIL", error=repr(error))
            raise
    else:
        raise SystemExit("Expected stage0 or worker")
