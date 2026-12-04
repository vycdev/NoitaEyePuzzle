"""Run the registered W309 study and write its compact receipts."""

import hashlib
import itertools
import subprocess
import time
from collections import Counter

from plants import CASES, build_packets, compile_atomic
from screen import (
    ATLAS, CSV, HOLD, PANELS, ROOT, TRAIN, digest, eligible, evaluate, footprint,
    group_data, masks_for, opportunity, read_cores, read_csv, self_check, write_json,
)


def stamp():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def describe_points(points):
    return {
        panel: [
            {
                "row": item.row.number,
                "head_cell": item.row.start + item.head,
                "tail_cell": item.row.start + item.tail,
                "groups": item.groups(),
            }
            for item in points[panel]
        ]
        for panel in PANELS
    }


def opportunities(panels, cores):
    locations = []
    for head, tail in itertools.product(range(4), repeat=2):
        locations.append(("both", (head, tail), masks_for(cores)))
    for name, opening, atlas in (("opening", True, False), ("atlas", False, True), ("neither", False, False)):
        locations.append((name, (0, 0), masks_for(cores, opening, atlas)))
    registered = []
    for mask, inward, cells in locations:
        points = eligible(panels, cells, inward)
        summary = opportunity(group_data(points))
        matches = set(summary["forward_witness_groups"])
        witnesses = []
        for panel in HOLD:
            for point in points[panel]:
                head, tail = point.groups()
                if (tail, head) in matches:
                    witnesses.append((panel, point.row.number, point.row.start + point.head, point.row.start + point.tail))
        registered.append({
            "mask": mask, "inward": inward, "opportunity": summary,
            "eligible_rows": {panel: [pt.row.number for pt in points[panel]] for panel in PANELS},
            "witness_sites": witnesses,
        })
    native = group_data(eligible(panels, masks_for(cores, False, False)))
    splits = []
    for hold in itertools.combinations(PANELS, 4):
        train = tuple(panel for panel in PANELS if panel not in hold)
        summary = opportunity(native, train, hold)
        splits.append({"held_panels": hold, "opportunity": summary})
    return {"placements": registered, "unmasked_native_splits": splits}


def run_controls(panels, cores):
    profiles = {
        "wide": masks_for(cores, False, False),
        "masked": masks_for(cores),
    }
    result = {}
    for profile, masks in profiles.items():
        records = []
        calls = Counter()
        for case in range(CASES):
            seed = f"W309|plant-{profile}|{case}"
            positive, negative, design = build_packets(panels, masks, seed)
            record = {"case": case, "plant_seed": seed, "design": design}
            for arm, packet in (("positive", positive), ("negative", negative)):
                points = eligible(packet, masks)
                verdict = evaluate(packet, points, f"W309|swap-{profile}-{arm}|{case}")
                record[arm] = {"primary": verdict}
                calls[arm] += verdict["call"]
                if profile == "wide":
                    conditional = evaluate(packet, points, f"W309|margins-{arm}|{case}", fixed_margins=True)
                    record[arm]["fixed_margins"] = conditional
                    calls[f"fixed_margins_{arm}"] += conditional["call"]
            if profile == "wide":
                atomic, dictionary_size, reused = compile_atomic(positive)
                recomputed = evaluate(atomic, eligible(atomic, masks), record["positive"]["primary"]["seed"])
                conditional = evaluate(
                    atomic, eligible(atomic, masks), record["positive"]["fixed_margins"]["seed"],
                    fixed_margins=True,
                )
                assert recomputed == record["positive"]["primary"]
                assert conditional == record["positive"]["fixed_margins"]
                record["atomic_alias"] = {
                    "dictionary_size": dictionary_size, "reused_entries": reused,
                    "exact_glyphs": sum(len(row.cells) for rows in atomic.values() for row in rows),
                    "primary_and_fixed_margin_nulls_identical": True,
                }
            records.append(record)
        result[profile] = {
            "calls": dict(calls), "qualification": calls["positive"] >= 18 and calls["negative"] <= 2,
            "records": records,
        }
    return result


def main():
    start, tick = stamp(), time.perf_counter()
    self_check()
    panels, cores = read_csv(), read_cores()
    for panel in PANELS:
        assert max(cores[panel], default=0) < sum(len(row.cells) for row in panels[panel])
    masks = masks_for(cores)
    points = eligible(panels, masks)
    primary = evaluate(panels, points, "W309|swap|eye")
    fixed_margins = evaluate(panels, points, "W309|margins|eye", fixed_margins=True)
    diagnostics = opportunities(panels, cores)
    write_json("eye.json", {
        "started_utc": start, "eye_finished_utc": stamp(),
        "csv_sha256": checksum(CSV), "atlas_note_sha256": checksum(ATLAS),
        "source_sha256": {name: checksum(ROOT / f"scripts/work/W309/{name}") for name in ("run.py", "screen.py", "plants.py")},
        "atlas_coverage": {panel: len(cores[panel]) for panel in PANELS},
        "footprint": footprint(panels, masks, points), "eligible_endpoints": describe_points(points),
        "primary": primary, "fixed_margins": fixed_margins,
    })
    write_json("opportunity.json", diagnostics)
    print("Eye primary:", primary["geometry"], primary["observed"], flush=True)
    controls = run_controls(panels, cores)
    write_json("controls.json", {
        "started_utc": start, "finished_utc": stamp(), "wall_seconds": time.perf_counter() - tick,
        "eye_signal": primary["call"] and controls["wide"]["qualification"],
        "profiles": controls,
    })
    print("Control calls:", {profile: arm["calls"] for profile, arm in controls.items()}, flush=True)


if __name__ == "__main__":
    main()
