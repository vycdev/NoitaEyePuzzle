"""Seal and search the archived refuter survivors with evaluator access blocked."""
from collections import Counter
from itertools import zip_longest
from pathlib import Path
import sys

from fm1577_common import ROOT, awake, read, write
from fr1587_runtime import (INPUT, OUT, REFUTER, RESERVE, WORK, Job, SoundnessAlarm,
                            checkpoint, disk, pin, remaining, run_jobs, setup)

PLANTS = ("en1", "fi1", "en0")
P1, P2 = 240, 1800
UNSAT = {"UNSAT", "UNSAT_ROOT"}
CAPPED = {"TIME_CAP", "MEMORY_CAP"}
SOURCES = (
    "fr1587_sweep.py", "fr1587_runtime.py", "fr1587_worker.py", "wl1585_coordinates.py",
    "fm1577_encoding.py", "w4r1482_paths.py", "cg1426_pool.py", "sc1409_sat.py",
    "sc1409_replay_sat.py", "ck1571_transport.py", "fm1577_worker.py", "fm1577_common.py",
)


def protect_inputs():
    packets = {INPUT / f"{name}.json" for name in (*PLANTS, "null")}
    receipts = {REFUTER / "LAYOUTS.json", *(REFUTER / f"REFUTE_{name}.json" for name in PLANTS)}

    def guard(event, args):
        if event != "open" or not isinstance(args[0], (str, bytes, Path)):
            return
        raw = args[0].decode() if isinstance(args[0], bytes) else args[0]
        path = Path(raw).resolve()
        if path.is_relative_to(ROOT):
            top = path.relative_to(ROOT).parts[0]
            if (top in {"generated", "results", "data", "raw", "scratch", "truth"}
                    and not (path in packets or path in receipts
                             or path.is_relative_to(WORK) or path.is_relative_to(OUT))):
                raise PermissionError(f"Outside sealed synthetic sweep allowlist: {path}")

    sys.addaudithook(guard)


def seal():
    layout_file = REFUTER / "LAYOUTS.json"
    layouts = {row["id"]: row["readers"] for row in read(layout_file)}
    assert len(layouts) == 82 and len({tuple(row) for row in layouts.values()}) == 82
    source_hashes = [pin(ROOT / "scripts" / filename) for filename in SOURCES]
    orders = {}
    for plant in PLANTS:
        refuter = REFUTER / f"REFUTE_{plant}.json"
        data = read(refuter)
        assert data["layouts"] == len(data["rows"]) == 82 and not data["unscanned"]
        assert set(layouts) == {row["layout"] for row in data["rows"]}
        survivors = sorted(row["layout"] for row in data["rows"] if row["status"] not in UNSAT)
        assert survivors == sorted(data["survivors"])
        packet_path = INPUT / f"{plant}.json"
        packet = read(packet_path)
        assert "sites" not in packet and not packet["moves"] and not packet["names"]
        assert all(None not in line for line in packet["crib"])
        assert not (OUT / f"SEAL_{plant.upper()}.json").exists()
        checkpoint(f"SEAL_{plant.upper()}", status="SEALED", frozen_order=survivors,
                   source_hashes=source_hashes, refuter=pin(refuter), layout_list=pin(layout_file),
                   packet=pin(packet_path), pass1_seconds=P1, pass2_seconds=P2,
                   pass2_max_survivors=3, pass2_arms=["R1", "BASE"],
                   root_rejected_for_shuffle=sorted(set(layouts)-set(survivors))[:2] if plant == "en0" else [],
                   rules="EN1 first six provide the power check. Pass 1 otherwise interleaves plants "
                         "while preserving lexical order within each. Pass 2 takes the first three "
                         "capped in lexical order (or all eligible under the power rule), dropping EN0 first.")
        orders[plant] = survivors
    return layouts, orders


def job(plant, layout, readers, phase, cap, arm):
    tag = f"{phase}-{plant}-{layout}-{arm}"
    packet = WORK / "packets" / f"{tag}.json"
    write(packet, read(INPUT / f"{plant}.json") | {"sites": readers})
    return Job(tag, arm, cap, packet)


def groups(entries):
    rows = iter(entries)
    while pair := [entry for entry in (next(rows, None), next(rows, None)) if entry is not None]:
        yield pair


def summary(order, outcomes):
    final = {}
    for layout in order:
        rows = outcomes[layout]
        successes = [row for row in rows if row["status"] == "SAT"]
        refuted = [row for row in rows if row["status"] in UNSAT]
        assert not (successes and refuted)
        final[layout] = ("SAT" if successes else "UNSAT" if refuted else
                         "UNRESOLVED" if any(row.get("reaped") for row in rows) else "UNTESTED")
    certified = [layout for layout, status in final.items() if status == "SAT"]
    counts = Counter(final.values())
    verdict = ("AMBIGUOUS" if len(certified) > 1 else
               "RECOVERED" if certified and counts["UNSAT"] == len(order)-1 else
               "PARTIAL" if certified else "MISSED")
    return dict(verdict=verdict, final=final, counts=counts, certified=certified)


def main():
    setup()
    protect_inputs()
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_START", status="RUNNING")
    disk()
    deadline = awake()+remaining()-RESERVE
    # Keep time for the two negative controls with known-wrong layouts and the
    # third control on the selected survivor. The controls get the same cap as P1.
    sweep_end = deadline-3*(P1+2)
    layouts, orders = seal()
    results = {plant: {layout: [] for layout in order} for plant, order in orders.items()}

    def pass1(entries):
        for pair in groups(entries):
            jobs = [job(plant, layout, layouts[layout], "p1", P1, "R1") for plant, layout in pair]
            runs = run_jobs(jobs, sweep_end)
            for (plant, layout), row in zip(pair, runs, strict=True):
                results[plant][layout].append(row)
            if all(row["status"] == "DEADLINE_NOT_LAUNCHED" for row in runs):
                break

    pass1(("en1", layout) for layout in orders["en1"][:6])
    first = [row for layout in orders["en1"][:6] for row in results["en1"][layout]]
    assert len(first) == 6 and all(row.get("reaped") for row in first), first
    average = sum(row["awake_seconds"] for row in first)/6
    power = average > 120
    checkpoint("POWER_CHECK", status="TRIGGERED" if power else "NORMAL", first_six_mean=average,
               runs=first)
    pending_p1 = [orders["en1"][6:], *([] if power else [orders["fi1"], orders["en0"]])]
    pass1((plant, layout) for slots in zip_longest(*pending_p1)
          for plant, layout in zip(PLANTS, slots) if layout is not None)
    checkpoint("PASS1", status="CLOSED", power_rule=power,
               plants={plant: summary(order, results[plant]) for plant, order in orders.items()})

    for plant, order in orders.items():
        candidates = [layout for layout in order if (power and plant != "en1")
                      or any(row["status"] in CAPPED for row in results[plant][layout])]
        for layout in candidates[:3]:
            runs = run_jobs([job(plant, layout, layouts[layout], "p2", P2, arm)
                             for arm in ("R1", "BASE")], sweep_end, race=True)
            results[plant][layout].extend(runs)
        checkpoint(f"CLOSED_{plant.upper()}", status="SEALED", runs=results[plant],
                   pass2_candidates=candidates, **summary(order, results[plant]))

    control_plan = read(OUT / "SEAL_EN0.json")["root_rejected_for_shuffle"]
    en0 = summary(orders["en0"], results["en0"])
    selected = (en0["certified"] or orders["en0"])[0]
    control_plan = [*control_plan, selected]
    checkpoint("SHUFFLE_EN0_START", status="RUNNING", order=control_plan,
               selected_from_certificate=bool(en0["certified"]))
    controls = []
    try:
        for pair in groups(control_plan):
            controls.extend(run_jobs([job("null", layout, layouts[layout], "shuffle", P1, "R1")
                                      for layout in pair], deadline, shuffle=True))
    except SoundnessAlarm as alarm:
        checkpoint("STAGE1", status="SOUNDNESS_ALARM", tag=str(alarm), controls=controls)
        return 2
    checkpoint("STAGE1", status="SEALED", controls=controls,
               power_rule=power, total_survivors=sum(map(len, orders.values())),
               plants={plant: summary(order, results[plant]) for plant, order in orders.items()})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
