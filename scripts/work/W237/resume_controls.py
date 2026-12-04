"""Resume unfinished matched controls with a hard per-packet CPU cap."""

from argparse import ArgumentParser
import json
from pathlib import Path
import resource
import subprocess
import sys
import time

OUT = Path(__file__).resolve().parents[3] / "results/work/W237"


def hard_cpu_cap():
    resource.setrlimit(resource.RLIMIT_CPU, (11, 11))


def consumed():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def main():
    parser = ArgumentParser()
    parser.add_argument("--utc", required=True, help="UTC from date -u")
    args = parser.parse_args()
    start = time.process_time()
    before = consumed()
    records = []
    for seed in range(2373004, 2373012):
        save = OUT / f"relaxed_null_{seed}_3.json"
        assert not save.exists(), save
        utc = subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()
        checkpoint = consumed()
        task = Path(__file__).with_name("relaxed_first.py")
        result = subprocess.run([sys.executable, "-B", str(task), "more_nulls", "--seed", str(seed), "--utc", utc],
                                check=False, preexec_fn=hard_cpu_cap)
        elapsed = round(consumed() - checkpoint, 6)
        grade = "UNKNOWN"
        if save.is_file():
            grade = json.loads(save.read_text())["decisions"]["3"]["grade"]
        records.append({"seed": seed, "utc": utc, "grade": grade,
                        "exit_code": result.returncode, "child_cpu_seconds": elapsed})
        print("guarded control", seed, grade, result.returncode, elapsed, flush=True)
    total = consumed() - before + time.process_time() - start
    with (OUT / "resumed_controls.json").open("x", encoding="utf-8") as handle:
        json.dump({"utc": args.utc, "rows": records, "cpu_seconds": round(total, 6)},
                  handle, separators=(",", ":"), sort_keys=True)
        handle.write("\n")


if __name__ == "__main__":
    main()
