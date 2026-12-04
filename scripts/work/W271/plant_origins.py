"""Check simultaneous origins for the frozen synthetic projection selections."""

import time

from decide48 import cpu
from full_size_plants import TICKETS, generate
from geometry import BULK, HOLD, RESULTS, prior, read_json, read_sites, replay_sites, setup, w251
from geometry import write_receipt


def check(ticket, row, library, alternate):
    began = cpu()
    caps = TICKETS[ticket]
    times, supplied, traces, cipher = generate(ticket, caps, include_frame=True)
    if supplied != row["supplied"]:
        raise ValueError("Selected synthetic packet does not replay")
    selected = row["candidates"][-1]
    if "conflict" in selected or not selected.get("sweeps"):
        raise ValueError("Synthetic selection lacks the full verified quintuplet sweeps")
    member = selected["membership"]
    origins = []
    receipt = {"ticket": ticket, "status": "UNKNOWN", "cycles": []}
    deadline = time.process_time() + 59 - (cpu() - began)
    try:
        for group, cap in zip(member, caps, strict=True):
            ticks = [times[x] for x in group]
            first = w251.simultaneous.exhaustive_supports(library, ticks, cap,
                                                          min(14, prior.guard(deadline)))
            second = alternate(ticks, cap, min(14, prior.guard(deadline)))
            answers = {first["status"], second["status"]}
            receipt["cycles"].append({"length": len(group), "ceiling": cap,
                                      "first": first, "second": second})
            if answers == {"WITNESS", "EXHAUSTED"}:
                raise ValueError("Synthetic simultaneous origin engines disagree")
            if answers == {"EXHAUSTED"}:
                receipt["status"] = "SELECTED_MEMBER_EXCLUDED"
                break
            origins.append(next((row["origins"] for row in (first, second)
                                 if row["status"] == "WITNESS"), None))
        if len(origins) == 2 and all(value is not None for value in origins):
            cycles = [w251.cycle_at_origins(group, offsets)
                      for group, offsets in zip(member, origins, strict=True)]
            remaining = sorted(set(times).difference(*member))
            cycles += [remaining[offset:offset + 2] for offset in range(0, len(remaining), 2)]
            ceilings = (*caps, *(2,) * 5)
            _, use = w251.physical_emit(cycles, traces, HOLD, ceilings, cipher)
            selectors = read_sites(cycles, traces)
            _, second_use = replay_sites(cycles, selectors, HOLD, ceilings, cipher)
            if second_use != use or sum(map(len, selectors)) != 906:
                raise ValueError("Synthetic selected member failed physical replay")
            receipt.update(status="PHYSICAL_WITNESS", read_sites=use, events=906, orders=cycles)
    except TimeoutError as error:
        receipt["reason"] = str(error)
    receipt["cpu_seconds"] = cpu() - began
    if receipt["cpu_seconds"] > 60:
        receipt["status"] = "UNKNOWN"
        receipt["reason"] = "Synthetic origin CPU ceiling exceeded"
    return receipt


def main():
    before, wall = cpu(), time.monotonic()
    _, _, _, library, alternate, _ = setup(BULK / "plant_origin_check")
    controls = read_json(RESULTS / "full_size_plants.json")
    rows = [check(ticket, row, library, alternate) for ticket, row in enumerate(controls["tickets"])
            if row["status"] == "QUALIFIED_FIVE_LABEL_PROJECTION"]
    write_receipt("plant_origins", {"tested": rows, "cpu_seconds": cpu() - before,
                                    "wall_seconds": time.monotonic() - wall,
                                    "utc": prior.placement.stamp()})


if __name__ == "__main__":
    main()
