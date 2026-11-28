"""Recheck the sealed full-support witness and score receipts without a solver run."""
import argparse
from statistics import median

from ft1578_runtime import environment, pin, read, verify
from ls2004_data import (CONTROLS, DEV, DRAWS, FREEZE, LEVELS, OUT, ROOT, WORK,
                         checkpoint, dev_cases, grade, language, verify_result)
from ls2004_run import lines


def audit():
    plan = read(FREEZE)
    power = read(OUT / "STAGE1.json")
    verify(power["calls"])
    compact = read(ROOT / power["calls"]["path"])["cases"]
    data, answers, refs, _ = dev_cases(plan)
    output, timings = {}, []
    for tag in (*DEV, *CONTROLS):
        receipt = power["cases"][tag]
        for spec in receipt["files"].values():
            verify(spec)
        path = ROOT / receipt["files"]["output"]["path"]
        rows = lines(path)
        assert len(rows) == len(LEVELS) * DRAWS
        for i, row in enumerate(rows):
            overlap = LEVELS[i // DRAWS]
            assert len(set(refs[tag]).intersection(row["support"])) == overlap
            assert compact[tag][i] == [row["exact_status"], row["crib_status"], row["bits"],
                                       row.get("covered"), row["cpu_seconds"]]
            verify_result(data[tag], row, language(tag))
        timings.extend(r["cpu_seconds"] for r in rows)
        full = [r for r in rows if r["exact_status"] == "KEY_LIMIT"]
        if tag in CONTROLS:
            assert not full
            continue
        assert len(full) == DRAWS and all(full[0]["witness"] == r["witness"] for r in full)
        first = full[0]
        assert first["support"] == refs[tag]
        grade_row = grade(data[tag], first, answers[tag])
        grade_row["renaming"] = {str(k): v for k, v in grade_row["renaming"].items()}
        output[tag] = grade_row | dict(
            support_overlap=16, unique_witnesses=1, repeated_witnesses=len(full),
            first_cpu_seconds=first["cpu_seconds"], bits=first["bits"], output=pin(path),
            median_cpu_seconds=receipt["levels"]["16"]["median_cpu_seconds"])
    assert power["total_calls"] == len(timings) and median(timings) == power["median_cpu_seconds"]
    return output


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write-missing", action="store_true")
    args = parser.parse_args()
    environment(WORK)
    choices = audit()
    path = OUT / "SUPPLIED_REPLAYS.json"
    if path.is_file():
        actual = read(path)
        verify(actual["stage1"])
        assert actual["cases"] == choices
    elif args.write_missing:
        checkpoint("SUPPLIED_REPLAYS", status="COMPLETE", stage1=pin(OUT / "STAGE1.json"),
                   cases=choices)
    print(f"Audited all 720 calls and {len(choices)} distinct full-support replays")


if __name__ == "__main__":
    main()
