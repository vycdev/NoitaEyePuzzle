"""Restore the pinned SITEPATH practice packets and native reader assets."""

from hashlib import sha256
from shutil import copyfile
import subprocess
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, free_disk, pin, read, verify, write
import ho1783_run as h
import jr1787_stage0 as repair
import sp1788_replay as site
from sp1788_stage1 import shuffle

WORK = ROOT / "generated/jointsites_1789"
OUT = ROOT / "results/jointsites_1789_20261125"
SITE = site.OUT
REPAIR = site.JOINT


def seed(label):
    return int.from_bytes(sha256(f"JOINTSITES_1789/{label}".encode()).digest()[:8], "big")


def setup():
    h.WORK, h.OUT, h.ASSETS = WORK, OUT, WORK / "assets"
    h.setup()
    h.adapter.WORKER = ROOT / "scripts/js1789_worker.py"


def stage(name, reserve=120):
    start = read(OUT / "START.json")
    h.ACTIVE = start["start_awake"] + start["hard_awake_seconds"] - reserve
    h.require_time()
    return h.checkpoint(name + "_START", status="RUNNING", deadline_awake=h.ACTIVE)


def assert_pushed(name):
    path = OUT / name
    remote = h.git("ls-remote", "origin", "refs/heads/main").decode().split()[0]
    rev = h.git("rev-parse", "origin/main").decode().strip()
    if rev != remote:
        subprocess.run(["git", "fetch", "origin", "main"], check=True, timeout=60)
        rev = h.git("rev-parse", "origin/main").decode().strip()
    assert h.git("show", f"{rev}:{path.relative_to(ROOT)}") == path.read_bytes()
    return rev


def stage0():
    setup()
    stage("STAGE0")
    seed_rev = assert_pushed("SEEDS.json")
    seeds = read(SITE / "SEEDS.json")
    pinned = h.git("show", f"b0b0cc603:{(SITE / 'SEEDS.json').relative_to(ROOT)}")
    assert pinned == (SITE / "SEEDS.json").read_bytes()
    power = read(SITE / "POWER_FREEZE.json")
    verify(power["seeds"])
    for spec in power["source_pins"]:
        verify(spec)
    rule, previous_build = repair.frozen()
    saved = read(SITE / "REPLAYS.json")
    copied = {}
    for spec in saved["source_pins"].values():
        raw = spec["raw"]
        name = f"pg{spec['id']}.txt"
        target = WORK / "sources" / name
        if not target.exists():
            origins = (
                ROOT.with_name(f"NoitaEyePuzzle{f'-lane{i}' if i > 1 else ''}") / "generated"
                / step / "sources" / name
                for i in range(1, 16) for step in ("sitepath_1788", "jointrepair_1787", "handoff_1783")
            )
            for candidate in origins:
                if candidate.is_file():
                    verify(raw, candidate)
                    copyfile(candidate, target)
                    copied[name] = str(candidate)
                    break
    with patch.object(repair, "WORK", WORK), patch.object(site, "WORK", WORK):
        cases, archived = repair.replay(rule)
        for tag, specs in archived["replays"].items():
            for kind, spec in specs.items():
                for receipt in (saved, read(REPAIR / "REPLAYS.json")):
                    verify(receipt["replays"][tag][kind], ROOT / spec["path"])
        replays = {}
        for tag, (packet, key) in cases.items():
            replays[tag] = site.save_case(tag, packet, key)
        practice, books = h.practice(rule["books"])
        for group, receipt in (("dev", "DEVELOPMENT"), ("holdout", "STAGE1")):
            for tag in seeds["groups"][group]:
                h.require_time()
                packet, key, info = site.draw(tag, practice, books, seeds)
                specs = site.save_case(tag, packet, key)
                recorded = read(SITE / f"{receipt}.json")["cases"][tag]["meta"]["draw"]
                for kind, spec in specs.items():
                    verify(recorded[kind], ROOT / spec["path"])
                repair.check_draw(info, recorded)
                replays[tag] = specs
                cases[tag] = packet, key
        shuffles = {}
        for tag, spec in seeds["shuffles"].items():
            packet = shuffle(cases[spec["parent"]][0], spec["seed"])
            path = WORK / "inputs" / f"{tag}.packet.json"
            write(path, packet)
            shuffles[tag] = verify(read(SITE / "SHUFFLES.json")["cases"][tag]["packet"], path)
        with patch.object(h.plants, "seed", seed):
            packet, key, info = h.plants.draw(practice, books["en"], "L1249", "no-adjacent", "roundtrip-en")
        roundtrip = h.plants.physical(packet, key, "L1249")
        replays["fresh-roundtrip"] = site.save_case("roundtrip-en", packet, key)

    built = h.build()
    native = {}
    for name, item in built["reader"]["native"].items():
        path = ROOT / item["actual"]["path"]
        for previous in (previous_build, read(REPAIR / "BUILDS.json")["rebuilt"]):
            verify(previous["reader"]["native"][name]["actual"], path)
        native[name] = verify(read(SITE / "STAGE0.json")["native"][name], path)
    h.checkpoint("STAGE0", status="PASS", seed_remote=seed_rev, replays=replays,
                 archived=archived["replays"], shuffles=shuffles, native=native,
                 roundtrip=roundtrip | {"draw": info}, source_copies=copied,
                 sources={k: v["raw"] for k, v in archived["public_sources"].items()},
                 upstream={name: pin(SITE / name) for name in ("REPRODUCE.md", "SEEDS.json",
                                                               "REPLAYS.json", "POWER_FREEZE.json")})


if __name__ == "__main__":
    try:
        stage0()
    except Exception as error:
        h.checkpoint("STAGE0", status="STOP", error=repr(error))
        raise
