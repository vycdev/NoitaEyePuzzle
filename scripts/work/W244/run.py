"""Replay W225 controls, then run the frozen W244 transposition key sweeps."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import random
import resource
import sys
from time import process_time

from graph import FORK, READERS, classify, orbit_pairs, support, verify
from census import forward_horizon
from extended import physical_extinction
from horizons import horizon_certificate, initial_mask, move_tables


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W244"
PRIOR = ROOT / "results/work/W225"
NOTE = ROOT / "notes/work/WORK_W244.md"
CONTROLS = ("CENSUS_N5.json", "CENSUS_N6_TRANSPOSITIONS.json", "LATE_FIRST.json")
SEED_BASE = 24420261204
KEYS_PER_SIZE = 24_000
CPU_SECONDS = 1_200


def load(path):
    return json.loads(path.read_bytes())


def write(name, result):
    path = OUT / name
    body = (json.dumps(result, sort_keys=True, indent=2) + "\n").encode()
    assert len(body) < 1024**2
    with path.open("xb") as output:
        output.write(body)


def protocol():
    scripts = [Path(__file__), Path(__file__).with_name("graph.py")]
    w225 = ROOT / "scripts/work/W225"
    scripts += [w225 / f"{name}.py" for name in ("horizons", "census", "extended", "replay", "run", "predict")]
    inputs = scripts + [PRIOR / name for name in CONTROLS]
    fixed_text = NOTE.read_text().split("## Test as fixed before running\n", 1)[1].split("\n## What was run\n", 1)[0]
    return {
        "protocol_sha256": sha256(fixed_text.encode()).hexdigest(),
        "files_sha256": {str(path.relative_to(ROOT)): sha256(path.read_bytes()).hexdigest() for path in inputs},
        "seed_base": SEED_BASE, "keys_per_size": KEYS_PER_SIZE, "cpu_seconds": CPU_SECONDS,
        "python": sys.version.split()[0], "readers": READERS, "fork": FORK,
    }


def legal_row(row, reader):
    return all(row[site] != reader for site in READERS)


def swap_row(row, pair):
    first, second = pair
    swapped = list(row)
    swapped[first], swapped[second] = swapped[second], swapped[first]
    return tuple(swapped)


def legal_fork(actions):
    n = len(actions[0])
    return (len(support(*actions[:2])) == 2 and
            all(sorted(row) == list(range(n)) and legal_row(row, reader) for row, reader in zip(actions, READERS)))


def normalize_fork(actions, fork):
    letters = (*fork, next(c for c in range(3) if c not in fork))
    new_to_old = list(range(len(actions[0])))
    for new, old in enumerate(letters):
        new_to_old[READERS[new]] = READERS[old]
    old_to_new = [new_to_old.index(i) for i in range(len(new_to_old))]
    return tuple(tuple(old_to_new[row[site]] for site in new_to_old) for row in (actions[c] for c in letters))


def compare_w225(actions, fork, expected_first, expected_last):
    initial = initial_mask(actions, fork)
    tables = move_tables(actions, READERS)
    first, depth = forward_horizon(initial, tables)
    archive = horizon_certificate(initial, tables)
    assert first == expected_first
    assert depth == archive["last_depth"] == (None if expected_last is None else expected_last - 1)
    result = verify(actions, fork)
    assert result["last_lag"] == expected_last
    assert (len(result["first"]["word"]) if result["first"] else None) == expected_first
    result["w225"] = archive
    return result


def controls():
    n5 = load(PRIOR / CONTROLS[0])["representatives"]["8"]
    n6 = load(PRIOR / CONTROLS[1])["data"]["latest_return"]
    results = {}
    for n, fixture, fork, lag in ((5, n5, tuple(n5["fork"]), 8), (6, n6, FORK, 11)):
        actions = tuple(map(tuple, fixture["actions"]))
        result = compare_w225(actions, fork, 1, lag)
        observed = {row["word"] for row in result["physical"]}
        assert observed == {word for row in fixture["terminal"]["classes"] for word in row["words"]}
        normalized = normalize_fork(actions, fork)
        assert legal_fork(normalized)
        normalized_result = verify(normalized, pair_result=classify(normalized))
        assert normalized_result["last_lag"] == lag
        results[f"N{n}_maximum"] = {"archived": result, "fixed_fork": normalized_result}
    n6_actions = tuple(map(tuple, n6["actions"]))
    lag, _, risk, events = physical_extinction(n6_actions, 3 * 6 - 5)
    assert (lag, risk, events) == (11, n6["physical_prefix_risk"], n6["physical_prefix_events"])

    shift = tuple((i + 1) % 7 for i in range(7))
    immediate = (shift, swap_row(shift, (1, 3)), swap_row(shift, (3, 5)))
    rotation = tuple(tuple((i + step) % 7 for i in range(7)) for step in (1, 3, 5))
    results["immediate"] = compare_w225(immediate, FORK, 1, 1)
    assert verify(immediate, pair_result=classify(immediate))["last_lag"] == 1
    results["no_return"] = compare_w225(rotation, FORK, None, None)
    for n, fixture in load(PRIOR / CONTROLS[2])["data"].items():
        actions = tuple(map(tuple, fixture["actions"]))
        assert not legal_fork(actions)
        results[f"late_first_N{n}"] = compare_w225(actions, FORK, int(n) - 2, None)
        assert results[f"late_first_N{n}"]["first"]["word"] == fixture["certificate"]["first_word"]
    return results, n6_actions


def insert_site(row, old_site):
    fresh = len(row)
    expanded = list(row) + [row[old_site]]
    expanded[old_site] = fresh
    return tuple(expanded)


def histogram_label(lag):
    return str(lag) if lag is not None else "unbounded"


def insertion_sweep(actions):
    counts = Counter()
    histogram = Counter()
    retained = []
    representatives = {}
    for edges in product(range(len(actions[0])), repeat=3):
        expanded = tuple(insert_site(row, site) for row, site in zip(actions, edges))
        counts["total"] += 1
        fork_ok = len(support(*expanded[:2])) == 2
        no_double = all(legal_row(row, reader) for row, reader in zip(expanded, READERS))
        counts[f"fork_{fork_ok}_no_double_{no_double}"] += 1
        if not (fork_ok and no_double):
            continue
        assert legal_fork(expanded)
        computed = classify(expanded)
        verified = verify(expanded, pair_result=computed)
        label = histogram_label(verified["last_lag"])
        histogram[label] += 1
        retained.append({"edges": edges, "last_lag": verified["last_lag"], "support_vertices": len(verified["graph"])})
        representatives.setdefault(label, verified)
    return {"counts": counts, "histogram": histogram, "retained": retained, "representatives": representatives}


def draw_key(n, rng, pair, attempts):
    while True:
        first = list(range(n))
        rng.shuffle(first)
        first = tuple(first)
        attempts["fork"] += 1
        second = swap_row(first, pair)
        if legal_row(first, READERS[0]) and legal_row(second, READERS[1]):
            break
    while True:
        third = list(range(n))
        rng.shuffle(third)
        attempts["third"] += 1
        if legal_row(third, READERS[2]):
            return first, second, tuple(third)


def key_stream(n):
    rng = random.Random(SEED_BASE + n)
    orbits = orbit_pairs(n)
    per_orbit = {str(pair): Counter() for pair in orbits}
    histogram, attempts = Counter(), Counter()
    digest = sha256()
    seen = set()
    reread = 0
    largest = 0
    max_case = cyclic_case = None
    counterexamples = []
    for index in range(KEYS_PER_SIZE):
        pair = orbits[index % len(orbits)]
        actions = draw_key(n, rng, pair, attempts)
        assert legal_fork(actions) and support(*actions[:2]) == pair
        computed = classify(actions)
        lag = computed[0]
        label = histogram_label(lag)
        histogram[label] += 1
        per_orbit[str(pair)][label] += 1
        packed = bytes(site for row in actions for site in row)
        digest.update(packed + bytes((lag or 0,)))
        seen.add(packed)

        if index < 32:
            verify(actions, pair_result=computed)
            reread += 1
        if lag is None and cyclic_case is None:
            cyclic_case = {"index": index, **verify(actions, pair_result=computed)}
        if lag is not None and lag > largest:
            largest = lag
            max_case = {"index": index, **verify(actions, pair_result=computed)}
        if lag is not None and lag > 2 * n - 1:
            counterexamples.append({"index": index, **verify(actions, pair_result=computed)})

    return {
        "n": n, "accepted": KEYS_PER_SIZE, "duplicates": KEYS_PER_SIZE - len(seen), "attempts": attempts,
        "histogram": histogram, "by_orbit": per_orbit, "stream_sha256": digest.hexdigest(),
        "first_physical_replays": reread, "maximum": max_case, "cycle": cyclic_case,
        "counterexamples": counterexamples,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "run"))
    parser.add_argument("utc", help="UTC time from date -u")
    args = parser.parse_args()
    started = process_time()
    frozen = OUT / "FREEZE.json"
    if args.stage == "freeze":
        write(frozen.name, {"utc": args.utc, "protocol": protocol()})
        return

    assert load(frozen)["protocol"] == json.loads(json.dumps(protocol()))
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_SECONDS, CPU_SECONDS))
    control_records, actions = controls()
    write("CONTROLS.json", {"utc_start": args.utc, "cpu_seconds": process_time() - started, "controls": control_records})
    insertion = insertion_sweep(actions)
    write("INSERTION.json", insertion)
    print("Insertion", dict(insertion["histogram"]), flush=True)
    for n in (7, 8, 9, 10):
        stream_started = process_time()
        result = key_stream(n)
        write(f"STREAM_N{n}.json", {**result, "cpu_seconds": process_time() - stream_started})
        print(f"N={n}", dict(result["histogram"]), flush=True)
    write("COMPLETE.json", {"utc_start": args.utc, "cpu_seconds": process_time() - started,
                            "freeze_sha256": sha256(frozen.read_bytes()).hexdigest()})


if __name__ == "__main__":
    main()
