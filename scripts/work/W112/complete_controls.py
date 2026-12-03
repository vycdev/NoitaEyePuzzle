"""Use the third search route only where earlier paired checks capped."""

import json
from pathlib import Path
import time

from multi import BINARY, route
from run import OUT, cpu, full_case, literal, load_eyes, receipt, sha, utc


def complete_synthetic(packet, period, cap, target, row):
    seams = row["seams"]
    remaining = {seam: sum(trial["options"][index]["status"] == "absent"
                           for trial in row["routes"].values())
                 for index, (seam, verdict) in enumerate(zip(seams, row["cells"]))
                 if verdict["status"] == "unknown"}
    completed = []
    for reverse in (False, True):
        deadline = cpu() + 2
        while remaining:
            allowance = deadline - cpu() - 0.02
            if allowance <= 0.001:
                break
            menus = [tuple(remaining) if i == target else () for i in range(len(packet))]
            trial = route(packet, period, cap, menus, reverse, allowance)
            if trial["status"] == "unknown":
                break
            if trial["status"] == "absent":
                for seam in list(remaining):
                    remaining[seam] += 1
                    if remaining[seam] == 2:
                        completed.append({"seam": seam, "status": "absent", "reverse": reverse,
                                          "trial_cpu_seconds": trial["cpu_seconds"]})
                        del remaining[seam]
                break
            seam = trial["seams"][target]
            assert remaining[seam] == 0
            completed.append({"seam": seam, "status": "feasible", "trial": trial})
            del remaining[seam]
    return {"body": target, "completed": completed, "unknown": list(remaining)}


def finish_controls(primary):
    rows = []
    for archived in primary["full_size"]:
        arm, number = archived["arm"], archived["case"]
        packet, menus, case = full_case(arm, number, 8 if arm == "plant" else 4)
        assert case["packet_sha256"] == archived["packet_sha256"]
        period, cap = case["period"], case["cap"]
        remaining = [complete_synthetic(packet, period, cap, body["body"], body) for body in archived["bodies"]
                     if any(row["status"] == "unknown" for row in body["cells"])]
        if arm == "off-seam":
            affected = case["affected"]
            actual, delta = case["generating_option"]
            misaligned = actual - 1
            assert delta == -1 and misaligned in menus[affected]
            formal = literal(packet, period, case["origins"], affected, (actual, -1))
            physical = literal(packet, period, case["origins"], affected, (misaligned, -1))
            destination = (misaligned + case["origins"][affected] - 1) % period
            saturation = len(formal[destination]) == cap
            assert saturation
            glyph = packet[affected][misaligned]
            text_fits = max(map(len, physical)) <= cap
            assert text_fits == (glyph in formal[destination])
            case["adjacent_seam_alias"] = {"fits": text_fits, "position": misaligned,
                                           "moved_glyph": glyph, "destination_phase": destination,
                                           "destination_pre_move": formal[destination]}
        rows.append({"case": case, "replays": remaining})
    return rows


def finish_nearby(boundary, packet, seams):
    group = boundary["nearby"][4]
    assert group["body"] == 4
    assert all(row["status"] == "absent" for row in group["routes"]["natural"]["options"])
    positions = [row["position"] for row in group["cells"] if row["result"]["status"] == "unknown"]
    assert len(positions) == 15
    assert set(positions) == {s + shift for s in seams[4] for shift in (-1, 0, 1)}
    menus = [tuple(positions) if i == 4 else () for i in range(len(packet))]
    result = route(packet, 16, 40, menus, False, 25)
    assert result["status"] != "feasible", "The E and G implementations disagree"
    return {"body": 4, "positions": positions, "replay": result,
            "certified": result["status"] == "absent"}


def main():
    start = utc(), time.perf_counter(), cpu()
    controls, boundary = (OUT / file for file in ("controls.json", "boundary.json"))
    synthetic = finish_controls(json.loads(controls.read_text()))
    eye = cpu()
    packet, seams, input_pins = load_eyes()
    prior = json.loads(boundary.read_text())
    assert prior["input_sha256"] == input_pins
    results = finish_nearby(prior, packet, seams)
    receipt("completion.json", start, {"synthetic": synthetic, "nearby_replay": results,
                                      "eye_cpu_seconds": cpu() - eye, "input_sha256": input_pins,
                                      "boundary_sha256": sha(boundary.read_bytes()),
                                      "controls_sha256": sha(controls.read_bytes()),
                                      "source_sha256": sha(Path(__file__).read_bytes()),
                                      "native_sha256": sha(BINARY.read_bytes())})


if __name__ == "__main__":
    main()
