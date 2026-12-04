"""Seek witnesses that each type contributes to the compact exclusion proof."""

import argparse
from time import monotonic

from compress import sample_ordinals
from w233 import (MENU, RESULTS, Budget, execute, eye_menu, menu_slopes, read, save,
                  slope_ordinal, trial)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpu", type=float, required=True)
    args = parser.parse_args()
    budget = Budget(args.cpu)
    start = monotonic()
    packet, _, _, _, _, _, meta = eye_menu()
    root = read(RESULTS / "minimal_core.json")
    support = set(root["verified"]["rows"])
    context = {row["cut"]: row for row in root["steps"] if row["cut"] in support}
    assert root["single_shrink_minimal"] and len(context) == len(support)
    selection = sorted(sample_ordinals() | {r["ordinal"] for r in context.values() if "ordinal" in r})
    report = {"input": meta, "support": sorted(support), "checks": []}
    all_types = set(range(len(packet.types)))

    def write():
        report.update(cpu_seconds=budget.used, wall_seconds=monotonic() - start)
        save("critical_witnesses", report)

    try:
        for cut in sorted(support):
            base = tuple(sorted(all_types - (support - {cut})))
            record = {"type": cut, "checked_cells": 0, "capped_cells": 0, "unreached_before_cap": 0}
            report["checks"].append(record)
            history = context[cut]
            possible = (-1, *sorted(support - {cut}))

            def seek(extra, points, composed):
                limit = MENU if composed else 82 ** 4
                ranges = {extra: (False, 0, limit)}
                payload = trial("candidate", packet, base, ranges, 0, limit, triangle=composed,
                                points=points, direct=True, reverse=True)
                answer = execute(payload, {"candidate": (packet, base)}, budget, 12)["candidate"]
                row = answer["choices"][extra]
                cells = row["literal_cells"] + len(row["caps"]) + row["positive_cells"]
                assert cells <= len(points)
                record["checked_cells"] += cells
                record["capped_cells"] += len(row["caps"])
                if "witness" not in row:
                    record["unreached_before_cap"] += len(points) - cells
                    return False
                record.update(also_removed=extra, slopes=menu_slopes(row["first_positive"], 83, composed),
                              witness=row["witness"], physical_replay=row["physical_replay"])
                return True

            if "ordinal" in history:
                extra = history["extra_type"]
                extra = extra if extra in support else -1
                recorded = history["ordinal"]
                if not seek(extra, [recorded], True):
                    band = recorded // 82 * 82
                    seek(extra, range(band, band + 82), True)
            if "witness" not in record:
                for extra in possible:
                    budget.check()
                    if seek(extra, selection, True):
                        break
            if "witness" not in record:
                for extra in possible:
                    surviving = support - {cut, extra}
                    if sum(set(tri) <= surviving for tri in meta["composition_anchors"]) >= 2:
                        continue
                    ordinals = set()
                    for q in selection:
                        a, _, c, d = menu_slopes(q, 83, True)
                        ordinals.update(slope_ordinal((a, b, c, d), 83) for b in range(1, 83))
                    if seek(extra, sorted(ordinals), False):
                        break
            write()
            print("critical row", cut, "chart", "witness" in record, "cells", record["checked_cells"],
                  "CPU", round(budget.used, 3), flush=True)
    except TimeoutError as failure:
        report["budget_capped"] = str(failure)
    report["witnessed_types"] = sum("witness" in row for row in report["checks"])
    report["unresolved_types"] = len(support) - report["witnessed_types"]
    write()
    print(report["witnessed_types"], "of", len(support), "types with a replayed chart", flush=True)


if __name__ == "__main__":
    main()
