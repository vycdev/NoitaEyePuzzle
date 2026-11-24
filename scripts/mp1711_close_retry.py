"""Finish reporting with both public-edition metadata formats."""

from unittest.mock import patch

import mp1711_close as closeout
from mp1711_runtime import OUT, WORK, checkpoint, read, setup

NEXT = ("Complete the unresolved 750-letter shuffle checks with one shared SAT "
        "formula and explicit proofs when a broader branch covers a capped one.")


def report_read(path):
    data = read(path)
    if path == closeout.SOURCES:
        for work in data["works"].values():
            if "edition_url" not in work:
                work["edition_url"] = work["catalog_url"]
    return data


def retained_timings():
    timings = {}

    def visit(value):
        if isinstance(value, dict):
            if {"cpu_seconds", "pid", "launched_utc"} <= value.keys():
                timings[value["pid"], value["launched_utc"]] = value
            else:
                for child in value.values():
                    visit(child)
        elif isinstance(value, list):
            for child in value:
                visit(child)

    for path in sorted(OUT.glob("*.json")):
        visit(read(path))
    for path in WORK.rglob("*.timing.json"):
        visit(read(path))
    rows = list(timings.values())
    assert all(row["reaped"] for row in rows)
    return dict(children=len(rows), cpu_seconds=round(sum(row["cpu_seconds"] for row in rows), 3),
                accounting="Known lower bound from retained receipts. Four opened root exports "
                           "finished in about 9.5 combined awake seconds and had no retained CPU measurements.",
                peak_rss_bytes=max(row["peak_rss_bytes"] for row in rows),
                max_sampled_threads=max(row["peak_sampled_threads"] for row in rows),
                min_free_bytes=min(row["free_bytes_before"] for row in rows),
                killed_by={state: sum(row["watchdog"] == state for row in rows)
                           for state in ("time", "memory", "threads", "interrupted")})


def report(resources):
    outcome = original_report(resources)
    text = closeout.REPORT.read_text()
    text = text.replace("The workers used ", "Retained worker receipts account for ")
    text = text.replace("CPU seconds. Sealed packets",
                        "CPU seconds. The four brief opened root exports lack retained CPU timings. Sealed packets")
    text = text.rsplit("NEXT: ", 1)[0] + f"NEXT: {NEXT}\n"
    stage4 = ("The 720-letter report-only trials were skipped under the 30-minute rule. "
              "[Stage 4 checkpoint](../results/multipin750_37_1711_20261124/mp1711_stage4.json)\n\n")
    text = text.replace("Retained worker receipts account for ", stage4 + "Retained worker receipts account for ")
    closeout.REPORT.write_text(text)
    return outcome | dict(best_next=NEXT)


if __name__ == "__main__":
    setup()
    closeout.PENDING.parent.mkdir(parents=True, exist_ok=True)
    original_report = closeout.report
    checkpoint("mp1711_close_retry", status="REPORT_FORMAT_REPAIRED",
               reason="The first report pass expected edition_url in the English records, which use catalog_url. "
                      "That pass had already pruned ignored bulk. Recovered CPU usage from retained receipts.")
    with patch.multiple(closeout, read=report_read, timing_summary=retained_timings, report=report):
        closeout.close()
