"""Exact rank-word witnesses for full fixed-membership W183 components."""

import argparse
import itertools
import json
import math
import os
import subprocess
from collections import Counter, defaultdict

import followups
import run as core


def build():
    env = dict(os.environ, TMPDIR=str(core.BULK))
    for name in ("action", "four_layers"):
        subprocess.run(("c++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-Werror", "-pedantic",
                        str(core.SRC / f"{name}.cpp"), "-o", str(core.BULK / name)), check=True, env=env)


def action_batch(jobs, batch_ms=360_000, case_ms=60_000, executable="action"):
    t0 = core.cpu()
    lines = [f"{len(jobs)} {batch_ms} {case_ms}"]
    for job in jobs:
        lines.append(f"{job.size} {len(job.labels)} {len(job.events)}")
        lines.extend(" ".join(map(str, (mask, letter, len(ranks), *ranks))) for mask, letter, ranks in job.events)
    process = subprocess.run((core.BULK / executable,), input="\n".join(lines) + "\n",
                             text=True, capture_output=True, check=True)
    out = []
    for row in process.stdout.splitlines():
        status, visits, furthest, memo, *actions = row.split()
        out.append({"status": status, "visits": int(visits), "furthest": int(furthest),
                    "memo": int(memo), "ranks": list(map(int, actions))})
    assert len(out) == len(jobs)
    return out, round(core.cpu() - t0, 6)


def literal_witness(job, result):
    if result["status"] != "Y":
        assert not result["ranks"]
        return
    deck, observed = tuple(range(job.size)), []
    assert len(result["ranks"]) == len(job.events)
    for rank, (_, _, menu) in zip(result["ranks"], job.events):
        assert rank in menu
        token, deck = core.physical(deck, rank)
        observed.append(token)
    names = {}
    for token, (_, symbol, _) in zip(observed, job.events):
        if symbol >= 0:
            assert names.setdefault(symbol, token) == token
    assert len(set(names.values())) == len(names)
    assert all(symbol != -1 or token not in names.values() for token, (_, symbol, _) in zip(observed, job.events))
    spare = set(range(job.size)) - set(observed)
    assert len(spare) >= len(job.labels) - len(names)


def tiny_words(n, menu):
    transitions = {
        deck: tuple(core.physical(deck, rank) for rank in menu)
        for deck in itertools.permutations(range(n))
    }
    accepted = set()

    def emit(deck, prefix):
        if len(prefix) == 5:
            accepted.add(prefix)
        else:
            for token, updated in transitions[deck]:
                emit(updated, (*prefix, min(token, 4)))

    for deck in transitions:
        emit(deck, ())
    return accepted


def fixed_job(n, word, labels, ranks):
    assert len(word) == len(ranks)
    events = tuple(((1 << len(labels)) - 1, labels.index(a) if a in labels else -1, r) for a, r in zip(word, ranks))
    return core.Job(n, labels, 0, events)


def physical_controls():
    # Fresh full physical decks from the established three-card construction.
    # Add the independently emitted clock label from offset+1 as a fourth track.
    import random

    seed = 183_120_327
    rng = random.Random(seed)
    meta, jobs, expectations = [], [], []
    for case in range(8):
        deck = tuple(rng.sample(range(83), 83))
        x = rng.randint(33, 50)
        y = rng.randint(x + 2, 58)
        prefix = tuple(rng.choice(core.ASCII32) for _ in range(24 + case))
        suffix = tuple(rng.choice(core.ASCII32) for _ in range(218 - case))
        for collision in (False, True):
            z = x if collision else x + 1
            selected = (x,) * 4 + (y,) * 6 + (z,) * 4
            ranks = prefix + selected + suffix
            assert len(ranks) == 256
            start = len(prefix)
            complete = core.packet(deck, ranks)
            word = complete[start:start + 13]
            a, clock, shared, b = (word[i] for i in (0, 1, 4, 10))
            if collision:
                assert a == b
                b = next(v for v in range(83) if v not in word)
                other = tuple(b if v == a else a if v == b else v for v in deck)
                partner_word = core.packet(other, ranks)[start:start + 13]
                word = word[:9] + partner_word[9:]
            labels = tuple(sorted((a, b, shared, clock)))
            assert len(set(labels)) == 4
            jobs.append(fixed_job(83, word, labels, tuple((q,) for q in selected[:13])))
            jobs.append(fixed_job(83, word, labels, (core.ASCII32,) * 13))
            expectations.extend((not collision, True if not collision else None))
            meta.append({"case": case, "collision": collision, "ranks_xyz": [x, y, z],
                         "labels": labels, "observed": word})
    return jobs, expectations, seed, meta


def controls():
    start, begun = core.cpu(), core.utc()
    jobs, expected, groups = [], [], []
    for n, menu in ((5, (0, 2, 4)), (6, (0, 2, 3, 5))):
        answers = tiny_words(n, menu)
        words = list(itertools.product(range(5), repeat=5))
        jobs.extend(fixed_job(n, w, (0, 1, 2, 3), (menu,) * 5) for w in words)
        expected.extend(w in answers for w in words)
        groups.append({"cards": n, "ranks": menu, "words": len(words), "feasible": len(answers),
                       "physical_traces": math.factorial(n) * len(menu) ** 5})
    tests, wanted, seed, meta = physical_controls()
    results, solver_cpu = action_batch(jobs + tests, 90_000, 6_000)
    sorted_check, sorted_cpu = core.batch("four_layers", jobs, 90_000, 6_000)
    for result, check, accept in zip(results, sorted_check, expected):
        assert (check["status"] == "Y") == accept and check["status"] == result["status"]
    for job, result, accept in zip(jobs + tests, results, expected + wanted):
        assert result["status"] in "YN"
        if accept is not None:
            assert (result["status"] == "Y") == accept
        literal_witness(job, result)
    for i, row in enumerate(meta):
        row["known_and_ASCII32_status"] = [r["status"] for r in results[len(jobs) + 2 * i: len(jobs) + 2 * i + 2]]
    core.save("component_controls.json", {"started_utc": begun, "finished_utc": core.utc(), "tiny": groups,
                                          "seed": seed, "controls": meta, "action_cpu_s": solver_cpu,
                                          "sorted_cpu_s": sorted_cpu, "total_cpu_s": round(core.cpu() - start, 6)})
    print(f"Component controls passed: {len(jobs)} tiny cases and {len(tests)} full-deck jobs", flush=True)


def graph_components(windows, pairs):
    connections = defaultdict(set)
    for i, j in pairs:
        connections[i].add(j)
        connections[j].add(i)
    remaining = set(connections)
    components = []
    while remaining:
        group, pending = set(), [min(remaining)]
        while pending:
            vertex = pending.pop()
            if vertex in group:
                continue
            group.add(vertex)
            pending.extend(connections[vertex] - group)
        remaining -= group
        picked = [windows[i] for i in sorted(group)]
        panels = {w.panel for w in picked}
        assert len(panels) == 1
        panel = panels.pop()
        lo, hi = min(w.lo for w in picked), max(w.hi for w in picked)
        labels = tuple(sorted(set().union(*(w.labels for w in picked))))
        components.append({"panel": panel, "hull": (lo, hi), "labels": labels, "windows": sorted(group)})
    return components


def components():
    assert (core.RESULTS / "component_controls.json").is_file()
    start, begun = core.cpu(), core.utc()
    primary, a, b, windows, pairs = followups.load_primary()
    menu = graph_components(windows, pairs)
    exact_primary = {(r["panel"], tuple(r["union"]), tuple(r["labels"])) for r in primary["pairs"]
                     if r["full_union"]["status"] == "Y" and r["full_union"]["independent_match"]}
    todo, audit_jobs, checked_rows = [], [], []
    for row in menu:
        panel, (lo, hi), labels = row["panel"], row["hull"], row["labels"]
        if (panel, (lo, hi), labels) in exact_primary:
            row["result"] = {"status": "Y", "via": "identical audited primary full-union case"}
            continue
        w = core.Window(panel, lo, hi, labels)
        todo.append(core.make_job(83, a[panel], (w,), core.ascii_domains(a[panel])))
        audit_jobs.append(core.make_job(83, b[panel], (w,), core.ascii_domains(b[panel])))
        checked_rows.append(row)
    assert todo == audit_jobs
    print(f"Components: {len(menu)} menus, {len(todo)} new label/extent cells", flush=True)
    out, action_cpu = action_batch(todo)
    negatives = []
    for row, job, audit_job, result in zip(checked_rows, todo, audit_jobs, out):
        literal_witness(job, result)
        row["result"] = result
        row["physically_replayed"] = result["status"] == "Y"
        if result["status"] == "N":
            negatives.append((row, audit_job))
    independent_cpu = 0
    for width, solver in ((3, "audit"), (4, "four_layers")):
        selected = [(r, j) for r, j in negatives if len(j.labels) == width]
        if not selected:
            continue
        checked, seconds = core.batch(solver, [j for _, j in selected], 180_000, 60_000)
        independent_cpu += seconds
        for (row, _), result in zip(selected, checked):
            assert result["status"] != "Y"
            row["negative_replay"] = result
    core.save("components.json", {"started_utc": begun, "finished_utc": core.utc(), "components": menu,
                                  "action_cpu_s": action_cpu, "negative_audit_cpu_s": independent_cpu,
                                  "total_cpu_s": round(core.cpu() - start, 6)})
    print("Component results:", Counter(r["result"]["status"] for r in menu), flush=True)


def rescue():
    assert (core.RESULTS / "component_controls.json").is_file()
    start, begun = core.cpu(), core.utc()
    whole = json.loads((core.RESULTS / "whole_bodies.json").read_text())
    _, a, b, _, _ = followups.load_primary()
    rows = [r for r in whole["cases"] if r["producer"]["status"] == "C"]
    tasks = []
    for row in rows:
        panel, labels = row["panel"], tuple(row["labels"])
        w = core.Window(panel, 0, len(a[panel]), labels)
        assert a[panel] == b[panel]
        tasks.append(core.make_job(83, b[panel], (w,), core.ascii_domains(b[panel])))
    out, action_cpu = action_batch(tasks, 180_000, 12_000)
    negatives, receipt = [], []
    for row, job, output in zip(rows, tasks, out):
        literal_witness(job, output)
        record = {"panel": row["panel"], "labels": row["labels"], "result": output}
        receipt.append(record)
        if output["status"] == "N":
            negatives.append((record, job))
    audit_cpu = 0
    if negatives:
        checks, audit_cpu = core.batch("audit", [j for _, j in negatives], 90_000, 30_000)
        for (record, _), check in zip(negatives, checks):
            assert check["status"] != "Y"
            record["negative_replay"] = check
    core.save("whole_body_action.json", {"started_utc": begun, "finished_utc": core.utc(), "cases": receipt,
                                        "action_cpu_s": action_cpu, "audit_cpu_s": audit_cpu,
                                        "total_cpu_s": round(core.cpu() - start, 6)})
    print("Whole-body action-route results:", Counter(r["result"]["status"] for r in receipt), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("build", "controls", "components", "rescue"))
    globals()[parser.parse_args().phase]()


if __name__ == "__main__":
    main()
