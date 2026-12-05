"""Rebuild the full-reset depth receipt from its saved, audited intervals."""

from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import time

import search
from independent import release_demands, viable_anchors
from physical import HOLD, PARTITION, ROOT, pinned, read_eyes, require
from search import (
    RESULTS, SCRATCH, Compare, Proposer, cpu, hex_digest, native, paired_demands, utc, write,
)

FAILURE_CHECKED_UTC = "2026-12-05T02:37:50Z"
ORIGINAL_SOURCE_SHA256 = "c8c6921be62920b1ff70ceeba1d9070f3b62598606827e1cd00f5b43cf121572"
ORIGINAL_RECIPE_SHA256 = "708df8d43745ba06d62677db37e18812c9dfd2c7d83f910c038270a541359bbb"


class FirstRestoredUpper(Exception):
    pass


def main():
    start = cpu()
    wall = time.monotonic()
    recovery_begin = utc()
    native.BULK = SCRATCH
    scratch = SCRATCH / "full_receipt_recovery"
    scratch.mkdir(exist_ok=True)
    search.SCRATCH = scratch
    original = json.loads((RESULTS / "full.json").read_text())
    independent = json.loads((RESULTS / "full_independent.json").read_text())
    previous = sum(original[key] for key in ("qualification_cpu_seconds",
                                            "framing_cpu_seconds", "target_cpu_seconds"))
    elapsed = (datetime.fromisoformat(FAILURE_CHECKED_UTC)
               - datetime.fromisoformat(independent["start_utc"])).total_seconds()
    require(0 < elapsed < 1350, "Invalid wall-time charge for failed serialization run")
    recipe_raw = (SCRATCH / "full_depth_recipe.json").read_bytes()
    require(sha256(recipe_raw).hexdigest() == ORIGINAL_RECIPE_SHA256, "Saved proof recipe differs")
    recipe = {key: {int(rank): entries for rank, entries in rows.items()}
              for key, rows in json.loads(recipe_raw).items()}

    wire, other, coordinates = read_eyes()
    times, trace, conflicts = paired_demands(wire, other, "full", HOLD, 83)
    literal = release_demands(other, "full", HOLD, 83)
    require(times == literal and not conflicts, "Fixed full demand tape did not replay")
    historical = json.loads(pinned("results/work/W315/nine.json"))
    optimizer = Compare("full", wire, coordinates, trace, times, literal,
                        historical["incumbents"][-1]["cycle_orders"])
    necessary = optimizer.rank_floors()
    catalogs = []
    floors = dict(zip(PARTITION[-2:], necessary, strict=True))
    for key, saved in sorted(recipe.items(), key=lambda entry: tuple(map(int, entry[0].split("/")))):
        period, cap = map(int, key.split("/"))
        cell = optimizer.bank(period, cap)
        require(set(saved) == {row.rank for row in cell.rows}, "Saved anchors differ from current model")
        for row in cell.rows:
            for entry in saved[row.rank]:
                a, b, records, candidates, pin = entry
                require(a == row.covered < b <= row.menu and 0 <= candidates <= records <= b - a
                        and len(pin) == 64, "Saved support interval is inconsistent")
                row.covered = b
                row.proofs += records
                row.survived += candidates
                row.replay.append(entry)
        while cell.index < len(cell.rows) and cell.rows[cell.index].covered == cell.rows[cell.index].menu:
            cell.index += 1
        summary = cell.report()
        summary["stored"] = sum(row.survived for row in cell.rows)
        if cell.complete and summary["stored"] == 0:
            floors[period] = max(floors[period], cap + 1)
        catalogs.append(summary)
    required = [(35, 22), (37, 23)]
    require(all(any(row["period"] == period and row["ceiling"] == cap and row["complete"] and row["stored"] == 0
                    for row in catalogs) for period, cap in required)
            and floors == {35: 23, 37: 24}, "Saved certificates do not establish floor 57")
    fragments = []
    for period, cap in required:
        cell = optimizer.banks[period, cap]
        passed, _ = viable_anchors(literal, period, cap)
        require(passed == [row.rank for row in cell.rows], "Sparse replay restored different anchors")
        row = next(row for row in reversed(cell.rows) if row.replay)
        fragment = search.regenerate_comparison(row.replay[-1], cell, row, optimizer.native,
                                               time.process_time() + 6)
        fragments.append(fragment)

    proposer = Proposer(times, PARTITION, search.SEEDS["full"])

    def candidate(order, trial):
        labels = sorted(set(times) - set(order))
        cycles = [labels[i:i + 2] for i in range(0, 10, 2)] + [order[:35], order[35:]]
        optimizer.seal(cycles, "replayed_hungarian_proposal", trial)
        if optimizer.upper() <= 62:
            raise FirstRestoredUpper

    try:
        proposal = proposer.search(90, optimizer.improvements[0]["cycle_orders"], necessary, candidate)
    except FirstRestoredUpper:
        proposal = {"trials": proposer.trials, "stopped_at_replayed_upper": optimizer.upper()}
    require(optimizer.upper() >= 57, "Resumed upper contradicts the checked floor")
    receipt = {
        "law": "full", "compare_to_archived": "EXCLUDED_THROUGH_56", "floor": 57, "upper": optimizer.upper(),
        "marginal_floors": floors, "necessary_marginal_floors": necessary, "improvements": optimizer.improvements,
        "catalogs": catalogs, "replayed_fragments": fragments, "exclusions": [], "joins": [], "open_lowest_splits": [],
        "proposals": proposal, "proposal_seed": search.SEEDS["full"], "recipe_sha256": hex_digest(recipe),
        "started_utc": independent["start_utc"], "finished_utc": utc(),
        "original_recipe_file_sha256": ORIGINAL_RECIPE_SHA256, "original_search_sha256": ORIGINAL_SOURCE_SHA256,
        "recovery_started_utc": recovery_begin, "recovery_cpu_seconds": cpu() - start,
        "original_search_conservative_wall_charge": elapsed,
        "cpu_seconds": elapsed + cpu() - start, "previous_cpu_seconds": previous,
        "recovery_wall_seconds": time.monotonic() - wall,
        "aggregate_cpu_limit": search.LIMIT,
        "followup_source_pins": {p.name: sha256(p.read_bytes()).hexdigest() for p in (
            Path(search.__file__), Path(search.__file__).with_name("independent.py"),
            ROOT / "scripts/work/W315/incumbent.py")},
        "recovery_source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    require(receipt["cpu_seconds"] + previous < search.LIMIT, "Recovery exceeded the shared CPU budget")
    write(RESULTS / "full_depth.json", search.plain_receipt(receipt))
    print(json.dumps({key: receipt[key] for key in (
        "law", "floor", "upper", "recovery_cpu_seconds", "original_search_conservative_wall_charge")}), flush=True)


if __name__ == "__main__":
    main()
