#!/usr/bin/env python3
"""Replay baseline routes using the published W117 book implementation."""

from collections import Counter

from experiment import CAPACITY, PANELS, RESULTS, SCRATCH, read_json, timed_phase, write_json
from short_runs import max_run
from book_bank_pairs import replay_modes, triple_table

MENUS = ("main", "reset", "stationary")


def main():
    public = {
        menu: read_json(SCRATCH / (("packets" if menu == "main" else menu + "_packets") + ".json"))
        for menu in MENUS
    }
    reset = read_json(SCRATCH / "reset_scores.json")["restricted"]
    stationary = read_json(SCRATCH / "stationary_scores.json")["rows"]
    scored = {"main": read_json(SCRATCH / "scores.json"), "reset": reset, "stationary": stationary}
    checks = Counter()
    for i, inputs in enumerate(zip(*(public[menu] for menu in MENUS))):
        assert len({packet["id"] for packet in inputs}) == 1
        bodies = inputs[0]["bodies"]
        evidence = {menu: scored[menu][i] for menu in MENUS}
        assert all(row["id"] == inputs[0]["id"] for row in evidence.values())
        stacked_masks = [packet["candidates"] for packet in inputs]
        for j, glyphs in enumerate(bodies):
            masks = [candidate[j] for cases in stacked_masks for candidate in cases]
            assert all(masks)
            maximum = max(max_run(mask, len(glyphs)) for mask in masks)
            triples = triple_table(glyphs, maximum, CAPACITY)
            checks["body_tables"] += 1
            checks["largest_run"] = max(checks["largest_run"], maximum)
            for menu, cases in zip(MENUS, stacked_masks):
                for candidate, row in zip(cases, evidence[menu]["cases" if menu == "reset" else "candidates"]):
                    legacy = replay_modes(candidate[j], len(glyphs), triples)
                    case = row.setdefault("_legacy", 3)
                    row["_legacy"] = case & (int(bool(legacy & 2)) | (int(bool(legacy & 8)) << 1))
                    checks[menu + "_body_checks"] += 1
        for menu, item in evidence.items():
            for case in item["cases" if menu == "reset" else "candidates"]:
                assert case.pop("_legacy") == case["baseline"], (item["id"], menu, PANELS)
                checks[menu + "_packet_checks"] += 1
        if (i + 1) % 12 == 0:
            print("Replayed W117 baseline on", i + 1, "packets in each menu", flush=True)
    write_json(RESULTS / "legacy_replay.json", checks)


if __name__ == "__main__":
    with timed_phase("legacy_replay"):
        main()
