"""Decide each of the 66 period-37 banks in the narrowest optimal split."""

import ctypes as C
import json
import time

import optimum
from w375_main import (
    BULK, PATH, REPLAY_LIMIT, RESULTS, SEARCH_LIMIT, SECONDS, SOURCE, WORD, WORDS, bank_file,
    bank_rows, digest, literal_domains, require, utc, words, write,
)

from independent import size_of_matching


def smallest_bank_negative(survey, detail):
    budget = min(15, REPLAY_LIMIT - survey.replay_cpu - 2)
    if budget <= 0.1:
        return {"status": "not_run"}
    paths = survey.bank_path(35, 25), survey.bank_path(37, 24)
    scan = C.CDLL(str(BULK / "cardinality.dylib")).measure_cardinalities
    scan.argtypes = [PATH, PATH, WORDS, WORDS, SECONDS, WORDS, WORDS]
    hist, counts = (WORD * 73)(), (WORD * 7)()
    started = time.process_time()
    status = scan(*map(bytes, paths), words(survey.cross, 35), words(survey.cross, 37),
                  budget, hist, counts)
    used = time.process_time() - started
    survey.replay_cpu += used
    require(status in (0, -1), f"Smallest-bank cardinality check failed with code {status}")
    if status == -1:
        return {"status": "capped", "cpu_seconds": used, "groups_visited": counts[2]}
    best = max(i for i, count in enumerate(hist) if count)
    witness = literal_domains(survey.cross, 35, counts[5]) + literal_domains(survey.cross, 37, counts[6])
    require(counts[3] == detail["full_group_pairs"] and counts[4] == sum(hist) == detail["full_bank_pairs"]
            and best < 72 and size_of_matching(witness, sorted(survey.cross)) == best,
            "Smallest-bank independent cardinality coverage differs")
    return {"status": "checked", "cpu_seconds": used, "maximum_matched_origins": best,
            "candidate_group_pairs": counts[3], "candidate_bank_pairs": counts[4],
            "example_support_masks": [counts[5], counts[6]],
            "exact_cardinality_histogram": {i: count for i, count in enumerate(hist) if count}}


def main():
    report = json.loads((RESULTS / "decision.json").read_bytes())
    all_splits = json.loads((RESULTS / "optimum_splits.json").read_bytes())
    require(report["status"] == "EXACT" and report["floor"] == 60
            and all(row["status"] == "FEASIBLE" for row in all_splits["split_rows"]),
            "The complete optimum-width survey is required")
    survey = optimum.Survey(report)
    survey.search_cpu = search_before = all_splits["aggregate_search_cpu_seconds"]
    survey.replay_cpu = all_splits["aggregate_replay_cpu_seconds"]
    for filename in ("complement.json", "cardinality.json", "anchor.json", "pairings.json"):
        path = RESULTS / filename
        if path.exists():
            survey.replay_cpu += json.loads(path.read_bytes())["cpu_seconds"]
    negative = smallest_bank_negative(survey, report["joint_results"]["25/24"]["replay_counts"])
    replay_before = survey.replay_cpu
    optimum.SEARCH_LIMIT = min(SEARCH_LIMIT, search_before + 300)
    optimum.REPLAY_LIMIT = min(REPLAY_LIMIT, replay_before + 180)
    left, right = survey.bank_path(35, 26), survey.bank_path(37, 24)
    require(digest(left) == all_splits["catalog_results"]["35/26"]["bank_sha256"]
            and digest(right) == all_splits["catalog_results"]["37/24"]["bank_sha256"],
            "A participation catalog changed")
    candidates = sorted(bank_rows(right))
    require(len(candidates) == 66 and len({mask for mask, _ in candidates}) == 66,
            "The right bank menu differs")
    subset = BULK / "single_right.banks"
    rows = []
    for mask, pool in candidates:
        bank_file(subset, [(mask, pool)])
        detail = survey.test_pair([26, 24], (left, subset))
        first = survey.selection[-1] if detail["status"] == "FEASIBLE" else None
        if first:
            require(first["canonical_long_banks"][-1] == mask, "Wrong fixed right bank in the witness")
        rows.append(dict(detail, fixed_right_bank=mask, witness=first))
    counts = {status: sum(row["status"] == status for row in rows)
              for status in ("FEASIBLE", "EXCLUDED", "UNKNOWN")}
    value = dict(last_utc=utc(), wall_seconds=time.monotonic() - survey.wall, start_utc=survey.start,
                 search_cpu_seconds=survey.search_cpu - search_before,
                 replay_cpu_seconds=survey.replay_cpu - replay_before, counts=counts, rows=rows,
                 adjacent_59_cardinalities=negative,
                 aggregate_search_cpu_seconds=survey.search_cpu,
                 aggregate_replay_cpu_seconds=survey.replay_cpu,
                 source_sha256={path.name: digest(path) for path in (
                     SOURCE / "w375_main.py", SOURCE / "optimum.py", SOURCE / "participation.py",
                 )})
    write(RESULTS / "participation.json", value)
    print({k: value[k] for k in ("counts", "search_cpu_seconds", "replay_cpu_seconds", "wall_seconds")}, flush=True)


if __name__ == "__main__":
    main()
