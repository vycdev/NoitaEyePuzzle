"""Synthetic confirmation with and without equal-coordinate pairs at fixed period 17."""

from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import random
from time import perf_counter

from observable17 import build
from phase import (Analysis, at_least, atlas_rows, components, equal_distances, fold, mask_runs,
                   non_double, ratio)
from replay import physical_mask_audit
from run import ARMS, NOTE, OUT, REFERENCE, PacketNulls, plant, save, utc
from stress import copied_packet


PERIOD = 17
GROUPS = ("test", "early", "late")
SHIFTED = (((0, 41), (2, 24), (3, 75), (4, 58), (5, 92)), ((2, 100), (4, 117), (5, 83)),
           ((6, 41), (7, 24), (8, 24)), ((6, 50), (8, 101)))


def pairs(packet, analysis, subset=GROUPS):
    results = {"all": {}, "nonzero": {}}
    for region in subset:
        equal = equal_distances(packet, *analysis.groups[region])
        total = analysis.geometry[region]
        raw = components(equal, total, PERIOD)
        results["all"][region] = raw
        results["nonzero"][region] = tuple(x - zero for x, zero in
                                           zip(raw, (equal[0], total[0], equal[0], total[0])))
    return results


def literal(packet, analysis, counts):
    for model, groups in counts.items():
        for region, expected in groups.items():
            observed = [0, 0, 0, 0]
            cells = analysis.groups[region][0]
            for i, j in combinations((6, 7, 8), 2):
                for t in cells[i]:
                    for u in cells[j]:
                        if model == "nonzero" and t == u:
                            continue
                        same = int(packet[i][t] == packet[j][u])
                        observed[2] += same
                        observed[3] += 1
                        if (t - u) % PERIOD == 0:
                            observed[0] += same
                            observed[1] += 1
            assert tuple(observed) == expected


def measure(packet, analysis, key, verify=False):
    observed = pairs(packet, analysis)
    if verify:
        literal(packet, analysis, observed)
    target = {model: ratio(subsets["test"]) for model, subsets in observed.items()}
    generator = PacketNulls(packet, analysis.runs)
    tails = {model: {} for model in observed}
    for arm in ARMS:
        rng = random.Random(f"{key}|null|{arm}")
        exceedance = dict.fromkeys(observed, 1)
        for i in range(REFERENCE):
            trial, _ = generator.draw(arm, rng)
            samples = pairs(trial, analysis, ("test",))
            if verify and i in (0, 398):
                literal(trial, analysis, samples)
            for model, subsets in samples.items():
                value = ratio(subsets["test"])
                ranked = at_least(value, target[model])
                if verify:
                    assert ranked == (Fraction(*value) >= Fraction(*target[model]))
                exceedance[model] += ranked
        for model, count in exceedance.items():
            tails[model][arm] = count
    fold_result = fold(packet, analysis.cells, PERIOD)
    return {"counts": observed, "tail_numerators": tails, "fold": fold_result,
            "flags": {model: (max(tails[model].values()) <= 20 and fold_result["winner"] == PERIOD
                              and all(ratio(subsets[k])[0] > 0 for k in ("early", "late")))
                      for model, subsets in observed.items()}}


def displaced_donors(carrier, cells, key):
    bodies = [list(body) for body in carrier]
    for block, placements in enumerate(SHIFTED):
        rng = random.Random(f"{key}|shift17|{block}")
        assert len({start % PERIOD for _, start in placements}) == 1
        for i, t in placements:
            assert set(range(t, t + 4)).issubset(cells[i])
        for _ in range(4096):
            donor = rng.sample(range(83), 4)
            if all(non_double(bodies[i][t-1:t] + donor + bodies[i][t+4:t+5]) for i, t in placements):
                break
        else:
            raise TimeoutError("Cannot place donor at an allowed period-17 displacement")
        for i, t in placements:
            bodies[i][t:t+4] = donor
        assert all(bodies[i][t:t+4] == donor for i, t in placements)
    return tuple(map(tuple, bodies))


def summarize(rows):
    summary = {}
    for arm in ("strong", "weak", "copy4", "copy8", "shift17"):
        cases = [row for row in rows if row["arm"] == arm]
        summary[arm] = {"n": len(cases)}
        for model in ("all", "nonzero"):
            summary[arm][model] = {
                "flags": sum(row["flags"][model] for row in cases),
                "two_positive": sum(all(ratio(row["counts"][model][k])[0] > 0
                                        for k in ("early", "late")) for row in cases),
                "both_tails": sum(max(row["tail_numerators"][model].values()) <= 20 for row in cases),
            }
    return summary


def main():
    start, clock = utc(), perf_counter()
    runs = mask_runs(atlas_rows())
    physical_mask_audit(runs)
    analysis = Analysis(runs)
    rows = []
    for index in range(48):
        key = f"W129|nonzero17|{index}"
        carrier = plant(3, 3, 0, random.Random(key + "|carrier"))
        for arm, dose in (("strong", .85), ("weak", .35)):
            packet = build(PERIOD, dose, random.Random(key + "|clock"))
            rows.append(dict(measure(packet, analysis, key + "|" + arm, verify=index == 0),
                             index=index, arm=arm))
        for width in (4, 8):
            arm = f"copy{width}"
            packet = copied_packet(carrier, analysis.cells, width, "aligned", key + "|donor")
            rows.append(dict(measure(packet, analysis, key + "|" + arm, verify=index == 0),
                             index=index, arm=arm))
        shifted = displaced_donors(carrier, analysis.cells, key)
        rows.append(dict(measure(shifted, analysis, key + "|shift17", verify=index == 0),
                         index=index, arm="shift17", nomination=analysis.evaluate(shifted)["nomination"]))
        if len(rows) % 30 == 0:
            print(f"nonzero17: {len(rows)}/240 packets", flush=True)
        if perf_counter() - clock >= 900:
            break
    protocols = NOTE.read_text().split("### Follow-up F")[1].split("## Results")[0]
    result = summarize(rows)
    save(OUT / "nonzero17.json", {"start_utc": start, "end_utc": utc(),
                                 "elapsed_seconds": perf_counter() - clock,
                                 "source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
                                 "protocol_sha256": sha256(protocols.encode()).hexdigest(),
                                 "expected": 240, "completed": len(rows),
                                 "summary": result, "rows": rows})
    print({"completed": len(rows), "summary": result}, flush=True)


if __name__ == "__main__":
    main()
