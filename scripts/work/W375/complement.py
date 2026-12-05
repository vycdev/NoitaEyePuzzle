"""Flatten the exact union-capacity decision for each affordable closed split."""

import ctypes as C
import json
import os
from subprocess import run
import time

from w375_main import BULK, PATH, REPLAY_LIMIT, RESULTS, SECONDS, SOURCE, WORD, WORDS, digest, require, utc, write


def main():
    report = json.loads((RESULTS / "decision.json").read_bytes())
    started = time.process_time()
    start_utc = utc()
    survey = json.loads((RESULTS / "optimum_splits.json").read_bytes())
    previous = survey["aggregate_replay_cpu_seconds"]
    available = REPLAY_LIMIT - previous - 3
    if available <= 0.1:
        return
    path = BULK / "complement.dylib"
    run(["c++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-Werror", "-dynamiclib",
         str(SOURCE / "complement.cpp"), "-o", str(path)], check=True,
        env={**os.environ, "TMPDIR": str(BULK)})
    result = C.CDLL(str(path)).scan_complements
    result.argtypes = [PATH, PATH, SECONDS, WORDS, WORDS, WORDS]
    checks = []
    splits = sorted(report["complete_splits"], key=lambda pair: (sum(pair), pair[0]))
    for a, b in splits:
        detail = report["joint_results"][f"{a}/{b}"]["replay_counts"]
        n, m = detail["left_groups"], detail["right_groups"]
        seconds = available - (time.process_time() - started)
        if n * m > 2_000_000_000 or seconds < 0.1:
            checks.append({"caps": [a, b], "status": "not_run", "group_pairs": n * m})
            continue
        paths = BULK / f"p35_{a}.banks", BULK / f"p37_{b}.banks"
        for filename, key in zip(paths, (f"35/{a}", f"37/{b}"), strict=True):
            require(digest(filename) == report["catalog_results"][key]["bank_sha256"],
                    "Audited bank file changed")
        groups, banks, totals = (WORD * 83)(), (WORD * 83)(), (WORD * 3)()
        start = time.process_time()
        status = result(*map(bytes, paths), seconds, groups, banks, totals)
        require(status in (0, -1), f"Complement reread failed at {a}/{b}")
        row = dict(caps=[a, b], status="checked" if status == 0 else "capped",
                   cpu_seconds=time.process_time() - start, group_counts=[totals[0], totals[1]],
                   left_groups_visited=totals[2])
        if status == 0:
            require((totals[0], totals[1], totals[2]) == (n, m, n)
                    and sum(groups[:72]) == detail["union_group_pairs"]
                    and sum(banks[:72]) == detail["union_bank_pairs"]
                    and sum(groups[72:]) == detail["full_group_pairs"]
                    and sum(banks[72:]) == detail["full_bank_pairs"],
                    f"Independent complement capacity disagrees at {a}/{b}")
            row.update(maximum_union=max(i for i, count in enumerate(groups) if count),
                       group_pairs_above_cut=sum(groups[72:]), bank_pairs_above_cut=sum(banks[72:]),
                       group_histogram={i: count for i, count in enumerate(groups) if count})
        checks.append(row)
        print(json.dumps(row), flush=True)
    write(RESULTS / "complement.json", dict(
        start_utc=start_utc, end_utc=utc(), cpu_seconds=time.process_time() - started,
        parent_replay_cpu_seconds=previous, rows=checks,
        source_sha256={path.name: digest(path) for path in (
            SOURCE / "w375_main.py", SOURCE / "complement.py", SOURCE / "complement.cpp",
        )},
    ))


if __name__ == "__main__":
    main()
