"""Run the frozen W183 extensions over the original overlap graph."""

import argparse
import json
from collections import Counter, defaultdict

import run as core


def load_primary():
    report = json.loads((core.RESULTS / "primary.json").read_text())
    a, b = core.json_bodies(), core.csv_bodies()
    assert a == b
    windows = core.historic_windows(a)
    pairs = core.eligible_pairs(windows)
    assert all(r["join"]["status"] == "Y" and r["full_union"]["status"] == "Y" for r in report["pairs"])
    assert [row["windows"] for row in report["pairs"]] == list(map(list, pairs))
    return report, a, b, windows, pairs


def whole_bodies():
    start, begun = core.cpu(), core.utc()
    report, a, b, windows, pairs = load_primary()
    menu = defaultdict(list)
    for i, j in pairs:
        left, right = windows[i], windows[j]
        key = (left.panel, tuple(sorted(set(left.labels).union(right.labels))))
        menu[key].append((i, j))
    tasks = []
    for bodies in (a, b):
        jobs = []
        for panel, labels in sorted(menu):
            body = bodies[panel]
            w = core.Window(panel, 0, len(body), labels)
            jobs.append(core.make_job(83, body, (w,), core.ascii_domains(body)))
        tasks.append(jobs)
    assert tasks[0] == tasks[1]
    print(f"Whole bodies: {len(menu)} distinct panel/triple cases", flush=True)
    producer, p_cpu = core.batch("reach", tasks[0], 300_000, 14_000)
    print("Whole-body producer:", Counter(row["status"] for row in producer), flush=True)
    audit, a_cpu = core.batch("audit", tasks[1], 360_000, 18_000)
    rows = []
    for key, job, output, check in zip(sorted(menu), tasks[0], producer, audit):
        match = core.agree(output, check)
        core.replay(job, output)
        rows.append({"panel": key[0], "labels": key[1], "pairs": menu[key], "producer": output,
                     "audit": check, "independent_match": match})
    core.save("whole_bodies.json", {"started_utc": begun, "finished_utc": core.utc(), "cases": rows,
                                  "producer_cpu_s": p_cpu, "audit_cpu_s": a_cpu,
                                  "total_cpu_s": round(core.cpu() - start, 6)})
    print("Whole-body audit:", Counter(row["status"] for row in audit), flush=True)



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("whole_bodies",))
    globals()[parser.parse_args().phase]()


if __name__ == "__main__":
    main()
