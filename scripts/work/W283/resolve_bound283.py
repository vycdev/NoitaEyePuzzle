"""Verify the capped pooled computation using two exact bounded routes."""

import subprocess
import time
from math import comb

from choose283 import WIDTH, columns, evaluate, optimum_search, witnesses
from primary283 import CPU_CAP, OUT, RESULTS, SEEDS, Capped, budget, clock, fingerprint, read, write


def main():
    begun = clock()
    initial = read(RESULTS / "placement_bound.json")
    assert initial["results"]["whole_census_bound"]["optimization"]["status"] == "UNKNOWN"
    receipts = {}
    cases = [row for language in SEEDS for row in witnesses(language, receipts)]
    assert receipts == initial["corpus_receipts"] and len(cases) <= 64
    active = columns(cases)
    data = "\n".join([str(len(active)), *(f"{bit} {mask}" for bit, mask in active)]) + "\n"
    completed = subprocess.run([str(OUT / "choose_exact")], input=data, text=True, capture_output=True,
                               check=True, timeout=CPU_CAP)
    results = completed.stdout.splitlines()
    assert len(results) == WIDTH + 2
    native_cpu = float(results.pop())
    literal = []
    checked = []
    for n, line in enumerate(results):
        size, rows, best, *positions = map(int, line.split())
        assert size == n and rows == comb(len(active), n)
        checked.append(rows)
        literal.append((best, tuple(positions)))
    begin_cpu = time.process_time()
    report = {
        "start": begun, "status": "UNKNOWN", "cases": len(cases), "distinct_nonzero_columns": len(active),
        "native_visited_by_size": checked, "native_cpu_seconds": native_cpu,
        "protocol": fingerprint(OUT / "protocol_followup_7.md"),
    }
    try:
        with budget(CPU_CAP - native_cpu):
            separate, work = optimum_search(active, WIDTH)
    except Capped:
        pass
    else:
        assert separate == literal
        report.update(status="exact", finished_bound=[evaluate(cases, positions) for _, positions in separate],
                      python_counters=work, python_cpu_seconds=time.process_time() - begin_cpu)
    report["end"] = clock()
    write(RESULTS / "placement_bound_resolved.json", report)
    print(report, flush=True)


if __name__ == "__main__":
    main()
