"""Single-worker awake-time supervision for the reset experiment."""

import os
from pathlib import Path
from time import sleep

from ft1578_runtime import (
    ROOT, Child, awake, environment, free_disk, interruptible, pin, read, utc, verify, write,
)

WORK = ROOT / "generated/resetfix37_1717"
OUT = ROOT / "results/resetfix37_1717_20261124"
PRIOR = ROOT / "generated/floorladder37_1714"
ASSETS = PRIOR / "assets"
RUNS = WORK / "solver/runs"
INPUTS = WORK / "solver/inputs"
EVALUATOR = WORK / "evaluator"
TMP = WORK / "tmp"
CLOSEOUT = 240


def setup():
    for path in (RUNS, INPUTS, EVALUATOR, TMP, WORK / "sources", OUT):
        path.mkdir(parents=True, exist_ok=True)
    EVALUATOR.chmod(0o700)
    environment(TMP)
    interruptible()
    os.environ.update(GIT_TERMINAL_PROMPT="0", GIT_CONFIG_COUNT="2",
                      GIT_CONFIG_KEY_0="pack.threads", GIT_CONFIG_VALUE_0="1",
                      GIT_CONFIG_KEY_1="fetch.parallel", GIT_CONFIG_VALUE_1="1")


def hard_end():
    start = read(OUT / "rf1717_START.json")
    return start["start_awake"] + start["hard_awake_seconds"]


def checkpoint(name, **fields):
    now = awake()
    row = dict(utc=utc(), awake_seconds=round(now - read(OUT / "rf1717_START.json")["start_awake"], 3),
               remaining_awake_seconds=round(hard_end() - now, 3), **fields)
    write(OUT / f"rf1717_{name}.json", row)
    print(name, row["awake_seconds"], fields.get("status"), flush=True)
    return row


def boundary(name, ceiling=None):
    end = hard_end() - CLOSEOUT
    if ceiling is not None:
        end = min(end, ceiling)
    checkpoint(name + "_START", status="RUNNING", free_bytes=free_disk(), deadline_awake=end)
    if end - awake() < 3:
        raise TimeoutError(f"{name} reached its awake limit")
    return end


def at(spec):
    return ROOT / verify(spec)["path"]


def child(entry, args, label, cap, directory=TMP):
    cap = min(cap, hard_end() - awake() - CLOSEOUT)
    if cap < 3:
        raise TimeoutError(f"Less than three awake seconds for {label}")
    environment(TMP)
    log = Path(directory) / f"rf1717_{label}-{int(awake()*1000)}.log"
    worker = Child(entry, args, log, cap)
    try:
        while worker.result is None:
            worker.poll("threads" if worker.peak_threads > 1 else None)
            if worker.result is None:
                sleep(.2)
    finally:
        if worker.result is None:
            worker.poll("interrupted")
        result = worker.result | dict(log=pin(log), label=label)
        write(log.with_suffix(".timing.json"), result)
        print(label, result["returncode"], round(result["awake_seconds"], 2), result["watchdog"], flush=True)
    return result


def external(command, label, cap, directory=TMP):
    return child("pf1703_worker.py", ("exec", *command), label, cap, directory)


def success(timing):
    if timing["returncode"] or timing["watchdog"]:
        raise RuntimeError(f"Child failed, see {timing['log']['path']}")


def assets_bindings():
    """Use unchanged 1714 algorithms with this task's supervisor and destinations."""
    import fl1714_endings
    import fl1714_packets
    import fl1714_proposal
    import fl1714_search
    import fl1714_stock
    import fl1714_stock_ending

    for module in (fl1714_endings, fl1714_packets, fl1714_proposal, fl1714_search,
                   fl1714_stock, fl1714_stock_ending):
        if hasattr(module, "child"):
            module.child = child
        if hasattr(module, "external"):
            module.external = external
        if hasattr(module, "ASSETS"):
            module.ASSETS = ASSETS
    fl1714_packets.TMP = TMP
    fl1714_packets.inputs = lambda tag: (INPUTS / f"{tag}.packet.json", INPUTS / f"{tag}.root.json")
