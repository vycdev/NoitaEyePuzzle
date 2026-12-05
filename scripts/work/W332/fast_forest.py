"""Batch replay the linear ledger with a separately compiled raw-arrow forest."""

import subprocess
import time
from pathlib import Path

from replay import ArrowForest

ROOT = Path(__file__).resolve().parents[3]
BINARY = ROOT / "generated/work_W332/forest_replay"


def native_check(p, maps, lines, seconds):
    data = [f"{max(seconds, 0):.6f} {p} {len(maps)} {len(lines)}"]
    for arrows in maps.values():
        data.append(str(len(arrows)))
        data.extend(f"{x} {y}" for x, y in sorted(arrows.items()))
    proc = subprocess.run([str(BINARY)], input="\n".join((*data, *lines)) + "\n",
                          text=True, capture_output=True, check=True)
    return int(proc.stdout)


def verify_ledger(p, maps, slopes, ledger, seconds, cpu_clock):
    start = cpu_clock()
    forest = ArrowForest(p, maps)
    lines = []
    checked = 0
    for slopes_row, (code, dimension, *proof) in zip(slopes, ledger):
        if code == "E":
            forest.check_rejection(slopes_row, [code, dimension, *proof],
                                   time.process_time() + max(seconds - (cpu_clock() - start), 0))
            continue
        x, y = proof[0] if code == "C" else (-1, -1)
        assert code in ("C", "I")
        lines.append(" ".join(map(str, (*slopes_row, code, x, y))))
    covered_linear = native_check(p, maps, lines, seconds - (cpu_clock() - start))
    for code, *_ in ledger:
        if code != "E":
            if not covered_linear:
                break
            covered_linear -= 1
        checked += 1
    return checked


def verify_rank_ledger(p, maps, slopes, dimensions, seconds, cpu_clock):
    start = cpu_clock()
    lines = [" ".join(map(str, (*values, "R", dimension, -1)))
             for values, dimension in zip(slopes, dimensions)]
    return native_check(p, maps, lines, seconds - (cpu_clock() - start))


def qualify():
    from controls import injections, tiny_groups
    from run332 import child_cpu, native, save
    import itertools

    def clock():
        return time.process_time() + child_cpu()

    start = clock()
    cases = []
    for _, p, groups, generators in tiny_groups():
        stride = 256 if p == 5 else 1
        slopes = list(itertools.product(range(1, p), repeat=generators))
        cases.extend((p, dict(enumerate(arrows)), slopes, True)
                     for arrows in itertools.islice(groups, 0, None, stride))
    cases.extend((7, {0: arrows}, [(a,) for a in range(1, 7)], True)
                 for arrows in injections(7, (0, 1, 2, 3, 4)))
    output, _ = native(cases, 30)
    counts = dict.fromkeys("ICE", 0)
    for (p, maps, slopes, _), record in zip(cases, output):
        assert record["complete"]
        if record["ledger"]:
            assert verify_ledger(p, maps, slopes, record["ledger"], 5, clock) == len(record["ledger"])
        for kind in counts:
            counts[kind] += record["counts"][kind]

    # A spurious claim of equality between unused labels must fail.
    invalid = subprocess.run([str(BINARY)], input="5 7 1 1\n1\n0 0\n1 C 1 2\n",
                             capture_output=True, text=True)
    assert invalid.returncode == 3 and "invalid linear certificate" in invalid.stderr
    report = {"qualified": True, "cases": len(cases), "fixed_slope_counts": counts,
              "invalid_certificate_rejected": True, "aggregate_cpu_seconds": clock() - start}
    save("forest_replay_controls.json", report)
    print(report, flush=True)


if __name__ == "__main__":
    qualify()
