"""Verify sealed core bounds, tabulate owned workers, and retain replay inputs."""
from collections import Counter
from functools import lru_cache
import json
from pathlib import Path
import shutil

from ft1578_runtime import ROOT, awake, pin, read, utc, verify, write

WORK = ROOT / "generated/exacthit57_1708"
OUT = ROOT / "results/exacthit57_1708_20261123"


def mask(group):
    return sum(1 << row for row in group)


def cores_bound(cores):
    """Independently check how many distinct rows every hitting set needs."""
    if 0 in cores:
        return dict(hard_contradiction=True, exact_minimum=None)
    keep = []
    for core in sorted(set(cores), key=lambda c: (c.bit_count(), c)):
        if not any(c & core == c for c in keep):
            keep.append(core)
    end = awake() + 2
    visits = 0

    @lru_cache(maxsize=50000)
    def fits(remaining, k):
        nonlocal visits
        visits += 1
        if visits % 128 == 0 and awake() >= end:
            raise TimeoutError
        if not remaining:
            return True
        if not k:
            return False
        # Every pairwise disjoint core requires its own released row.
        used = disjoint = 0
        for core in remaining:
            if not core & used:
                disjoint += 1
                used |= core
                if disjoint > k:
                    return False
        chosen = remaining[0]
        possible = []
        while chosen:
            row = chosen & -chosen
            chosen ^= row
            missed = tuple(c for c in remaining if not c & row)
            possible.append(missed)
        return any(fits(missed, k-1) for missed in sorted(possible, key=len))

    width = 0
    for core in keep:
        width |= core
    lower = 0
    while lower <= width.bit_count():
        try:
            if fits(tuple(keep), lower):
                return dict(hard_contradiction=False, exact_minimum=lower, lower_bound=lower)
        except TimeoutError:
            return dict(hard_contradiction=False, exact_minimum=None, lower_bound=lower)
        lower += 1
    raise AssertionError("Releasing all rows must hit every nonempty core")


def checked(run):
    if not run.get("journal"):
        return dict(label=run["label"], status=run["status"])
    data = ROOT / run["journal"]["path"]
    verify(run["journal"], data)
    known, tried, unsat_b, replay = set(), set(), [], []
    for line in data.read_text().splitlines(keepends=True):
        if not line.endswith("\n"):
            continue
        event = json.loads(line)
        if event["arm"] == "seed":
            known.update(mask(c) for c in event["cores"])
        if event["arm"] == "A" and "released" in event:
            picked = mask(event["released"])
            assert picked not in tried and all(core & picked for core in known)
            tried.add(picked)
            if "core" in event:
                new = mask(event["core"])
                assert not new & picked and new not in known
                known.add(new)
        if event["arm"] == "B" and event["status"] == "UNSAT":
            unsat_b.append(event["bound"])
        if "independent" in event:
            sig = event["independent"]
            assert sig["forward"] and sig["backward"] and sig["legal"] and sig["messages"] == 9
            replay.append(sig["letters"])
    floor = cores_bound(known)
    if not floor["hard_contradiction"] and floor["exact_minimum"] is not None:
        assert max(floor["lower_bound"], max(unsat_b, default=-1)+1) >= run["lower_bound"]
    if run["status"] == "CERTIFIED":
        assert replay == [1027]
    return dict(label=run["label"], status=run["status"], worker_reported_minimum=run["lower_bound"],
                core_floor=floor, bounded_unsat=unsat_b, distinct_candidate_sets=len(tried),
                core_count=len(known), independent_replays=len(replay))


def close():
    start = read(OUT / "START.json")
    seal = {}
    for stage in ("1", "1_DIVERSE", "1_FIXED_TRANSPORT", "3", "4", "5"):
        result = read(OUT / f"STAGE{stage}.json")
        if result:
            seal[str(stage)] = [checked(trial) for trial in result.get("trials", [])]
    write(OUT / "VERIFICATION.json", dict(status="PASS", stages=seal))

    workers = []
    for path in sorted(WORK.glob("eh1708_*.timing.json")):
        raw = read(path)
        assert raw["reaped"]
        if raw["peak_sampled_threads"] > 1:
            recovery = read(OUT / "STAGE3_RESUME.json")
            assert raw["label"] == "fresh-inputs" and raw == recovery["timing"]
        workers.append(raw)
    assert workers
    resources = dict(utc=utc(), awake_seconds=awake()-start["start_awake"],
                     workers=len(workers), cpu_seconds=sum(item["cpu_seconds"] for item in workers),
                     worker_awake_seconds=sum(item["awake_seconds"] for item in workers),
                     peak_bytes=max(item["peak_rss_bytes"] for item in workers),
                     peak_sampled_threads=max(item["peak_sampled_threads"] for item in workers),
                     peak_search_threads=max(item["peak_sampled_threads"] for item in workers
                                             if item["script"] == "eh1708_solver.py"),
                     multi_thread_samples=[item["label"] for item in workers
                                           if item["peak_sampled_threads"] > 1],
                     watchdogs=dict(Counter(item["watchdog"] or "none" for item in workers)),
                     workers_detail=workers)
    write(OUT / "RESOURCES.json", resources)

    # All paths here are generated solely by this step. Keep the copied input
    # pins, source, sealed evaluator data, decisions, and contradiction journals.
    removed, kept = [], []
    for path in sorted(WORK.glob("eh1708_*")):
        if path.name == "eh1708_tmp":
            shutil.rmtree(path)
            continue
        if not path.is_file():
            continue
        if (path.name.endswith((".log", ".prefix", ".npz", ".observation.json",
                                ".expansions.jsonl", ".texts.jsonl", ".timing.json",
                                ".native.root.json")) or ".result.root.json" in path.name
                or path.name.startswith(("eh1708_reg.", "eh1708_tiny-audit."))):
            removed.append(pin(path))
            path.unlink()
        else:
            kept.append(pin(path))
    write(OUT / "RETENTION.json", dict(utc=utc(), kept=kept, removed=removed,
                                      kept_bytes=sum(item["bytes"] for item in kept),
                                      removed_bytes=sum(item["bytes"] for item in removed),
                                      directory=str(WORK.relative_to(ROOT)),
                                      regeneration=dict(archived="eh1708_run.py 0",
                                                        fresh="eh1708_inputs.py fresh <receipt>",
                                                        search="eh1708_run.py 3 <published-freeze-commit>"),
                                      retention="Packets, roots, first choices, all cores, sealed results and evaluator files"))
    print(f"{resources['workers']} workers, {resources['cpu_seconds']:.2f} CPU seconds, "
          f"{resources['peak_bytes']/(1 << 30):.2f} GiB peak, {len(kept)} retained files")


if __name__ == "__main__":
    close()
