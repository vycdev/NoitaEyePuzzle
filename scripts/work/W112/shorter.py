"""Check all short optional-miss periods using exact search and refinement."""

import json
from pathlib import Path
import random
import time

from multi import replay
from optional import BINARY, compare, route
from run import OUT, cpu, load_eyes, receipt, sha, utc

PRIMARY_EYE_RUNS = ("eyes", "omissions", "frontier", "multi", "boundary", "optional", "completion")


def prior_budget(names):
    used = 0.0
    inputs = None
    for name in names:
        row = json.loads((OUT / f"{name}.json").read_text())
        used += row.get("eye_cpu_seconds", row["combined_cpu_seconds"])
        if inputs is None:
            inputs = row["input_sha256"]
        else:
            assert row["input_sha256"] == inputs
    return used, inputs


def refinement():
    cases = []
    for number in range(1, 97):
        rng = random.Random(f"W112|optional-refine|{number}")
        coarse = rng.randint(2, 5)
        fine = coarse * rng.randint(2, 3)
        packet = [tuple(rng.randrange(7) for _ in range(rng.randint(5, 12)))
                  for _ in range(rng.randint(3, 4))]
        origins = (0, *(rng.randrange(coarse) for _ in packet[1:]))
        seams = [rng.randrange(len(body)) for body in packet]
        first = replay(packet, coarse, origins, seams)
        second = replay(packet, fine, origins, seams)
        for residue in range(coarse):
            assert set(first[residue]) == set().union(*second[residue::coarse])
        cases.append({"case": number, "coarse": coarse, "fine": fine,
                      "affected": sum(seam != 0 for seam in seams)})
    return cases


def offer_third_order(packet, seams, deadline):
    anchor = 5
    order = [anchor, *sorted((i for i in range(len(packet)) if i != anchor),
                             key=lambda i: (-len(packet[i]), i))]
    provided = order[::-1]
    allowance = min(85, deadline - cpu() - 0.05)
    if allowance <= 0.001:
        return {"status": "unknown", "order": order}
    result = route([packet[i] for i in provided], 16, 32, [seams[i] for i in provided], True, allowance)
    if result["status"] == "feasible":
        mapped = dict(zip(provided, zip(result["seams"], result["origins"])))
        cuts = [mapped[i][0] for i in range(len(packet))]
        origins = [(mapped[i][1] - mapped[0][1]) % 16 for i in range(len(packet))]
        assert max(map(len, replay(packet, 16, origins, cuts))) <= 32
        raise ValueError("The rearranged search contradicts F's exhaustive order")
    return {**result, "order": order}


def main():
    start = utc(), time.perf_counter(), cpu()
    checks = refinement()
    previous_cpu, previous_input = prior_budget(PRIMARY_EYE_RUNS)
    old = json.loads((OUT / "optional.json").read_text())
    eye = cpu()
    deadline = eye + min(165, 899 - previous_cpu)
    packet, seams, sources = load_eyes()
    assert previous_input == sources
    old_cells = {(row["period"], row["cap"]): row["outcome"] for row in old["eye"]}
    assert old_cells[16, 32]["status"] == "unknown"
    assert old_cells[16, 32]["routes"][0]["status"] == "absent"
    third = offer_third_order(packet, seams, deadline)
    print(16, 32, third["status"], flush=True)

    observed = {(p, cap): out["status"] for (p, cap), out in old_cells.items()}
    if third["status"] == "absent":
        observed[16, 32] = "absent"
    results = []
    for period in range(9, 15):
        high = compare(packet, period, 32, seams, 4, deadline)
        if high["status"] == "absent":
            low = {"status": "absent", "basis": "cap 32 absence"}
        elif high["status"] == "feasible" and max(map(len, high["witness"]["phase_sets"])) <= 30:
            low = {"status": "feasible", "basis": "cap 32 witness", "witness": high["witness"]}
        else:
            low = compare(packet, period, 30, seams, 2, deadline)
        for cap, outcome in ((32, high), (30, low)):
            observed[period, cap] = outcome["status"]
            results.append({"period": period, "cap": cap, "outcome": outcome})
        print(period, high["status"], low["status"], flush=True)
    transfers = []
    for period in range(2, 9):
        for cap in (32, 30):
            source = next((multiple for multiple in range(9, 17)
                           if multiple % period == 0 and observed[multiple, cap] == "absent"), None)
            transfers.append({"period": period, "cap": cap, "absent_multiple": source,
                              "status": "absent" if source is not None else "unknown"})
    used = cpu() - eye
    assert used < 165.5 and previous_cpu + used < 900
    receipt("shorter.json", start, {"tiny": checks, "third_order": third, "direct": results,
                                   "transfers": transfers, "input_sha256": sources,
                                   "eye_cpu_seconds": used, "earlier_eye_cpu_seconds": previous_cpu,
                                   "script_sha256": sha(Path(__file__).read_bytes()),
                                   "optional_sha256": sha((OUT / "optional.json").read_bytes()),
                                   "native_sha256": sha(BINARY.read_bytes())})


if __name__ == "__main__":
    main()
