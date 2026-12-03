"""Check every emission identity inside each frozen overlap-component hull."""

import argparse
import itertools
import json
import os
import subprocess
from collections import Counter

import components
import followups
import run as core


def build():
    env = dict(os.environ, TMPDIR=str(core.BULK))
    common = ("c++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-Werror", "-pedantic")
    subprocess.run((*common, "-DW183_ACTION_MAX_LABELS=17", str(core.SRC / "action.cpp"),
                    "-o", str(core.BULK / "action_hull")), check=True, env=env)
    subprocess.run((*common, str(core.SRC / "literal_reverse.cpp"),
                    "-o", str(core.BULK / "literal_reverse")), check=True, env=env)


def pattern(word):
    lookup = {}
    return tuple(lookup.setdefault(v, len(lookup)) for v in word)


def controls():
    start, begun = core.cpu(), core.utc()
    jobs, expected, groups = [], [], []
    named = tuple(range(5))
    for n, menu in ((5, (0, 2, 4)), (6, (0, 2, 3, 5))):
        oracle = set()
        for rank_word in itertools.product(menu, repeat=5):
            symbols = core.packet(tuple(range(n)), rank_word)
            oracle.add(pattern(symbols))
        cells = list(itertools.product(named, repeat=5))
        jobs.extend(components.fixed_job(n, w, named, (menu,) * 5) for w in cells)
        truth = [pattern(w) in oracle for w in cells]
        expected.extend(truth)
        groups.append({"cards": n, "ranks": menu, "words": len(cells), "feasible": sum(truth),
                       "partition_orbit_states": len(oracle), "physical_action_words": len(menu) ** 5})
    forward, p_sec = components.action_batch(jobs, 60_000, 6_000, "action_hull")
    reverse, r_sec = components.action_batch(jobs, 60_000, 6_000, "literal_reverse")
    for job, answer, first, second in zip(jobs, expected, forward, reverse):
        assert first["status"] == second["status"] == ("Y" if answer else "N")
        components.literal_witness(job, first)
        components.literal_witness(job, second)
    core.save("hull_controls.json", {"started_utc": begun, "finished_utc": core.utc(), "tiny": groups,
                                     "forward_cpu_s": p_sec, "reverse_cpu_s": r_sec,
                                     "total_cpu_s": round(core.cpu() - start, 6)})
    print(f"Complete-label controls passed: {len(jobs)} cases", flush=True)


def hulls():
    assert (core.RESULTS / "hull_controls.json").is_file()
    start, begun = core.cpu(), core.utc()
    expected = json.loads((core.RESULTS / "components.json").read_text())["components"]
    _, a, b, windows, pairs = followups.load_primary()
    groups = components.graph_components(windows, pairs)
    assert [r["hull"] for r in expected] == [list(r["hull"]) for r in groups]
    menus = []
    for bodies in (a, b):
        jobs = []
        for group in groups:
            panel, (lo, hi) = group["panel"], group["hull"]
            body = bodies[panel]
            labels = tuple(sorted(set(body[lo:hi])))
            assert set(group["labels"]) <= set(labels)
            w = core.Window(panel, lo, hi, labels)
            jobs.append(core.make_job(83, body, (w,), core.ascii_domains(body)))
        menus.append(jobs)
    assert menus[0] == menus[1]
    forward, p_sec = components.action_batch(menus[0], 120_000, 20_000, "action_hull")
    reverse, r_sec = components.action_batch(menus[1], 120_000, 20_000, "literal_reverse")
    rows = []
    for row, job, first, second in zip(groups, menus[0], forward, reverse):
        statuses = {first["status"], second["status"]}
        assert not {"Y", "N"} <= statuses
        components.literal_witness(job, first)
        components.literal_witness(job, second)
        r = {"panel": row["panel"], "hull": row["hull"], "labels": job.labels, "forward": first, "reverse": second}
        r["status"] = "Y" if "Y" in statuses else "C"
        if statuses == {"N"}:
            prefixes = [core.Job(job.size, job.labels, job.start, job.events[:n]) for n in range(1, len(job.events) + 1)]
            f, p_add = components.action_batch(prefixes, max(0, int((120 - p_sec) * 1000)), 20_000, "action_hull")
            b, r_add = components.action_batch(prefixes, max(0, int((120 - r_sec) * 1000)), 20_000, "literal_reverse")
            p_sec += p_add
            r_sec += r_add
            for i, (x, y) in enumerate(zip(f, b)):
                assert not {"Y", "N"} <= {x["status"], y["status"]}
                if "C" in (x["status"], y["status"]):
                    break
                if x["status"] == "N":
                    r["first_empty_event"] = job.start + i
                    r["status"] = "N"
                    break
            r["prefix_details"] = [f, b]
        rows.append(r)
    core.save("hulls.json", {"started_utc": begun, "finished_utc": core.utc(), "hulls": rows,
                             "forward_cpu_s": p_sec, "reverse_cpu_s": r_sec,
                             "total_cpu_s": round(core.cpu() - start, 6)})
    print("Complete-label hulls:", Counter(r["status"] for r in rows), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("build", "controls", "hulls"))
    globals()[parser.parse_args().phase]()


if __name__ == "__main__":
    main()
