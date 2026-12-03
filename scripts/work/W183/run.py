"""W183 primary screen and independent replay; run with python3 -B."""

import argparse
import csv
import hashlib
import itertools
import json
import math
import os
import random
import resource
import subprocess
import time
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
SRC = Path(__file__).resolve().parent
BULK = ROOT / "generated/work_W183"
RESULTS = BULK / "replay" if os.environ.get("W183_REPLAY") == "1" else ROOT / "results/work/W183"
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4")
PANELS_LONG = {name: ("east" if name[0] == "E" else "west") + name[1] for name in PANELS}
ASCII32 = (0, *range(33, 59))
SEED = 183_120_326


@dataclass(frozen=True, order=True)
class Window:
    panel: str
    lo: int
    hi: int
    labels: tuple


@dataclass(frozen=True)
class Job:
    size: int
    labels: tuple
    start: int
    events: tuple


def utc():
    return subprocess.check_output(("date", "-u", "+%Y-%m-%dT%H:%M:%SZ"), text=True).strip()


def cpu():
    own = resource.getrusage(resource.RUSAGE_SELF)
    child = resource.getrusage(resource.RUSAGE_CHILDREN)
    return own.ru_utime + own.ru_stime + child.ru_utime + child.ru_stime


def save(name, value):
    payload = (json.dumps(value, separators=(",", ":")) + "\n").encode()
    if len(payload) >= 1024**2:
        raise ValueError(f"oversized result {name}")
    with (RESULTS / name).open("xb") as handle:
        handle.write(payload)


def sha_bytes(blob):
    return hashlib.sha256(blob).hexdigest()


def json_bodies():
    raw = json.loads((ROOT / "data/derived/messages.json").read_text())["messages"]
    result = {}
    for ordinal, name in enumerate(PANELS):
        panel = raw[PANELS_LONG[name]]
        assert ordinal == panel["engine_id"]
        values = []
        used = set()
        for i, trigram in enumerate(panel["trigrams"]):
            coordinates = tuple(map(tuple, trigram["coordinates"]))
            assert not used.intersection(coordinates) and len(set(coordinates)) == 3
            used.update(coordinates)
            digits = [panel["rows"][r][c] for r, c in coordinates]
            value = digits[0] * 25 + digits[1] * 5 + digits[2]
            assert i == trigram["index"] and digits == trigram["digits"] and value == trigram["value"]
            values.append(value)
        assert used == {(r, c) for r, row in enumerate(panel["rows"]) for c, _ in enumerate(row)}
        assert values == panel["values"]
        result[name] = tuple(values[1:])
    return result


def csv_bodies():
    ids = {long: name for name, long in PANELS_LONG.items()}
    data = defaultdict(list)
    with (ROOT / "data/derived/trigrams.csv").open(newline="") as handle:
        for cell in csv.DictReader(handle):
            if cell["message"] in ids:
                value = int(cell["digits_base5"], 5)
                assert value == int(cell["value"])
                data[ids[cell["message"]]].append((int(cell["index"]), value))
    bodies = {}
    for panel in PANELS:
        cells = sorted(data[panel])
        assert [index for index, _ in cells] == list(range(len(cells)))
        bodies[panel] = tuple(value for _, value in cells[1:])
    return bodies


def historic_windows(bodies):
    selected = set()
    for panel, body in bodies.items():
        last, returns = {}, []
        for i, label in enumerate(body):
            if label in last:
                returns.append((last[label], i + 1, label))
            last[label] = i
        for (lo1, hi1, a), (lo2, hi2, b) in itertools.combinations(returns, 2):
            lo, hi = min(lo1, lo2), max(hi1, hi2)
            if a != b and hi - lo <= 12:
                selected.add(Window(panel, lo, hi, tuple(sorted((a, b)))))
    return sorted(selected)


def alternate_windows(bodies):
    selected = []
    for panel, body in bodies.items():
        for lo in range(len(body)):
            for hi in range(lo + 2, min(len(body), lo + 12) + 1):
                locations = defaultdict(list)
                for t in range(lo, hi):
                    locations[body[t]].append(t)
                for a, b in itertools.combinations(sorted(locations), 2):
                    p, q = locations[a], locations[b]
                    ends = itertools.product(zip(p, p[1:]), zip(q, q[1:]))
                    if any(min(i, k) == lo and max(j, l) + 1 == hi for (i, j), (k, l) in ends):
                        selected.append(Window(panel, lo, hi, (a, b)))
    return sorted(selected)


def eligible_pairs(windows):
    return [
        (i, j)
        for (i, a), (j, b) in itertools.combinations(enumerate(windows), 2)
        if a.panel == b.panel
        and len(set(a.labels).intersection(b.labels)) == 1
        and min(a.hi, b.hi) - max(a.lo, b.lo) >= 4
    ]


def make_job(size, body, windows, domains, *, full_union=False, bounds=None):
    labels = tuple(sorted(set().union(*(w.labels for w in windows))))
    lo, hi = bounds or (min(w.lo for w in windows), max(w.hi for w in windows))
    events = []
    for i in range(lo, hi):
        active = set(labels) if full_union else set().union(*(w.labels for w in windows if w.lo <= i < w.hi))
        mask = sum(1 << j for j, v in enumerate(labels) if v in active)
        observed = labels.index(body[i]) if body[i] in active else -1
        events.append((mask, observed, domains[i]))
    return Job(size, labels, lo, tuple(events))


def ascii_domains(body):
    # The alphabet excludes 1. Its intersection on a double is empty.
    return tuple(() if t and value == body[t - 1] else ASCII32 for t, value in enumerate(body))


def build():
    BULK.mkdir(parents=True, exist_ok=True)
    RESULTS.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, TMPDIR=str(BULK))
    for name in ("reach", "audit"):
        subprocess.run(
            ("c++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-Werror", "-pedantic",
             str(SRC / f"{name}.cpp"), "-o", str(BULK / name)),
            check=True, env=env,
        )


def batch(exe, jobs, batch_ms, case_ms):
    start = cpu()
    lines = [f"{len(jobs)} {batch_ms} {case_ms}"]
    for job in jobs:
        lines.append(f"{job.size} {len(job.labels)} {len(job.events)}")
        lines.extend(" ".join(map(str, (mask, letter, len(ranks), *ranks))) for mask, letter, ranks in job.events)
    run = subprocess.run((BULK / exe,), input="\n".join(lines) + "\n", text=True, capture_output=True, check=True)
    results = []
    for line in run.stdout.splitlines():
        status, stop, count, *rest = line.split()
        count = int(count)
        numbers = iter(map(int, rest))
        layers = [[next(numbers), f"{next(numbers):016x}"] for _ in range(count)]
        out = {"status": status, "index": int(stop), "layers": layers}
        if status == "Y" and exe == "reach":
            out["trace"] = list(zip(numbers, numbers))
            assert len(out["trace"]) == count
        else:
            assert next(numbers, None) is None
        results.append(out)
    assert len(results) == len(jobs)
    return results, round(cpu() - start, 6)


def agree(producer, audit):
    a, b = producer["layers"], audit["layers"]
    assert a[:len(b)] == b[:len(a)]
    if "C" in (producer["status"], audit["status"]):
        return False
    assert (producer["status"], producer["index"]) == (audit["status"], audit["index"])
    return True


def replay(job, output):
    """Lift an existential witness to an explicit physical deck with named tokens."""
    if output["status"] != "Y":
        return
    deck, named = list(range(job.size)), {}
    for (mask, observed, choices), (rank, encoded) in zip(job.events, output["trace"]):
        assert rank in choices
        active = {}
        for j in range(len(job.labels)):
            pos = encoded % (job.size + 1) - 1
            encoded //= job.size + 1
            assert (pos >= 0) == bool(mask & (1 << j))
            if pos >= 0:
                token = deck[pos]
                assert named.setdefault(j, token) == token
                active[token] = j
        assert not encoded and len(active) == bin(mask).count("1")
        assert len(set(named.values())) == len(named)
        assert active.get(deck[rank], -1) == observed
        deck = [deck[-1], *reversed(deck[:rank + 1]), *deck[rank + 1:-1]] if rank < job.size - 1 else [deck[0], *reversed(deck[1:])]


def physical(deck, q):
    emitted = deck[q]
    turned = deck[:q + 1][::-1] + deck[q + 1:]
    return emitted, turned[-1:] + turned[:-1]


def packet(deck, ranks):
    observed = []
    for q in ranks:
        symbol, deck = physical(deck, q)
        observed.append(symbol)
    return tuple(observed)


def physical_tiny(size, choices, masks):
    """Enumerate full deck permutations and all physical rank sequences."""
    support = [set() for _ in masks]
    lookup = [{sym: sym if mask & (1 << sym) else 3 for sym in range(size)}
              for schedule in masks for mask in schedule]
    length = len(masks[0])
    to_index = [4 ** step for step in range(length)]
    transitions = {
        deck: [physical(deck, q) for q in choices]
        for deck in itertools.permutations(range(size))
    }

    def walk(deck, t, offset_code, fixed_code):
        for symbol, updated in transitions[deck]:
            a = offset_code + lookup[t][symbol] * to_index[t]
            b = fixed_code + lookup[length + t][symbol] * to_index[t]
            if t + 1 == length:
                support[0].add(a)
                support[1].add(b)
            else:
                walk(updated, t + 1, a, b)

    for deck in transitions:
        walk(deck, 0, 0, 0)
    return support


def tiny_jobs():
    details, jobs, expected = [], [], []
    for n, choices in ((5, (0, 2, 4)), (6, (0, 2, 3, 5))):
        for style, masks in (("offset", (3, 7, 7, 7, 7, 6)), ("coincident", (7, 7, 7, 7))):
            menus = (masks, (7,) * len(masks))
            oracle = physical_tiny(n, choices, menus)
            counts = []
            for schedule, accepts in zip(menus, oracle):
                count = 0
                for word in itertools.product(range(4), repeat=len(masks)):
                    if any(v != 3 and not mask & (1 << v) for v, mask in zip(word, schedule)):
                        continue
                    code = sum(v * 4 ** t for t, v in enumerate(word))
                    count += 1
                    jobs.append(Job(n, (0, 1, 2), 0, tuple(
                        (mask, -1 if v == 3 else v, choices) for mask, v in zip(schedule, word))))
                    expected.append(code in accepts)
                counts.append({"tested": count, "feasible": len(accepts)})
            details.append({"cards": n, "ranks": choices, "style": style,
                            "physical_traces": math.factorial(n) * len(choices) ** len(masks),
                            "counts_moving_and_fixed": counts})
    return jobs, expected, details


def scale_jobs():
    rng = random.Random(SEED)
    jobs, wanted, samples = [], [], []
    for index in range(8):
        x = rng.randint(33, 50)
        y = rng.randint(x + 2, 58)
        offset = 32 + 19 * index
        deck = tuple(rng.sample(range(83), 83))
        outside = [rng.choice(ASCII32) for _ in range(256 - 14)]
        prefix, suffix = outside[:offset], outside[offset:]
        for arm in ("positive", "alias"):
            z = x + 1 if arm == "positive" else x
            ranks = prefix + [x] * 4 + [y] * 6 + [z] * 4 + suffix
            first = packet(deck, ranks)
            body = first
            a, shared, b = (body[offset + i] for i in (0, 4, 10))
            if arm == "alias":
                assert a == b
                b = next(v for v in range(83) if v not in first[offset:offset + 14])
                revised_deck = tuple(b if v == a else a if v == b else v for v in deck)
                second = packet(revised_deck, ranks)
                cut = offset + 9
                body = first[:cut] + second[cut:]
                assert first[offset + 4:cut] == second[offset + 4:cut]
            assert len({a, shared, b}) == 3
            left = Window("control", offset, offset + 9, tuple(sorted((a, shared))))
            right = Window("control", offset + 4, offset + 13, tuple(sorted((shared, b))))
            assert left in historic_windows({"control": body}) and right in historic_windows({"control": body})
            assert not any(a == b for a, b in zip(body, body[1:]))
            domains = tuple((q,) for q in ranks)
            menus = [("known", domains, True if arm == "positive" else False)]
            if arm == "alias":
                menus.append(("ASCII32", ascii_domains(body), None))
            for menu, dom, verdict in menus:
                for subset, full in (((left,), False), ((right,), False), ((left, right), False), ((left, right), True)):
                    jobs.append(make_job(83, body, subset, dom, full_union=full))
                wanted.extend([True, True, verdict, verdict])
                samples.append({"index": index, "arm": arm, "menu": menu, "offset": offset,
                                "ranks_xyz": [x, y, z], "labels": [a, shared, b],
                                "union_observations": body[offset:offset + 13]})
    return jobs, wanted, samples


def controls():
    start, begun = cpu(), utc()
    tiny, expected, tiny_details = tiny_jobs()
    physical_jobs, physical_expected, samples = scale_jobs()
    cases = tiny + physical_jobs
    outcomes, producer_cpu = batch("reach", cases, 120_000, 6_000)
    audits, audit_cpu = batch("audit", cases, 120_000, 6_000)
    for job, actual, check, accept in zip(cases, outcomes, audits, expected + physical_expected):
        assert agree(actual, check)
        if accept is not None:
            assert (actual["status"] == "Y") == accept
        replay(job, actual)
    for idx, sample in enumerate(samples):
        sample["outcomes_left_right_join_full"] = [
            result["status"] for result in outcomes[len(tiny) + 4 * idx:len(tiny) + 4 * idx + 4]
        ]
    fast, _ = batch("reach", cases[-1:], 0, 0)
    checked, _ = batch("audit", cases[-1:], 0, 0)
    assert all(row == {"status": "C", "index": 0, "layers": []} for row in fast + checked)
    save("controls.json", {"started_utc": begun, "finished_utc": utc(), "tiny_cases": len(tiny),
                           "tiny": tiny_details, "seed": SEED, "physical": samples,
                           "producer_cpu_s": producer_cpu, "audit_cpu_s": audit_cpu,
                           "total_cpu_s": round(cpu() - start, 6), "forced_cap": "UNKNOWN"})
    print(f"Controls passed: {len(tiny)} tiny cases and {len(physical_jobs)} 83-card jobs", flush=True)


def primary():
    assert (RESULTS / "controls.json").is_file()
    start, begun = cpu(), utc()
    bodies, independent_bodies = json_bodies(), csv_bodies()
    assert bodies == independent_bodies and sum(map(len, bodies.values())) == 914
    windows = historic_windows(bodies)
    other = alternate_windows(independent_bodies)
    assert windows == other and len(windows) == 47
    pairs = eligible_pairs(windows)
    alternate_pairs = []
    for i, a in enumerate(other):
        for j, b in enumerate(other[:i]):
            shared = [label for label in a.labels if label in b.labels]
            common_times = set(range(a.lo, a.hi)).intersection(range(b.lo, b.hi))
            if a.panel == b.panel and len(shared) == 1 and len(common_times) >= 4:
                alternate_pairs.append((j, i))
    assert pairs == sorted(alternate_pairs)
    jobs = eye_jobs(bodies, windows, pairs)
    alternate = eye_jobs(independent_bodies, other, sorted(alternate_pairs))
    assert jobs == alternate
    print(f"Primary menu: {len(windows)} windows and {len(pairs)} eligible pairs", flush=True)
    outcomes, producer_cpu = batch("reach", jobs, 360_000, 12_000)
    audits, audit_cpu = batch("audit", alternate, 360_000, 12_000)
    for job, actual, check in zip(jobs, outcomes, audits):
        actual["independent_match"] = agree(actual, check)
        replay(job, actual)
    pairs_rows = []
    for index, (i, j) in enumerate(pairs):
        pos = len(windows) + 2 * index
        a, b = windows[i], windows[j]
        pairs_rows.append({"windows": [i, j], "panel": a.panel, "union": [min(a.lo, b.lo), max(a.hi, b.hi)],
                           "overlap": [max(a.lo, b.lo), min(a.hi, b.hi)], "labels": jobs[pos].labels,
                           "join": outcomes[pos], "full_union": outcomes[pos + 1],
                           "independent_join": audits[pos], "independent_full_union": audits[pos + 1]})
    independent_rows = [dict(window=vars(w), result=result, audit=audit)
                        for w, result, audit in zip(windows, outcomes, audits)]
    save("primary.json", {"started_utc": begun, "finished_utc": utc(), "body_lengths": {p: len(v) for p, v in bodies.items()},
                          "first_eight_sha256": sha_bytes(json.dumps(bodies, separators=(",", ":")).encode()),
                          "independent": independent_rows, "pairs": pairs_rows,
                          "producer_cpu_s": producer_cpu, "audit_cpu_s": audit_cpu,
                          "total_cpu_s": round(cpu() - start, 6)})
    print("Independent windows:", Counter(out["status"] for out in outcomes[:len(windows)]), flush=True)
    for name in ("join", "full_union"):
        print(name, Counter(row[name]["status"] for row in pairs_rows),
              "audited", sum(row[name]["independent_match"] for row in pairs_rows), flush=True)


def eye_jobs(bodies, windows, pairs):
    domains = {panel: ascii_domains(body) for panel, body in bodies.items()}
    jobs = [make_job(83, bodies[w.panel], (w,), domains[w.panel]) for w in windows]
    for i, j in pairs:
        a, b = windows[i], windows[j]
        for full in (False, True):
            jobs.append(make_job(83, bodies[a.panel], (a, b), domains[a.panel], full_union=full))
    return jobs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("build", "controls", "primary"))
    phase = parser.parse_args().phase
    globals()[phase]()


if __name__ == "__main__":
    main()
