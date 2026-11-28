"""Check the portfolio against complete small key sets and a killed controller."""
from hashlib import sha256
from itertools import permutations
import json
from math import comb
from pathlib import Path
from random import Random
import resource
import select
import signal
import subprocess
import sys
from time import process_time

from ft1578_runtime import awake, pin, read, write
from jc1962_toys import toy_encode
from jl1966_cases import at_zero, pattern
from ra1941_model import subfactorial
import wf1995_portfolio as portfolio
import wf1995_run as run
from ws1993_toys import physical, sat, width


TOYS = 12
BASE_SEED = 1995000


def toy(i):
    rng = Random(BASE_SEED + i)
    n = 4 + i % 2
    space = 1 + i % 2
    m = 2 + i % (n - 1)
    if i % 3 == 2:
        # The common first glyph cannot carry two different crib labels.
        glyphs, prefixes = [[0], [0]], [[0], [space]]
    else:
        rows = [list(p) for p in permutations(range(n)) if width(p) == m]
        move = rng.choice(rows)
        reset = rng.sample(range(n), n)
        sites = rng.sample(range(1, n), space) + [0]
        if i % 3 == 0:
            plain = [[a, space, *rng.choices(range(space + 1), k=12)] for a in range(space + 1)]
            crib = plain
        else:
            plain = [[space, *rng.choices(range(space + 1), k=2)]]
            crib = [[space]]
        glyphs = toy_encode(sites, reset, move, plain)
        prefixes, _ = pattern(crib, space)
    return dict(n=n, width=[2, n], reader_count=space + 1, ciphertext=glyphs, pattern=prefixes)


def sizes_for(case):
    n = case["n"]
    return sorted(range(2, n + 1), key=lambda m: (comb(n, m) * subfactorial(m), m))


def child(directory, stop_after, deadline):
    written = 0
    for i in range(TOYS):
        if awake() >= deadline:
            raise TimeoutError("Awake limit during toy replay")
        case = at_zero(toy(i))
        sizes = sizes_for(case)
        path = directory / f"toy-{i}.json"
        state = portfolio.journal(path, dict(seed=BASE_SEED + i, sizes=sizes))
        while job := portfolio.next_slice(state["events"], sizes):
            if awake() >= deadline:
                raise TimeoutError("Awake limit during toy enumeration")
            keys = sorted(sat(dict(case, width=[job["m"]] * 2)))
            assert len(keys) == len(set(keys))
            state["events"].append(dict(job, status="EXHAUSTED" if keys else "KEYLESS", keys=keys))
            write(path, state)
            written += 1
            if written == stop_after:
                print("DURABLE_CHECKPOINT", flush=True)
                signal.pause()


def child_command(directory, stop_after, deadline):
    return [sys.executable, "-B", str(Path(__file__).resolve()), str(directory),
            str(stop_after), str(deadline)]


def terminate_after_checkpoint(directory, deadline):
    with subprocess.Popen(child_command(directory, 5, deadline), stdout=subprocess.PIPE,
                          text=True) as process:
        try:
            ready, _, _ = select.select([process.stdout], [], [], max(0, min(40, deadline - awake())))
            assert ready and process.stdout.readline().strip() == "DURABLE_CHECKPOINT"
        finally:
            process.kill()
            process.wait(timeout=10)
        assert process.returncode == -signal.SIGKILL


def digest(data):
    return sha256(json.dumps(data, separators=(",", ":"), sort_keys=True).encode()).hexdigest()


def test_doubling():
    sizes = [2, 3, 4]
    events = []
    expected = [(2, 4), (3, 4), (4, 4), (2, 8), (4, 8), (2, 16)]
    for (m, cap), status in zip(expected, ["CAPPED", "KEYLESS", "CAPPED",
                                          "CAPPED", "KEYLESS", "KEY"], strict=True):
        job = portfolio.next_slice(events, sizes)
        assert (job["m"], job["cpu_ceiling"]) == (m, cap)
        events.append(dict(job, status=status))
    assert portfolio.next_slice(events, sizes) is None
    return events


def audit(path, deadline):
    started = process_time()
    children_before = resource.getrusage(resource.RUSAGE_CHILDREN)
    directory = run.WORK / "portfolio" / "oracle"
    full, resumed = directory / "full", directory / "resumed"
    assert not full.exists() and not resumed.exists()
    doubling = test_doubling()
    subprocess.run(child_command(full, 0, deadline), check=True, timeout=max(1, min(55, deadline - awake())))
    terminate_after_checkpoint(resumed, deadline)
    interrupted_count = sum(len(read(file)["events"]) for file in resumed.glob("toy-*.json"))
    assert interrupted_count == 5
    subprocess.run(child_command(resumed, 0, deadline), check=True, timeout=max(1, min(55, deadline - awake())))
    rows = []
    for i in range(TOYS):
        if awake() >= deadline:
            raise TimeoutError("Awake limit during independent toy checking")
        source = at_zero(toy(i))
        name = f"toy-{i}.json"
        clean, recovered = read(full / name), read(resumed / name)
        assert clean == recovered and pin(full / name)["sha256"] == pin(resumed / name)["sha256"]
        keys = [key for event in clean["events"] for key in event["keys"]]
        free = sorted(sat(source))
        exact = sorted(physical(source))
        assert free == exact and digest(sorted(keys)) == digest(exact) and len(keys) == len(free)
        rows.append(dict(seed=BASE_SEED + i, cards=source["n"], legal_keys=len(keys),
                         keys_by_size={str(row["m"]): len(row["keys"]) for row in clean["events"]},
                         exact_set_sha256=digest(free), verdict_stream_sha256=pin(full / name)["sha256"]))
    assert any(row["legal_keys"] == 0 for row in rows)
    assert any(sum(count > 0 for count in row["keys_by_size"].values()) > 1 for row in rows)
    smoke = directory / "guarded-first-key.json"
    write(smoke, toy(0))
    result = portfolio.solve_cases({"toy": smoke}, sizes_for(toy(0)), 20, deadline,
                                   directory / "guarded")["toy"]
    assert result["status"] == "KEY" and result["witness_count"] == 1
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = (process_time() - started + children.ru_utime - children_before.ru_utime
           + children.ru_stime - children_before.ru_stime)
    write(path, dict(status="PASS", cases=rows, exact_keys=sum(row["legal_keys"] for row in rows),
                     identical_resumed_streams=TOYS, killed_after_committed_events=interrupted_count,
                     doubling_trace=doubling, guarded_first_key=result, process_cpu_seconds=round(cpu, 6)))


if __name__ == "__main__":
    directory, stop, wall_end = sys.argv[1:]
    child(Path(directory), int(stop), float(wall_end))
