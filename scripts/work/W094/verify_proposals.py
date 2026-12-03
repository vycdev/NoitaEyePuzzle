#!/usr/bin/env python3
"""Replay proposal streams through the historical independent brute atlas detector."""

import argparse
import json
import random
import runpy
import time
from collections import Counter
from fractions import Fraction

from audit import replay_rows
from followups import read_menus, tally
from screen_wraps import build_packet, write_receipt
from wraps import BODY_ORDER, OUT, load_inputs, maps, menu

from catalogue import ATTEMPT_CAP, BRUTE, CUTS, REPLICATES, make_catalogue
from flanks import free_runs, geometry
from replay import digest
from robust_flanks import multiplicity_groups

WALL_CAP = 1800


def reconstruct_mask(packet, entries):
    fixed = {body: set(range(24)) for body in packet}
    for _, (a, a0, a1), (b, b0, b1) in entries:
        fixed[a] |= set(range(a0, a1))
        fixed[b] |= set(range(b0, b1))
        if a0 and b0:
            fixed[a].add(a0 - 1)
            fixed[b].add(b0 - 1)
        if a1 < len(packet[a]) and b1 < len(packet[b]):
            fixed[a].add(a1)
            fixed[b].add(b1)
    return fixed


def direct_cuts(packet):
    seen = set()
    cuts = []
    for name in BODY_ORDER:
        values = packet[name]
        prefixes = [tuple(values[:i]) for i in range(len(values) + 1)]
        cuts.append(max((i for i, prefix in enumerate(prefixes) if prefix in seen), default=0))
        seen.update(prefixes)
    return tuple(cuts)


def packet_checks(packet, original, protected, runs, law):
    for name in BODY_ORDER:
        values = packet[name]
        assert len(values) == len(original[name])
        assert all(values[i] == original[name][i] for i in protected[name])
        assert all(a != b for a, b in zip(values, values[1:]))
    for run in runs:
        values = packet[run["name"]][run["lo"]:run["hi"]]
        base = run["values"]
        assert Counter(base) == Counter(values)
        if law == "rotation":
            double = base + base
            assert any(double[i:i + len(base)] == values for i in range(len(base)))
        elif law == "shape":
            bijection = set(zip(base, values))
            assert len(bijection) == len(set(base)) == len(set(values))


def check_receipt(kind):
    started = time.monotonic()
    record = json.loads((OUT / f"{kind}.json").read_text())
    bodies, entries = load_inputs()
    expected = make_catalogue(entries)
    brute = runpy.run_path(str(BRUTE))["brute_detector"]
    assert direct_cuts(bodies) == CUTS
    assert brute([bodies[b] for b in BODY_ORDER], list(range(len(BODY_ORDER)))) == expected
    protected, _ = geometry(bodies, entries)
    assert protected == reconstruct_mask(bodies, entries)
    runs, _ = free_runs(bodies, protected)
    grouping = [multiplicity_groups(run["values"]) for run in runs]
    for body, fixed in protected.items():
        all_free = [i for r in runs if r["name"] == body for i in range(r["lo"], r["hi"])]
        assert sorted(all_free) == sorted(set(range(len(bodies[body]))) - fixed)
    observed = record["observed"]["T"]
    charts = maps(bodies, entries)
    if kind == "screen":
        trials = menu(entries)
        replay_rows(bodies, trials, record["observed"])
    else:
        wider, narrower = read_menus(bodies, entries)
        eye = tally(bodies, wider, narrower, charts, audit=True)
        for key in ("T", "wide_counts", "exact_ids", "one_defect_ids"):
            assert eye[key] == record["observed"][key]

    audits = {}
    for law, ledger in record["nulls"].items():
        rng = random.Random(ledger["seed"])
        acts = Counter()
        scores = Counter()
        independently_scored = 0
        accepted = {row["attempt"]: row for row in ledger["accepted"]}
        done = 0
        for row in ledger["proposals"]:
            if time.monotonic() - started > WALL_CAP:
                break
            packet = build_packet(bodies, protected, runs, law, rng, grouping)
            assert digest(packet) == row["digest"]
            packet_checks(packet, bodies, protected, runs, law)
            cuts = direct_cuts(packet)
            endpoints = brute([packet[b] for b in BODY_ORDER], list(range(len(BODY_ORDER))))
            status = "cut_mismatch" if cuts != CUTS else (
                "catalogue_mismatch" if endpoints != expected else "accepted"
            )
            assert status == row["status"], (kind, law, row["attempt"], status, row["status"])
            acts[status] += 1
            if status == "accepted":
                saved = accepted[row["attempt"]]
                if kind == "screen":
                    counts, statistic, _ = replay_rows(packet, trials)
                    assert statistic == saved["T"] and counts["hit"] == len(saved["hits"])
                    independently_scored += 1
                elif acts["accepted"] <= 2 or saved["T"] > 0:
                    result = tally(packet, wider, narrower, charts, audit=True)
                    assert result["T"] == saved["T"]
                    assert result["exact_ids"] == saved["exact"]
                    assert result["one_defect_ids"] == saved["one_defect"]
                    independently_scored += 1
                scores[saved["T"]] += 1
            done += 1
            assert done == row["attempt"] <= ATTEMPT_CAP
            if done % 100 == 0:
                print(json.dumps({"receipt": kind, "law": law, "checked": done,
                                  "elapsed_seconds": round(time.monotonic() - started, 4)}), flush=True)
        complete = done == len(ledger["proposals"])
        if complete:
            assert dict(acts) == ledger["reasons"]
            assert {str(k): v for k, v in scores.items()} == ledger["T_histogram"]
            exceed = sum(n for t, n in scores.items() if t >= observed)
            assert exceed == ledger["exceedances"]
            if len(accepted) == REPLICATES:
                assert str(Fraction(exceed + 1, REPLICATES + 1)) == ledger["tail"]
        audits[law] = {"complete": complete, "proposals": done, "counts": acts,
                       "independently_scored": independently_scored, "T_histogram": scores}
    result = {"receipt": kind, "atlas_rows": len(expected), "cuts": CUTS, "laws": audits,
              "wall_seconds": round(time.monotonic() - started, 6), "wall_cap_seconds": WALL_CAP}
    write_receipt(f"{kind}_audit.json", result)
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt", choices=("screen", "followups"))
    check_receipt(parser.parse_args().receipt)
