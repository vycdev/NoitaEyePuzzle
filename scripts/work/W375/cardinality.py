"""Independently quantify Hall failures after the label-union cutoff."""

import ctypes as C
import json
import os
from subprocess import run
import time

from w375_main import (
    BULK, HOLD, PATH, REPLAY_LIMIT, RESULTS, SECONDS, SOURCE, WORD, WORDS, digest, literal_domains,
    read_eyes, release_demands, require, utc, words, write,
)
from independent import size_of_matching


def main():
    report = json.loads((RESULTS / "decision.json").read_bytes())
    survey = json.loads((RESULTS / "optimum_splits.json").read_bytes())
    complement = json.loads((RESULTS / "complement.json").read_bytes())
    previous = survey["aggregate_replay_cpu_seconds"] + complement["cpu_seconds"]
    available = min(240, REPLAY_LIMIT - previous - 3)
    if available <= 0.1:
        return
    started, start_utc = time.process_time(), utc()
    _, wire, _ = read_eyes()
    ticks = release_demands(wire, "clock", HOLD, 83)
    path = BULK / "cardinality.dylib"
    run(["c++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-Werror", "-dynamiclib",
         str(SOURCE / "cardinality.cpp"), "-o", str(path)], check=True,
        env={**os.environ, "TMPDIR": str(BULK)})
    result = C.CDLL(str(path)).measure_cardinalities
    result.argtypes = [PATH, PATH, WORDS, WORDS, SECONDS, WORDS, WORDS]
    checks = []
    for a, b in ((23, 26), (24, 25)):
        detail = report["joint_results"][f"{a}/{b}"]["replay_counts"]
        paths = BULK / f"p35_{a}.banks", BULK / f"p37_{b}.banks"
        for filename, key in zip(paths, (f"35/{a}", f"37/{b}"), strict=True):
            require(digest(filename) == report["catalog_results"][key]["bank_sha256"],
                    "Audited bank file changed")
        seconds = available - (time.process_time() - started)
        if seconds < 0.1:
            checks.append({"caps": [a, b], "status": "not_run"})
            continue
        hist, counts = (WORD * 73)(), (WORD * 7)()
        start = time.process_time()
        status = result(*map(bytes, paths), words(ticks, 35), words(ticks, 37), seconds, hist, counts)
        require(status in (0, -1), f"Cardinality reread failed at {a}/{b} with code {status}")
        row = dict(caps=[a, b], status="checked" if status == 0 else "capped",
                   cpu_seconds=time.process_time() - start, group_counts=[counts[0], counts[1]],
                   left_groups_visited=counts[2], candidate_group_pairs=counts[3], candidate_bank_pairs=counts[4])
        if status == 0:
            max_size = max(i for i, count in enumerate(hist) if count)
            require(counts[2] == detail["left_groups"] and counts[3] == detail["full_group_pairs"]
                    and counts[4] == sum(hist) == detail["full_bank_pairs"] and max_size < 72,
                    f"Independent cardinality coverage disagrees at {a}/{b}")
            sample = literal_domains(ticks, 35, counts[5]) + literal_domains(ticks, 37, counts[6])
            require(size_of_matching(sample, sorted(ticks)) == max_size,
                    "Independent sparse maximum on the strongest negative differs")
            row.update(maximum_matched_origins=max_size,
                       example_support_masks=[counts[5], counts[6]],
                       exact_cardinality_histogram={i: count for i, count in enumerate(hist) if count})
        checks.append(row)
        print(json.dumps(row), flush=True)
    write(RESULTS / "cardinality.json", dict(
        start_utc=start_utc, end_utc=utc(), cpu_seconds=time.process_time() - started,
        charged_previous_replay_cpu_seconds=previous, rows=checks,
        source_sha256={path.name: digest(path) for path in (
            SOURCE / "w375_main.py", SOURCE / "cardinality.py", SOURCE / "cardinality.cpp",
        )},
    ))


if __name__ == "__main__":
    main()
