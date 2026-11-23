"""Own and checkpoint the bounded 57-card practice workers."""
from collections import deque
from pathlib import Path
import signal
import time

from ft1578_runtime import (Child, ROOT, awake, environment, free_disk, pin,
                           read, throw_interrupt, utc, write)

WORK = ROOT / "generated/sealed57_1709"
OUT = ROOT / "results/sealed57_1709_20261123"
LANE3 = ROOT.with_name("NoitaEyePuzzle-lane3")
OPEN = LANE3 / "generated/wholetextlong_1700/inputs"
MULTI = ROOT / "results/multistart43_1705_20261123"
SELECTION = MULTI / "FREEZE.json"
PROPOSAL_CAP = 210
CLOSEOUT = 300


def deadline():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"]


def checkpoint(name, **fields):
    left = deadline() - awake()
    row = dict(utc=utc(), remaining_awake_seconds=round(left, 3),
               elapsed_awake_seconds=round(12600 - left, 3),
               free_disk_bytes=free_disk(), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status"), row["remaining_awake_seconds"], flush=True)
    return row


def start_stage(number, minimum=0, cap=None):
    now = awake()
    end = deadline() - CLOSEOUT
    previous = read(OUT / f"STAGE{number}_START.json")
    if previous and previous["status"] == "RUNNING":
        return previous["stage_deadline_awake"] if now < previous["stage_deadline_awake"] else None
    if deadline() - now < minimum or end <= now:
        checkpoint(f"STAGE{number}_START", status="TIME_BLOCKED",
                   needed_awake_seconds=minimum)
        return None
    end = min(end, now + cap) if cap is not None else end
    checkpoint(f"STAGE{number}_START", status="RUNNING", stage_deadline_awake=end)
    return end


def opened(tag):
    folder = OPEN / "inputs"
    return folder / f"{tag}.json", folder / f"{tag}.root.json"


def local(tag):
    return tuple(WORK / "inputs" / f"ws1709_{tag}{suffix}.json" for suffix in ("", ".root"))


def selected(tag):
    return WORK / "selected" / f"ws1709_{tag}.json"


def starts(tag, index, *, archived=False):
    if archived:
        return ROOT / f"generated/multistart43_1705/starts/{tag}/{index:02d}.json"
    return WORK / f"starts/{tag}/ws1709_{index:02d}.json"


def supervise(jobs, end, prefix, after=None):
    """Run at most two direct children; persist each completed job before launching more."""
    pending, live, results = deque(jobs), {}, {}
    progress = WORK / "run" / f"ws1709_{prefix}.timings.json"
    try:
        while pending or live:
            while pending and len(live) < 2 and awake() < end - 1:
                label, entry, args, nominal = pending.popleft()
                cap = min(nominal, end - awake())
                log = WORK / "run" / f"ws1709_{label}.log"
                attempt = 1
                while log.exists():
                    attempt += 1
                    log = log.with_name(f"ws1709_{label}.{attempt}.log")
                params = (lambda began: args(began, cap)) if callable(args) else args
                live[label] = Child(entry, params, log, cap)
            for label, child in list(live.items()):
                done = child.poll("stage_deadline" if awake() >= end else None)
                if done is not None:
                    del live[label]
                    results[label] = done | {"log": pin(child.log)}
                    write(progress, results)
                    print(label, done["returncode"], done["watchdog"], done["awake_seconds"], flush=True)
                    if after is not None and awake() < end - 1:
                        pending.extendleft(reversed(after(label, results)))
            if not live and awake() >= end - 1:
                break
            if live:
                time.sleep(.5)
    finally:
        for label, child in live.items():
            results[label] = child.poll("interrupted") | {"log": pin(child.log)}
        write(progress, results)
    return results


def proposal_jobs(tag, packet, root, schedule=SELECTION):
    starts(tag, 0).parent.mkdir(exist_ok=True)
    return [(f"start-{tag}-{i:02d}", "ms1705_worker.py",
             ("start", packet, root, schedule, starts(tag, i), i), PROPOSAL_CAP)
            for i in range(16)]


def choose(tag, packet, timings, *, archived=False):
    from ss1686_moves import prefix_hits

    case = read(packet)
    scores = []
    for i in range(16):
        timing = timings.get(f"start-{tag}-{i:02d}", {})
        if timing.get("returncode") != 0 or timing.get("watchdog"):
            continue
        candidate = read(starts(tag, i, archived=archived))
        hits = prefix_hits(case, candidate)
        assert hits == candidate["prefix_hits"]
        scores.append(dict(index=i, hits=hits, loss=candidate["stats"]["best_surrogate_loss"]))
    if len(scores) != 16:
        return dict(status="INCOMPLETE", scores=scores)
    best = min(scores, key=lambda x: (-x["hits"], x["loss"], x["index"]))
    source = starts(tag, best["index"], archived=archived)
    proposal = selected(tag)
    soft = proposal.with_suffix(".npz")
    import shutil
    shutil.copyfile(source, proposal)
    shutil.copyfile(source.with_suffix(".npz"), soft)
    return dict(status="SELECTED", best=best, first=scores[0]["hits"], scores=scores,
                proposal=pin(proposal), soft=pin(soft),
                spread=[min(x["hits"] for x in scores), max(x["hits"] for x in scores)])


def main():
    import sys
    environment(WORK / "tmp")
    signal.signal(signal.SIGTERM, throw_interrupt)
    mode = sys.argv[1]
    if mode in {"fi", "propose"}:
        tag = "57-fi-full" if mode == "fi" else sys.argv[2]
        packet, root = opened(tag) if mode == "fi" else local(tag)
        end = float(sys.argv[-1])
        timings = supervise(proposal_jobs(tag, packet, root), end, tag)
        decision = choose(tag, packet, timings)
        write(WORK / "selected" / f"ws1709_{tag}.decision.json",
              dict(decision, timings=timings, utc=utc()))
    else:
        raise ValueError(mode)


if __name__ == "__main__":
    main()
