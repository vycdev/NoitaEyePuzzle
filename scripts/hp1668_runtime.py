"""Workspace, time limits and commitments for the 37-card practice panel."""

from functools import cache
import subprocess

from ft1578_runtime import ROOT, Child, awake, free_disk, pin, read, utc, verify, write
from nj1606_common import setup

WORK = ROOT / "generated/sealed37_1668"
OUT = ROOT / "results/sealed37_1668_20261123"
TIMER = WORK / "solver/deadline.dylib"
FREEZE = ROOT / "results/split43_1665_20261123/FREEZE.json"
CLOSEOUT_RESERVE = 240
PILOT_CAP = 1500
UNIT_CAP = 1800
EXTENSION_FLOOR = 3000
MIN_CORRECT = 1007
PANEL = ("en0", "en1", "fi0", "fi1")


def configure():
    for leaf in ("assets", "evaluator", "inputs", "solver", "sources", "tmp"):
        (WORK / leaf).mkdir(parents=True, exist_ok=True)
    (WORK / ".gitignore").write_text("*\n")
    (WORK / "evaluator").chmod(0o700)
    OUT.mkdir(parents=True, exist_ok=True)
    setup(WORK / "tmp")


@cache
def start():
    return read(OUT / "START.json")


def hard_end():
    info = start()
    return info["start_awake"] + info["hard_awake_seconds"]


def remaining():
    return hard_end() - awake()


def checkpoint(label, **row):
    now = awake()
    path = OUT / f"{label}.json"
    write(path, dict(utc=utc(), awake_seconds=round(now - start()["start_awake"], 3),
                     remaining_awake_seconds=round(hard_end() - now, 3), **row))
    print(label, row.get("status", ""), round(now - start()["start_awake"], 3), flush=True)
    return path


def begin(label):
    disk = free_disk()
    if remaining() <= CLOSEOUT_RESERVE:
        raise TimeoutError(f"Only {remaining():.1f} seconds before the hard limit")
    checkpoint(f"{label}_START", status="RUNNING", free_disk_bytes=disk)
    return hard_end() - CLOSEOUT_RESERVE


def git(*args):
    return subprocess.check_output(["git", *map(str, args)], cwd=ROOT, text=True, timeout=60).strip()


def committed(path):
    relative = path.relative_to(ROOT)
    commit = git("log", "-1", "--format=%H", "--", relative)
    if not commit or git("hash-object", relative) != git("rev-parse", f"{commit}:{relative}"):
        raise ValueError(f"Current file is outside its last Git commitment: {relative}")
    return commit


def run_child(entry, args, name, cap, directory):
    log = directory / f"{name}.log"
    if log.exists():
        log = directory / f"{name}-{int(awake())}.log"
    child = Child(entry, args, log, cap)
    return child.wait() | dict(log=pin(log))


def verify_frozen():
    import pysolvers

    policy = read(FREEZE)
    assert policy["law"] == "L1249" and policy["status"] == "FROZEN"
    all_pins = [verify(spec) for spec in policy["scripts"]]
    sat = verify(policy["native_sat"], pysolvers.__file__)
    timer = verify(policy["native_timer"])
    decoder = verify(policy["historical_decoder"])
    return dict(freeze=pin(FREEZE), scripts=all_pins, native_sat=sat, native_timer=timer,
                historical_decoder=decoder)


def layout():
    from nj1606_common import CUTS_960
    from nj1606_prepare import cuts_for

    cuts = {960: CUTS_960, 899: cuts_for(899)}
    archived = read(ROOT / "results/decktext83_1568_20261121/STAGE0.json")
    assert list(cuts[899]) == archived["partial_prefixes"]
    return cuts
