"""Describe the archived step 2119 nulls without revisiting its decision."""

from itertools import product
import json

from sc2082k_counts import copy_cells, protected_ends
from sp2119_run import ROOT
from sp2119_score import ARMS, KINDS, OFFSETS


ARCHIVE = "results/sharedpost_2119_20261130/generated/pilot_sheets.jsonl"
PROTOCOL = "results/sharedpost_2119_20261130/FREEZE.json"


def diagnose():
    layout = json.loads((ROOT / PROTOCOL).read_bytes())["layout"]
    forks = layout["opening_pairs"]
    masks = copy_cells(layout["lengths"], layout["windows"])
    last_split = [end - 1 for end in protected_ends(layout["lengths"], [r[:3] for r in forks])]
    cells = {f"{arm}/{kind}": dict(n=0, high=0) for arm, kind in product(ARMS[:3], KINDS)}
    pooled = {offset: dict(hits=0, cells=0, fixed_in_both_hits=0, inside_deeper_prefixes_hits=0)
              for offset in OFFSETS}
    with (ROOT / ARCHIVE).open() as sheets:
        for line in sheets:
            packet = json.loads(line)
            if "meta" not in packet:
                continue
            _, arm, kind, *_ = packet["meta"]["label"].split("/")
            if f"{arm}/{kind}" not in cells:
                continue
            rows = packet["separate"]
            assert all(row[:end] == shared[:end] for row, shared, end in
                       zip(rows, packet["shared"], last_split, strict=True))
            for i, j, d, stop in forks:
                start = d + 1
                end = min(stop, start + 32)
                ignored = set(rows[i][:d])
                fixed = (set(rows[i][:last_split[i]]) & set(rows[j][:last_split[j]])) - ignored
                for offset in OFFSETS:
                    for t in range(start, end):
                        u = t + offset
                        if (not start <= u < end or t in masks[i] or u in masks[j]
                                or rows[i][t] in ignored or rows[j][u] in ignored):
                            continue
                        hit = rows[i][t] == rows[j][u]
                        pooled[offset]["cells"] += 1
                        pooled[offset]["hits"] += hit
                        pooled[offset]["fixed_in_both_hits"] += hit and rows[i][t] in fixed
                        pooled[offset]["inside_deeper_prefixes_hits"] += (
                            hit and t < last_split[i] and u < last_split[j]
                        )
            cell = cells[f"{arm}/{kind}"]
            cell["n"] += 1
    for row in pooled.values():
        row["hits_per_thousand"] = 1000 * row["hits"] / row["cells"]
    prior = json.loads((ROOT / "results/sharedpost_2119_20261130/STAGE1.json").read_bytes())
    for cell, result in cells.items():
        result["high"] = prior["summary"]["K32/masked"][cell]["all"]["h0_flags"]
    assert all(row["n"] == 20 for row in cells.values())
    return dict(cells=cells, pooled=pooled, old_decision=prior["status"], total_null_sheets=120)


if __name__ == "__main__":
    print(json.dumps(diagnose(), indent=2))
