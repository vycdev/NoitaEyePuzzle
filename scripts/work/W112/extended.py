"""Extend the original exactly-one-miss model to the nearest longer periods."""

import json
from pathlib import Path
import os
import random
import subprocess
import time

import multi
from optional import clocked_plaintext
from packed_search import Lanes, masks, popcount
from run import LENGTHS, ROOT, brute_maxima, cpu, load_eyes, receipt, repeats, sha, utc
from shorter import PRIMARY_EYE_RUNS, prior_budget

GENERATED = ROOT / "generated/work_W112"


def build():
    original = Path(__file__).with_name("multi_search.cpp")
    text = original.read_text()
    before = "constexpr int phases_limit = 16;"
    assert text.count(before) == 1
    extended = GENERATED / "multi_search25.cpp"
    extended.write_text(text.replace(before, "constexpr int phases_limit = 25;"))
    binary = GENERATED / "multi_search25"
    subprocess.run(["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Wpedantic",
                    str(extended), "-o", str(binary)], check=True,
                   env={**os.environ, "TMPDIR": str(GENERATED)})
    multi.BINARY = binary
    return {str(path.relative_to(ROOT)): sha(path.read_bytes())
            for path in (original, extended, binary, Path(__file__))}


def tiny():
    rows = []
    for number in range(1, 25):
        rng = random.Random(f"W112|extended-tiny|{number}")
        period = (17, 19, 21, 25)[(number - 1) // 6]
        cap = rng.randint(1, 3)
        lengths = [rng.randint(period // 2, period + 2) for _ in range(3)]
        affected = rng.randrange(3)
        choices = tuple(sorted(rng.sample(range(1, lengths[affected]), 2)))
        menus = [choices if i == affected else () for i in range(len(lengths))]
        if number % 2:
            packet = [tuple(rng.randrange(5) for _ in range(length)) for length in lengths]
        else:
            seam = rng.choice(choices)
            charts = [rng.sample(range(5), cap) for _ in range(period)]
            origins = (0, *(rng.randrange(period) for _ in lengths[1:]))
            packet = [tuple(charts[(t + origin - (i == affected and t >= seam)) % period][rng.randrange(cap)]
                            for t in range(length))
                      for i, (origin, length) in enumerate(zip(origins, lengths))]
        actual = min(brute_maxima(packet, period, affected, seam) for seam in choices)
        result = multi.compare(packet, period, cap, menus, float("inf"))
        expected = "feasible" if actual <= cap else "absent"
        assert all(trial["status"] == expected for trial in result["routes"])
        rows.append({"case": number, "period": period, "cap": cap, "literal_minimum": actual})
    return rows


def control(number):
    rng = random.Random(f"W112|extended-plant|{number}")
    period = (17, 19, 21, 25)[(number - 1) // 2]
    cap = 30 if number % 2 else 32
    target = rng.randrange(len(LENGTHS))
    physical = [tuple(range(25, length, 26)) if i == target else () for i, length in enumerate(LENGTHS)]
    generating_cut = rng.choice(physical[target])
    origins = (0, *(rng.randrange(period) for _ in LENGTHS[1:]))
    phases = [[(t + origin - (i == target and t >= generating_cut)) % period for t in range(length)]
              for i, (origin, length) in enumerate(zip(origins, LENGTHS))]
    for attempt in range(1, 129):
        charts = [rng.sample(range(83), cap) for _ in range(period)]
        generated = clocked_plaintext(charts, phases, rng)
        if generated is not None:
            source, packet = generated
            break
    else:
        raise RuntimeError(f"No-double generation cap in case {number}")
    assert not any(map(repeats, packet))
    inverse = [{glyph: source for source, glyph in enumerate(chart)} for chart in charts]
    for i, (body, letters, origin) in enumerate(zip(packet, source, origins)):
        clock = origin
        decoded = []
        for t, glyph in enumerate(body):
            clock -= i == target and t == generating_cut
            decoded.append(inverse[clock % period][glyph])
            clock += 1
        assert decoded == letters
    generating = [generating_cut if i == target else 0 for i in range(len(packet))]
    assert max(map(len, multi.replay(packet, period, origins, generating))) == cap
    result = group(packet, period, cap, physical, float("inf"), 20)
    assert result["status"] != "absent", (number, result)
    return {"case": number, "period": period, "cap": cap, "affected": target,
            "attempt": attempt, "generating_seam": generating_cut, "result": result,
            "packet_sha256": sha(json.dumps(packet).encode())}


def overlap_tree(unchanged, regular, rotations, period):
    pair_scores = {}
    edges = []
    for i in unchanged:
        for j in unchanged:
            if j <= i:
                continue
            scores = [popcount(regular[i] & rotated) for rotated in rotations[j]]
            pair_scores[i, j] = scores
            pair_scores[j, i] = [scores[-offset % period] for offset in range(period)]
            ranked = sorted(range(period), key=lambda offset: (-scores[offset], offset))
            best, second = ranked[:2]
            weight = scores[best] - scores[second]
            edges.append((-weight, -scores[best], i, j, best))
    edges.sort()
    root = unchanged[0]
    fitted = {root: 0}
    while len(fitted) < len(unchanged):
        _, _, i, j, delta = next(edge for edge in edges if (edge[2] in fitted) != (edge[3] in fitted))
        if i in fitted:
            fitted[j] = (fitted[i] + delta) % period
        else:
            fitted[i] = (fitted[j] - delta) % period
    yield dict(fitted)
    for _ in range(4):
        for i in unchanged[1:]:
            fitted[i] = max(range(period), key=lambda offset: (
                sum(pair_scores[i, j][(fitted[j] - offset) % period] for j in unchanged if j != i),
                -offset,
            ))
    yield fitted


def scout(packet, period, cap, menus, deadline):
    lanes = Lanes(period)
    affected = next(index for index, menu in enumerate(menus) if menu)
    choices = []
    for body, menu in zip(packet, menus):
        options = []
        for seam in menu or (0,):
            base = lanes.pack(masks(body, period, seam, -1 if seam else 0))
            for origin in range(period):
                options.append((seam, origin, lanes.rotate(base, origin)))
        choices.append(options)
    unaffected = sorted((i for i in range(len(packet)) if i != affected),
                        key=lambda index: (-len(packet[index]), index))

    def preference(option, pool):
        seam, origin, support = option
        merged = pool | support
        counts = lanes.add_counts(merged).to_bytes(16 * period, "little")[::16]
        return popcount(merged), max(counts), seam, origin

    for anchor in sorted(unaffected):
        if cpu() >= deadline - 0.05:
            break
        origins = [0] * len(packet)
        cuts = [0] * len(packet)
        pool = choices[anchor][0][2]
        for index in (*(i for i in unaffected if i != anchor), affected):
            seam, origin, supports = min(choices[index], key=lambda option: preference(option, pool))
            cuts[index], origins[index] = seam, origin
            pool |= supports
        origins = [(value - origins[0]) % period for value in origins]
        sets = multi.replay(packet, period, origins, cuts)
        if max(map(len, sets)) <= cap:
            return {"status": "feasible", "anchor": anchor, "origins": origins, "seams": cuts,
                    "phase_sets": sets}
    if cpu() >= deadline - 0.05:
        return None
    rotations = {index: [word for _, _, word in choices[index]] for index in unaffected}
    regular = {index: words[0] for index, words in rotations.items()}
    for fitted in overlap_tree(unaffected, regular, rotations, period):
        pool = 0
        for index, origin in fitted.items():
            pool |= rotations[index][origin]
        for cut, origin, word in choices[affected]:
            counts = lanes.add_counts(pool | word).to_bytes(16 * period, "little")[::16]
            if max(counts) <= cap:
                absolute = [origin if i == affected else fitted[i] for i in range(len(packet))]
                origins = [(value - absolute[0]) % period for value in absolute]
                cuts = [cut if i == affected else 0 for i in range(len(packet))]
                sets = multi.replay(packet, period, origins, cuts)
                assert max(map(len, sets)) <= cap
                return {"status": "feasible", "alignment": "pairwise overlap tree",
                        "origins": origins, "seams": cuts, "phase_sets": sets}
    return None


def group(packet, period, cap, menus, deadline, max_seconds=5):
    scouted = scout(packet, period, cap, menus, deadline)
    if scouted is not None:
        return {"status": "feasible", "basis": "overlap scout", "witness": scouted, "trials": []}
    trials = []
    for reverse in (False, True):
        remaining = min(max_seconds, deadline - cpu() - 0.05)
        if remaining <= 0.001:
            break
        trial = multi.route(packet, period, cap, menus, reverse, remaining)
        trials.append(trial)
        if trial["status"] == "feasible":
            assert not any(row["status"] == "absent" for row in trials)
            return {"status": "feasible", "witness": trial, "trials": trials}
    complete = len(trials) == 2 and all(row["status"] == "absent" for row in trials)
    return {"status": "absent" if complete else "unknown", "trials": trials}


def screen(packet, seams, deadline, final_period):
    order = sorted(range(len(packet)), key=lambda index: (-len(packet[index]), index))
    output = []
    first = {}
    for period in range(17, final_period + 1):
        higher = {}
        decisions = {}
        for cap in (32, 30):
            if cap in first:
                continue
            groups = []
            decision = "unknown"
            for affected in order:
                known = higher.get(affected)
                if known is not None and known["status"] == "absent":
                    outcome = {"status": "absent", "basis": "cap 32 absence"}
                elif known is not None and known["status"] == "feasible" and max(
                        map(len, known["witness"]["phase_sets"])) <= cap:
                    outcome = {"status": "feasible", "basis": "cap 32 witness",
                               "witness": known["witness"]}
                else:
                    menus = [positions if i == affected else () for i, positions in enumerate(seams)]
                    outcome = group(packet, period, cap, menus, deadline)
                if cap == 32:
                    higher[affected] = outcome
                groups.append({"body": affected, "outcome": outcome})
                if outcome["status"] == "feasible":
                    decision = "feasible"
                    first[cap] = period
                    if cap == 30 and 32 not in first:
                        first[32] = period
                        assert decisions[32]["status"] == "unknown"
                        decisions[32].update(status="feasible", basis="cap 30 witness",
                                             witness=outcome["witness"])
                    break
            if all(row["outcome"]["status"] == "absent" for row in groups):
                decision = "absent"
            decisions[cap] = {"period": period, "cap": cap, "status": decision, "groups": groups}
        output.extend(decisions.values())
        print(period, {cap: row["status"] for cap, row in decisions.items()}, flush=True)
        if len(first) == 2 or cpu() >= deadline - 0.05:
            break
    return output, first, order


def main():
    start = utc(), time.perf_counter(), cpu()
    pins = build()
    small = tiny()
    controls = [control(number) for number in range(1, 9)]
    assert all(plant["result"]["status"] == "feasible" for plant in controls if plant["period"] < 25)
    final_period = 25 if all(plant["result"]["status"] == "feasible" for plant in controls) else 24
    previous_cpu, previous_input = prior_budget((*PRIMARY_EYE_RUNS, "shorter"))
    eye = cpu()
    deadline = eye + min(220, 899 - previous_cpu)
    packet, seams, inputs = load_eyes()
    assert inputs == previous_input
    rows, first, order = screen(packet, seams, deadline, final_period)
    used = cpu() - eye
    assert used < 220.5 and previous_cpu + used < 900
    receipt("extended.json", start, {"tiny": small, "controls": controls, "rows": rows,
                                    "first_witness_period": first, "trial_order": order, "pins": pins,
                                    "qualified_period_ceiling": final_period,
                                    "input_sha256": inputs, "eye_cpu_seconds": used,
                                    "earlier_eye_cpu_seconds": previous_cpu})


if __name__ == "__main__":
    main()
