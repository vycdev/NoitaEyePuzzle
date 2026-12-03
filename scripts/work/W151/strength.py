"""Cross-region transfer under changing clock strength and disjoint source runos."""

import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import random
from time import perf_counter

from primary import BULK, KEYS, NOTE, OUT, context, digest, rows, utc, write, write_row
from source import registration_tables
from experiment import CAP, REFERENCES, choose_donors, overlay, uniform_carrier
from phase import LABELS, LENGTHS, at_least, non_double, positions
from observable17 import build
from transfer import TransferCounter, clock_statistics, literal_statistics, literal_transfer


PREFIX = "W151|strength|"
AREAS = ("all", "cross")
MASSES = (.35, .50, .70, .85)
REFINE = (.25, .45, .60)
NULLS = ("copy_only", "neither")
MASS_17 = tuple(f"17m{int(m * 100)}" for m in MASSES)
CLOCKS = {f"17m{round(100*m)}": (17, m, .60, False) for m in MASSES}
CLOCKS.update({f"34m{round(100*m)}r{round(100*h)}": (34, m, h, False)
               for m in MASSES[:3] for h in REFINE})
CLOCKS.update({"17shift": (17, .70, .60, True), "34shift": (34, .70, .60, True)})
TEST_MENU = NULLS + tuple(law for law in CLOCKS if law != "17m85")
REFERENCE_MENU = NULLS + MASS_17


def carrier(fundamental, mass, refinement, shifted, rng):
    """W129's ticket carrier with variable probabilities and a known reset perturbation."""
    chart = rng.sample(range(LABELS), LABELS)
    banks = {period: [[chart[ticket // period] for ticket in range(p * LABELS, (p + 1) * LABELS)]
                      for p in range(period)] for period in (17, 34)}
    result = []
    for i, size in enumerate(LENGTHS):
        row = []
        origin = int(shifted and i >= 6)
        for t in range(size):
            while True:
                preferred = rng.random() < mass
                use_refinement = rng.random() < refinement
                period = 34 if use_refinement and fundamental == 34 else 17
                candidate = rng.choice(banks[period][(t + origin) % period])
                random_label = rng.randrange(LABELS)
                selected = candidate if preferred else random_label
                if not row or selected != row[-1]:
                    row.append(selected)
                    break
        result.append(tuple(row))
    return tuple(result)


def source_split():
    prior, pools, _, runs, _, _ = context()
    earlier = {key: [pair for pair in candidates if pair.runo <= 30] for key, candidates in pools.items()}
    earlier_literals = {pair.donor for candidates in earlier.values() for pair in candidates}
    later = {key: [pair for pair in candidates if pair.runo > 30 and pair.donor not in earlier_literals]
             for key, candidates in pools.items()}
    common = [key for key in earlier if earlier[key] and later[key]]
    sources = {"ref": {key: earlier[key] for key in common}, "test": {key: later[key] for key in common}}
    seen = {tag: {d.donor for group in pool.values() for d in group} for tag, pool in sources.items()}
    assert not seen["ref"].intersection(seen["test"])
    placements = {tag: registration_tables(runs, prior, pool)[0] for tag, pool in sources.items()}
    assert all(placements["ref"][key].items == placements["test"][key].items for key in placements["ref"])
    assert all(placements["ref"][key].cumulative == placements["test"][key].cumulative
               for key in placements["ref"])
    return runs, sources, placements, seen


def blank_pair(stem, rounded, proposals, source):
    reg = random.Random(stem + "|source")
    uniform = random.Random(stem + "|carrier")
    for _ in range(CAP):
        donors = choose_donors(rounded, proposals, source, reg)
        packet = uniform_carrier(donors, uniform)
        if all(map(non_double, packet)):
            return donors, {"copy_only": packet, "neither": uniform_carrier((), random.Random(stem + "|carrier"))}
    raise TimeoutError("Strength shared sources hit registration cap")


def make_clock(stem, law, donors):
    rng = random.Random(stem + "|clock")
    for _ in range(CAP):
        packet = overlay(carrier(*CLOCKS[law], rng), donors)
        if all(map(non_double, packet)):
            return packet
    raise TimeoutError("Strength clock hit donor-edge rejection cap")


def measure(counter, packet, verify):
    counts = counter.count(packet, {})["plain"]
    chosen = {name: counts[name] for name in AREAS}
    stats = {name: clock_statistics(group) for name, group in chosen.items()}
    if verify:
        replay = literal_transfer(packet, counter.cells, {})["plain"]
        assert replay == counts
        assert all(tuple(Fraction(*x) for x in stats[name]) == literal_statistics(replay[name]) for name in AREAS)
    return stats, chosen


def get_references(path):
    references = defaultdict(list)
    for row in rows(path):
        arm, band = row["arm"], row["rounded"]
        kind = int(arm not in NULLS)
        for area, score in row["measure"].items():
            references[arm, band, area].append(score[kind])
    assert len(references) == len(REFERENCE_MENU) * 2 * len(AREAS)
    assert all(len(draws) == REFERENCES for draws in references.values())
    return references, {key: sorted(Fraction(*x) for x in group) for key, group in references.items()}


def label(stats, bank):
    raw, ordered = bank
    decisions = {}
    for area, (phase, harmonic) in stats.items():
        tails = {}
        for arm in REFERENCE_MENU:
            target = phase if arm in NULLS else harmonic
            for band in (False, True):
                key = arm, band, area
                count = 1 + sum(at_least(v, target) for v in raw[key])
                assert count == len(ordered[key]) + 1 - bisect_left(ordered[key], Fraction(*target))
                tails[arm, band] = count
        p_phase = max(tails[arm, status] for arm in NULLS for status in (False, True))
        p_baseline = max(tails["17m70", status] for status in (False, True))
        p_mass = max(tails[arm, status] for arm in MASS_17 for status in (False, True))
        decisions[area] = {"tails": [p_phase, p_baseline, p_mass],
                           "fixed": (34 if p_baseline <= 10 else 17) if p_phase <= 10 else None,
                           "envelope": (34 if p_mass <= 10 else 17) if p_phase <= 10 else None}
    return decisions


def protocol():
    return sha256(NOTE.read_text().split("### Follow-up D", 1)[1]
                  .split("### Follow-up E", 1)[0].split("## Results", 1)[0].encode()).hexdigest()


def generate():
    start, clock = utc(), perf_counter()
    runs, sources, placements, seen = source_split()
    counter = TransferCounter(positions(runs))
    for k in range(16):
        for p in (17, 34):
            stem = f"{PREFIX}carrier-check|{p}|{k}"
            assert carrier(p, .70, .60, False, random.Random(stem)) == build(p, .70, random.Random(stem))
    num = 0
    with (BULK / "strength_reference.jsonl").open("x") as reference:
        for rounded in (False, True):
            for i in range(REFERENCES):
                if perf_counter() - clock >= 1200:
                    raise TimeoutError("Strength reference cap")
                stem = f"{PREFIX}ref|{int(rounded)}|{i}"
                donors, base = blank_pair(stem, rounded, placements["ref"], sources["ref"])
                for arm in REFERENCE_MENU:
                    packet = base[arm] if arm in NULLS else make_clock(stem, arm, donors)
                    stats, _ = measure(counter, packet, i < 8)
                    write_row(reference, {"arm": arm, "rounded": rounded, "index": i, "measure": stats})
                    num += 1
    cases = 0
    with ((BULK / "strength_packets.jsonl").open("x") as packets,
          (BULK / "strength_truth.jsonl").open("x") as truth):
        for i in range(KEYS):
            if perf_counter() - clock >= 1200:
                raise TimeoutError("Strength test generation cap")
            rounded = i >= 20
            stem = f"{PREFIX}test|{i}"
            donors, base = blank_pair(stem, rounded, placements["test"], sources["test"])
            order = list(TEST_MENU)
            random.Random(stem + "|order").shuffle(order)
            for arm in order:
                key = sha256(f"{stem}|case|{arm}".encode()).hexdigest()[:20]
                packet = base[arm] if arm in NULLS else make_clock(stem, arm, donors)
                write_row(packets, {"case": key, "packet": packet})
                write_row(truth, {"case": key, "index": i, "rounded": rounded, "arm": arm})
                cases += 1
    write(OUT / "strength_generation.json", {
        "start_utc": start, "end_utc": utc(), "elapsed_seconds": perf_counter() - clock,
        "protocol_sha256": protocol(), "reference_cases": num, "test_cases": cases, "byte_identical_carriers": 32,
        "reference_literal_replays": 2 * len(REFERENCE_MENU) * 8,
        "pair_geometry": counter.geometry,
        "source_literal_counts": {tag: len(literals) for tag, literals in seen.items()},
        "source_pair_counts": {tag: sum(map(len, pool.values())) for tag, pool in sources.items()},
        "common_strata": sorted(sources["ref"]),
        "options_by_role_status": [[role, band, len(option.items), option.cumulative[-1]]
                                   for (role, band), option in placements["ref"].items()],
        "sha256": {name: digest(BULK / f"strength_{name}.jsonl") for name in ("reference", "packets", "truth")},
    })
    print(f"Sealed {num} strength references and registered {cases} cases", flush=True)


def score():
    start, clock = utc(), perf_counter()
    runs, _, _, _ = source_split()
    gen = json.loads((OUT / "strength_generation.json").read_text())
    assert gen["protocol_sha256"] == protocol()
    assert all(digest(BULK / f"strength_{name}.jsonl") == gen["sha256"][name] for name in ("reference", "packets"))
    counter = TransferCounter(positions(runs))
    bank = get_references(BULK / "strength_reference.jsonl")
    count = 0
    with (BULK / "strength_predictions.jsonl").open("x") as output:
        for row in rows(BULK / "strength_packets.jsonl"):
            if perf_counter() - clock + gen["elapsed_seconds"] >= 1200:
                raise TimeoutError("Strength aggregate cap")
            stats, counts = measure(counter, row["packet"], verify=True)
            verdicts = label(stats, bank)
            write_row(output, {"case": row["case"], "counts": counts, "tests": verdicts})
            count += 1
            if count % 128 == 0:
                print(f"Scored {count}/{gen['test_cases']} disjoint-runo cases", flush=True)
    write(OUT / "strength_seal.json", {
        "start_utc": start, "end_utc": utc(), "elapsed_seconds": perf_counter() - clock, "count": count,
        "script_sha256": digest(Path(__file__)), "prediction_sha256": digest(BULK / "strength_predictions.jsonl"),
    })


def evaluate():
    gen = json.loads((OUT / "strength_generation.json").read_text())
    seal = json.loads((OUT / "strength_seal.json").read_text())
    assert digest(BULK / "strength_predictions.jsonl") == seal["prediction_sha256"]
    assert digest(BULK / "strength_truth.jsonl") == gen["sha256"]["truth"]
    truth = {row["case"]: row for row in rows(BULK / "strength_truth.jsonl")}
    joined = [dict(row, **truth[row["case"]]) for row in rows(BULK / "strength_predictions.jsonl")]
    assert len(joined) == len(truth)
    stats = {}
    for area in AREAS:
        stats[area] = {}
        for method in ("fixed", "envelope"):
            summary = {}
            for law in TEST_MENU:
                calls = Counter(row["tests"][area][method] for row in joined if row["arm"] == law)
                assert sum(calls.values()) == KEYS
                summary[law] = [calls[17], calls[34], calls[None]]
            qualify = summary["17m70"][0] >= 30 and summary["34m70r60"][1] >= 30 and all(
                summary[law][-1] >= 37 for law in NULLS)
            stats[area][method] = {"calls_17_34_abstain": summary, "qualified": qualify}
    write(OUT / "strength.json", {"summary": stats, "rows": joined})
    for area, rules in stats.items():
        for method, result in rules.items():
            print(area, method, result, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "score", "evaluate"))
    {"generate": generate, "score": score, "evaluate": evaluate}[parser.parse_args().stage]()


if __name__ == "__main__":
    main()
