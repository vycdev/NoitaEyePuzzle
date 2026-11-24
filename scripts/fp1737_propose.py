"""Profile and compare frozen v4 puzzle proposals under the footprint launcher."""

import cProfile
from pathlib import Path
import pstats
import sys
import time

from fp1737_checks import OUT, WORK, checkpoint, deadline
from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read
from ji1728_run import choose, proposal_row
from se1731_panel import checked
import sh1723_run as frozen

COMPARISONS = (("en900", 13), ("fi900", 17), ("en900", 18), ("fi-shuffle", 18),
               ("fi-shuffle", 13))


def configure(directory):
    from ji1728_revision import configure as original

    original()
    frozen.SOLVER = directory
    directory.mkdir(parents=True, exist_ok=True)
    frozen.deadline = lambda _: deadline() - 360 + 300
    command = frozen.command

    def launch(phase, cap, *args):
        if phase in {"benchmark", "profile", "fast"}:
            argv = command("proposal", cap)
            argv[5] = str(Path(__file__).resolve())
            argv[7:] = (phase, *map(str, args))
            return argv
        return command(phase, cap, *args)

    frozen.command = launch


def archived(tag):
    from ji1728_precheck import OUT as prior
    from se1731_panel import OUT as sealed

    if tag.endswith("900"):
        inputs = read(prior / "STAGE3_INPUTS.json")["inputs"][tag]
        suite = read(prior / "STAGE3_PROPOSALS.json")["cases"][tag]
        selected = read(prior / "STAGE3.json")["outcomes"][tag]["selection"]
        assert selected["index"] == 18
        suite["starts"].append(selected)
    else:
        suite = read(sealed / f"PROPOSALS_{tag}.json")
        inputs = read(sealed / f"DECISION_{tag}.json")
    return tuple(checked(inputs[k]) for k in ("packet", "root")), suite


def start_args(pair, suite, output, index, cap):
    if index == 18:
        base = next(row for row in suite["starts"] if row["index"] == 17)
        return (*pair, output, index, cap, checked(base["proposal"]), checked(base["soft"]))
    return (*pair, output, index, cap)


def worker(limit, mode, packet, root, output, index, cap, *base):
    from sh1723_guarded_worker import check_limit
    from ji1728_continue import run as continuation
    from ji1728_joint import STARTS, run as joint
    from ji1728_precheck import ARCHIVE
    from hl1720_worker import proposal
    import he1699_engine
    import ms1705_worker

    check_limit(int(limit))
    packet, root, output = map(Path, (packet, root, output))
    index, cap = int(index), float(cap)
    ms1705_worker.ASSETS = he1699_engine.ASSETS = frozen.ASSETS

    if mode == "fast":
        from fp1737_native import install

        install()

    def run():
        if index < 16:
            proposal(packet, root, frozen.SCHEDULE, output, index, cap, False)
        elif index < 18:
            joint(packet, root, output, STARTS[index - 16], cap, ARCHIVE / "assets/rank.dylib")
        else:
            continuation(packet, root, *map(Path, base), output)

    if mode == "profile":
        profile = cProfile.Profile(time.process_time)
        profile.runcall(run)
        pstats.Stats(profile).sort_stats("tottime").print_stats(40)
    else:
        run()


def run_jobs(jobs, end, record):
    active = {}
    results = []
    try:
        while jobs or active:
            while jobs and len(active) < 2 and awake() < end:
                tag, index, mode, pair, args, cap = jobs.pop(0)
                output = args[2]
                child = frozen.Worker(output.stem, mode, cap, args)
                active[child] = (tag, index, mode, pair, output)
            if not active:
                break
            for child, (tag, index, mode, pair, output) in list(active.items()):
                result = child.poll(awake() >= end)
                if result is None:
                    continue
                del active[child]
                row = proposal_row(pair[0], output, index, result)
                row.update(case=tag, mode=mode)
                trace = output.with_suffix(".trace.json")
                if trace.exists():
                    row["trace"] = pin(trace)
                results.append(row)
                record(results)
                print(tag, index, mode, result["status"], result["cpu_seconds"], row.get("hits"), flush=True)
                if result["status"] == "ERROR":
                    raise RuntimeError((ROOT / result["log"]["path"]).read_text())
            if active:
                time.sleep(.5)
    finally:
        for child in active:
            child.poll(True)
    return results


def benchmark(modes):
    from ft1578_runtime import write

    directory = WORK / "bench"
    configure(directory)
    start_path = OUT / "STAGE1_START.json"
    if not start_path.exists():
        checkpoint("STAGE1_START", status="RUNNING", archive_comparisons=COMPARISONS,
                   free_bytes=free_disk(), cutoff_after_awake_seconds=6000)
    end = read(OUT / "START.json")["start_awake"] + 6000
    rows_path = WORK / "bench-progress.json"
    prior = read(rows_path) or []
    jobs = []
    for tag, index in COMPARISONS:
        pair, suite = archived(tag)
        for mode in modes:
            if mode == "profile" and (tag, index) not in {("en900", 13), ("en900", 18)}:
                continue
            if any((row["case"], row["index"], row["mode"]) == (tag, index, mode) for row in prior):
                continue
            cap = 420 if index < 16 else 95 if index < 18 else 125
            output = directory / f"{tag}-{index}-{mode}.json"
            args = start_args(pair, suite, output, index, cap)
            jobs.append((tag, index, mode, pair, args, cap))
    if "profile" in modes:
        jobs.sort(key=lambda job: (job[2] != "profile", job[1] != 13))
    run_jobs(jobs, end, lambda results: write(rows_path, prior + results))


if __name__ == "__main__":
    if sys.argv[1].isdigit():
        worker(*sys.argv[1:])
    else:
        environment(WORK / "tmp")
        interruptible()
        benchmark(sys.argv[1:])
