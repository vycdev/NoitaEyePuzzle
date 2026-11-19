"""TRACE38 driver for the opened synthetic card puzzles."""
import os
import shutil
import sys

# Use only local cache paths and inherited single-thread settings.
import f38_1477_run as baseline
import pf1474_common as control

ROOT = control.ROOT
WORK = ROOT / "generated/t38_1480"
OUT = ROOT / "results/trace38_1480_20261119"
OLD = ROOT / "results/frontier38_1477_20261119"
REV = "dcb91cf76"
CAP = 1200
CAPS = ("opened_en0", "opened_fi1", "dev_EN_c", "dev_en1")
HISTORICAL_PINS = ("PINS.json", "OPENED_INTAKE.json", "OPENED_PROTOCOL.json",
                   "STAGE0.json", "STAGE1.json", "STAGE2_DIAGNOSIS.json")
control.WORK, control.OUT, control.START, control.LIMIT = WORK, OUT, OUT / "START.json", 14400
for name in ("TMPDIR", "TEMP", "TMP"):
    os.environ[name] = str(WORK / "tmp")
os.environ["XDG_CACHE_HOME"] = str(WORK / "cache")
os.environ["CLANG_MODULE_CACHE_PATH"] = str(WORK / "cache/clang")

from pf1474_common import (awake, checkpoint, children, clean, committed, git, job,
                          load, pin, remaining, supervise, utc, verify_key, verify_pin, write)

TIMING = {"elapsed_seconds", "root_seconds", "first_prune_seconds",
          "first_certificate_seconds", "peak_rss_bytes"}


def setup():
    OUT.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / ".gitignore").write_text("*\n")
    if not control.START.exists():
        write(control.START, dict(utc=utc(), awake_clock=awake(), clock="CLOCK_UPTIME_RAW",
                                  start_disk_bytes=shutil.disk_usage(ROOT).free,
                                  limit_seconds=14400, lane=1, step=1480))
    control.setup()


def path(spec):
    return ROOT / verify_pin(spec)["path"]


def intake():
    return load(OLD / "OPENED_INTAKE.json")


def executable():
    return path(load(OUT / "PINS.json")["trace_build"]["binary"])


def frontier(tag, row, base, *, binary, flags=(), native_packet=None, cap=CAP):
    native = base / tag / "frontier/native.json"
    command = [binary, native_packet or path(row["native"]), native,
               "--reader-layout", path(row["readers"]), "--entry", *flags]
    return job(native.parent, cap + 3, command), native


def expansion_packet(source, destination, count, cap=CAP):
    lines = source.read_text().splitlines()
    tracker, limit, mode = lines[-1].split()
    assert (tracker, limit) == ("-", "0")
    head = lines[0].split()
    head[3] = str(cap)
    lines[0] = " ".join(head)
    lines[-1] = f"- {count} {mode}"
    destination.write_text("\n".join(lines) + "\n")


def stream(native, suffix):
    return native.with_suffix(f".json.{suffix}")


def parity():
    row = intake()["opened_en0"]
    folder = WORK / "stage0"
    folder.mkdir(exist_ok=True)
    packet = folder / "expansions.txt"
    expansion_packet(path(row["native"]), packet, 4000, cap=240)
    pinned = path(load(OLD / "PINS.json")["frontier"])
    calls = [
        frontier("pinned", row, folder, binary=pinned, native_packet=packet, cap=240),
        frontier("off", row, folder, binary=executable(), flags=("--trace-frontier",),
                 native_packet=packet, cap=240),
        frontier("on", row, folder, binary=executable(), native_packet=packet, cap=240,
                 flags=("--trace-frontier", "--decision-trace", "--trace-positions")),
    ]
    first_pinned, first_off = children(calls[0][0], calls[1][0])
    first_on, = children(calls[2][0])
    reports = [first_pinned, first_off, first_on]
    for report in reports:
        clean(report)
    natives = [output for _, output in calls]
    values = [{k: v for k, v in load(p).items() if k not in TIMING} for p in natives]
    assert values[0] == values[1] == values[2]
    assert values[0]["expanded"] == 4000 and values[0]["status"] == "NODE_LIMIT"
    for suffix in ("expansions.jsonl", "observation.json", "entry.jsonl"):
        assert len({pin(stream(p, suffix))["sha256"] for p in natives}) == 1
    snapshots = [stream(p, "frontier.txt").read_text().split() for p in natives[1:]]
    assert snapshots[0] == snapshots[1]
    assert int(snapshots[0][0]) == values[0]["enqueued"] - values[0]["expanded"]
    return dict(case="opened_en0", budget_expansions=4000, compared_counters=sorted(values[0]),
                frontier_states=int(snapshots[0][0]), frontier_sha256=snapshots[0][1],
                expansions_sha256=pin(stream(natives[0], "expansions.jsonl"))["sha256"],
                children=reports)


def regression(binary, base, *, identical=True, flags=()):
    from t38_1480_eval import replay_panel
    return replay_panel(binary, base, identical=identical, flags=flags)


def stage0():
    from t38_1480_build import compile_copy, instrument
    checkpoint("STAGE0_START")
    for name in HISTORICAL_PINS:
        assert committed(OLD / name, REV), name
    freeze = ROOT / "results/frontentry_1469_20261119/FREEZE.json"
    assert committed(freeze, REV)
    fe = load(freeze)
    source = path(fe["build"]["source"])
    for spec in [fe["build"]["base"], fe["build"]["binary"], *fe["pins"]]:
        path(spec)
    proofs = load(path(load(OLD / "PINS.json")["freeze"]))
    for spec in [*proofs["implementation"], *proofs["scoring"], proofs["guards"]]:
        path(spec)
    write(OUT / "PINS.json", dict(step1477=git("rev-parse", REV).decode().strip(),
                                 receipts=[pin(OLD / name) for name in HISTORICAL_PINS],
                                 historical_freeze=pin(freeze), frontier_source=pin(source),
                                 frontier=load(OLD / "PINS.json")["frontier"],
                                 trace_build=compile_copy("trace", instrument(source.read_text()))))
    neutral = parity()
    checkpoint("STAGE0_PARITY", status="PASS", **neutral)
    result, = supervise(regression(executable(), WORK / "stage0/regression"))
    checkpoint("STAGE0", status="PASS", parity=pin(OUT / "STAGE0_PARITY.json"),
               regression=result)


if __name__ == "__main__":
    # Keep driver imports under a single name when build and evaluator import it.
    sys.modules["t38_1480_run"] = sys.modules[__name__]
    setup()
    if sys.argv[1:] == ["stage0"]:
        stage0()
    elif sys.argv[1:] == ["stage1"]:
        from t38_1480_trace import stage1
        stage1()
    elif sys.argv[1:] == ["stage2"]:
        from t38_1480_opened import stage2
        stage2()
    else:
        raise SystemExit("Use stage0, stage1 or stage2")
