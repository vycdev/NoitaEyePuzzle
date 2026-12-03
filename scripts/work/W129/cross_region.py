"""Synthetic fixed-period recurrence across the two physically disjoint regions."""

from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import random
from time import perf_counter

from nonzero17 import PERIOD, SHIFTED, pairs
from observable17 import build
from phase import Analysis, at_least, atlas_rows, fold, mask_runs, non_double, ratio, SPLIT
from replay import physical_mask_audit
from run import ARMS, NOTE, OUT, REFERENCE, PacketNulls, plant, save, utc
from stress import COPY_BODIES, STARTS


COPY_MODES = {
    "aligned": tuple(tuple(zip(body, starts)) for body, starts in zip(COPY_BODIES, STARTS["aligned"])),
    "local_displaced": SHIFTED,
    "shared_displaced": (*SHIFTED[:2], ((6, 41), (7, 24), (8, 24), (6, 109), (8, 109))),
}


def insert(carrier, eligible, mode, key):
    bodies = [list(body) for body in carrier]
    for block, placements in enumerate(COPY_MODES[mode]):
        rng = random.Random(f"{key}|donor|{block}")
        for i, t in placements:
            assert set(range(t, t + 4)).issubset(eligible[i])
        for _ in range(4096):
            donor = rng.sample(range(83), 4)
            if all(non_double(bodies[i][t-1:t] + donor + bodies[i][t+4:t+5]) for i, t in placements):
                break
        else:
            raise TimeoutError("Cannot place donor")
        for i, t in placements:
            bodies[i][t:t+4] = donor
    return tuple(map(tuple, bodies))


def counts(packet, analysis):
    group = pairs(packet, analysis)["all"]
    return tuple(t - a - b for t, a, b in zip(group["test"], group["early"], group["late"]))


def literal(packet, analysis):
    observed = [0, 0, 0, 0]
    for i, j in combinations((6, 7, 8), 2):
        for t in analysis.cells[i]:
            for u in analysis.cells[j]:
                if (t < SPLIT) == (u < SPLIT):
                    continue
                equal = int(packet[i][t] == packet[j][u])
                observed[2] += equal
                observed[3] += 1
                if t % PERIOD == u % PERIOD:
                    observed[0] += equal
                    observed[1] += 1
    return tuple(observed)


def measure(packet, analysis, key, verify=False):
    observed = counts(packet, analysis)
    if verify:
        assert literal(packet, analysis) == observed
    targets = ratio(observed)
    generator = PacketNulls(packet, analysis.runs)
    tails = {}
    for arm in ARMS:
        rng = random.Random(f"{key}|reference|{arm}")
        exceedance = 1
        for i in range(REFERENCE):
            null, _ = generator.draw(arm, rng)
            raw = counts(null, analysis)
            current = ratio(raw)
            call = at_least(current, targets)
            if verify:
                if i in (0, 398):
                    assert literal(null, analysis) == raw
                assert call == (Fraction(*current) >= Fraction(*targets))
            exceedance += call
        tails[arm] = exceedance
    return {"components": observed, "tail_numerators": tails, "flag": max(tails.values()) <= 20,
            "descriptive_fold": fold(packet, analysis.cells, PERIOD)}


def summarize(rows):
    groups = sorted({row["arm"] for row in rows})
    return [{"arm": arm, "packets": sum(r["arm"] == arm for r in rows),
             "flags": sum(r["arm"] == arm and r["flag"] for r in rows)} for arm in groups]


def main():
    start, clock = utc(), perf_counter()
    runs = mask_runs(atlas_rows())
    physical_mask_audit(runs)
    analysis = Analysis(runs)
    rows = []
    for index in range(40):
        key = f"W129|cross-region|{index}"
        carrier = plant(3, 3, 0, random.Random(key + "|carrier"))
        packets = {arm: build(PERIOD, mass, random.Random(key + "|clock"))
                   for arm, mass in (("strong", .85), ("weak", .35))}
        packets["carrier"] = carrier
        packets.update({mode: insert(carrier, analysis.cells, mode, key) for mode in COPY_MODES})
        for arm, packet in packets.items():
            row = measure(packet, analysis, key + "|" + arm, verify=index == 0)
            rows.append(dict(row, arm=arm, index=index))
        if len(rows) % 30 == 0:
            print(f"cross region: {len(rows)}/240 packets", flush=True)
        if perf_counter() - clock >= 480:
            break
    result = summarize(rows)
    protocol = NOTE.read_text().split("### Follow-up G")[1].split("## Results")[0]
    save(OUT / "cross_region.json", {"start_utc": start, "end_utc": utc(),
                                    "elapsed_seconds": perf_counter() - clock,
                                    "source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
                                    "protocol_sha256": sha256(protocol.encode()).hexdigest(),
                                    "expected": 240, "completed": len(rows),
                                    "summary": result, "rows": rows})
    print({"completed": len(rows), "summary": result}, flush=True)


if __name__ == "__main__":
    main()
