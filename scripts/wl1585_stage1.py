"""Run the two frozen paired layout interventions."""
from pathlib import Path

from fm1577_common import read, replay, write
from wl1585_cases import TRUE, clamped, grade, relpin, twins
from wl1585_runtime import OLD, OUT, ROOT, WORK, begin, launch, setup, stamp


def task(tag, packet, cap, arm="baseline"):
    packet_path = WORK / "packets" / f"{tag}.json"
    output = WORK / "runs" / f"{tag}.json"
    write(packet_path, packet)
    if arm == "baseline":
        return tag, cap, "wr1580_refute.py", ["solve", packet_path], output
    return tag, cap, "wl1585_worker.py", [arm, packet_path], output


def seal(spec, timing, case, layout, arm):
    tag, _, _, args, output = spec
    payload = read(output) if output.exists() else {}
    cert = payload.pop("certificate", None)
    path = Path(args[-1])
    row = dict(case=case, layout=layout, arm=arm, timing=timing, solver=payload,
               packet=relpin(path), sealed_output=relpin(output) if output.exists() else None)
    if cert is not None:
        packet = read(path)
        cert |= dict(readers=packet["sites"], layout=layout)
        assert replay(packet, cert, "W4") == 9
        dest = OUT / f"CERT_{tag}.json"
        write(dest, cert)
        row["certificate"] = relpin(dest)
    return row


def qualify(row, answer):
    path = row.get("certificate")
    if path and row["timing"]["status"] == "SAT":
        row["grade"] = grade(read(ROOT / row["packet"]["path"]), read(ROOT / path["path"]), read(answer))


def main():
    setup()
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    begin("STAGE1", budget_seconds=900, protocol=relpin(OUT / "PLAN.md"))
    stamp("FREEZE", status="FROZEN", protocol=relpin(OUT / "PLAN.md"),
          frozen_baseline=[relpin(ROOT / "scripts" / name) for name in
                           ("wr1580_refute.py", "fm1577_worker.py", "fm1577_encoding.py")],
          historical_manifest=relpin(ROOT / "results/w4readers29_1580_20261122/STAGE1.json"))
    stamp("TWINS", status="PASS", twins=twins())
    pairs = {}
    for case in ("en0", "en1"):
        begin(f"PAIR_{case.upper()}", case=case)
        twin = read(OUT / f"TWIN_{case.upper()}.json")
        specs = [task(f"{case}-true", clamped(case, TRUE[case]), 900),
                 task(f"{case}-floor", twin, 900)]
        times = launch(specs)
        layouts = (TRUE[case], "floor-00")
        pair = [seal(spec, timing, case, layout, "baseline")
                for spec, timing, layout in zip(specs, times, layouts, strict=True)]
        stamp(f"SEAL_{case.upper()}", runs=pair)
        qualify(pair[0], OLD / "answers" / f"{case}.json")
        qualify(pair[1], WORK / "answers" / f"{case}-floor.json")
        pairs[case] = pair
        stamp(f"PAIR_{case.upper()}", status="COMPLETE", runs=pair)
    floor_caps = any(pair[1]["timing"]["status"] in {"TIME_CAP", "MEMORY_CAP"} for pair in pairs.values())
    true_caps = any(pair[0]["timing"]["status"] in {"TIME_CAP", "MEMORY_CAP"} for pair in pairs.values())
    floors_pass = all(pair[1]["timing"]["status"] == "SAT" and "certificate" in pair[1]
                      for pair in pairs.values())
    result = "PASSAGE-CAUSE" if floor_caps else "LAYOUT-CAUSE" if floors_pass and true_caps else "NO_CAUSE_ASSIGNED"
    stamp("STAGE1", status=result, pairs=pairs)


if __name__ == "__main__":
    main()
