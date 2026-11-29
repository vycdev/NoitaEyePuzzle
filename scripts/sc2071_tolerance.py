"""Preregister and measure how dropped or inserted clocks affect move ranking."""

import argparse
from math import floor
from random import Random
from time import process_time

from sc2071_common import (ARCHIVE, OUT, WORK, check, checkpoint, enter, environment,
                          opened, pin, read, sheet_tags, source_pin, write)
from sc2071_force import BEAM_WIDTH, CAP, DESCENTS, HIGH, LOW, build, force, literal, toys

CORRUPTION = (0, 10, 20, 30)
FIRST = (1, 2, 4, 8)
SEED_ROOT = "step-2071/2026-11-29/sc2071-v1/gate-O"


def protocols():
    enter("TOLERANCE_PREP_START")
    native = build()
    tests = toys()
    return checkpoint("TOLERANCE_PLAN", status="FROZEN_BEFORE_RUN", build=native, toys=tests,
                      scripts=[source_pin(name) for name in
                               ("sc2071_common.py", "sc2071_force.py", "sc2071_tolerance.py")],
                      build_receipt=pin(OUT / "BUILD.json"), seed_root=SEED_ROOT,
                      dev_source=pin(ARCHIVE / "STAGE0.json"), case_tags=sheet_tags(),
                      objective="Count exact space glyphs under replay on claimed clocks and supplied deck. "
                                "Rank ties by single-update edge votes, smaller support, then move row.",
                      corruption=dict(levels=CORRUPTION,
                                      counts="Round globally to nearest true count fraction, half up. "
                                             "Drop true cells and insert the same count from original nonspaces, "
                                             "uniform without replacement across all nine bodies."),
                      prefix=dict(keep=FIRST, all_reuses_zero_corruption=True),
                      search=dict(widths=[LOW, HIGH], beam=BEAM_WIDTH, descents=DESCENTS,
                                  cpu_cap_per_call=CAP, paths=3, worker_count=1),
                      pass_rule="First move planted or replay-equivalent under original deck and bank, "
                                "at least 6 of 8 at 10% corruption. No retuning after this curve.",
                      caveat="Bounded beam search on 83 cards, exhaustive on the two tiny controls.")


def events(answer):
    from dr2012_model import SPACE
    return [[t for t, token in enumerate(body) if token == SPACE] for body in answer["plain"]]


def vary(packet, true, tag):
    from wm2068_sheets import seed
    positives = [(b, t) for b, row in enumerate(true) for t in row]
    negatives = [(b, t) for b, body in enumerate(packet["glyphs"])
                 for t in range(len(body)) if t not in true[b]]
    for level in CORRUPTION:
        rng = Random(seed(SEED_ROOT, tag, "mask", level))
        count = (len(positives) * level + 50) // 100
        kept = set(positives) - set(rng.sample(positives, count))
        kept.update(rng.sample(negatives, count))
        yield f"noise_{level}", [[t for b, t in sorted(kept) if b == j] for j in range(len(true))], count
    for k in FIRST:
        yield f"first_{k}", [row[:k] for row in true], sum(max(0, len(row) - k) for row in true)


def tolerance():
    enter("TOLERANCE_START")
    from dr2012_model import encrypt, legal, make_key
    from wm2068_sheets import seed
    from md2062_model import distance
    from ft1578_runtime import verify

    plan = read(OUT / "TOLERANCE_PLAN.json")
    verify(plan["build"]["binary"])
    for spec in plan["scripts"]:
        verify(spec)
    trace_dir = WORK / "tolerance"
    trace_dir.mkdir(exist_ok=True)
    started = process_time()
    result = {}
    for tag in sheet_tags():
        check()
        packet, answer = opened(tag)
        key = answer["key"]
        true = events(answer)
        result[tag] = {}
        for variant, claimed, dropped in vary(packet, true, tag):
            native = force(packet, claimed, seed(SEED_ROOT, tag, variant, "search"))
            for rank, row in enumerate(native["ranks"], 1):
                proposed = make_key(key["physical"], 1, key["sites"], row["move"])
                row.update(rank=rank, distance=distance(row["move"], key["row"]),
                           equivalent=legal(proposed) and encrypt(proposed, answer["plain"]) == packet["glyphs"])
            target = trace_dir / f"{tag}-{variant}.json"
            details = dict(native, claims=claimed, solver_seed=seed(SEED_ROOT, tag, variant, "search"),
                           true_space_count=sum(map(len, true)), dropped=dropped,
                           inserted=dropped if variant.startswith("noise") else 0,
                           planted_hits=literal(packet, claimed, key["row"]))
            write(target, details)
            rank = next((row["rank"] for row in native["ranks"] if row["equivalent"]), None)
            primary = native["ranks"][0]
            result[tag][variant] = dict(rank=rank, first_distance=primary["distance"],
                                        first_hits=primary["hits"], planted_hits=details["planted_hits"],
                                        clocks=sum(map(len, claimed)), cpu_s=native["cpu_s"],
                                        dropped=dropped, inserted=details["inserted"],
                                        capped=native["capped"], trace=pin(target))
        print(tag, {v: r["rank"] for v, r in result[tag].items()}, flush=True)
        checkpoint("TOLERANCE_IN_PROGRESS", status="RUNNING", rows=result)
    counts = {name: sum(row[name]["rank"] == 1 for row in result.values())
              for name in next(iter(result.values()))}
    counts["first_all"] = counts["noise_0"]
    status = "PASS" if counts["noise_10"] >= 6 else "FAIL"
    checkpoint("STAGE0", status=status, gate="O", rows=result, exact_or_equivalent_first=counts,
               oracle_budget_cpu_s_per_call=CAP, calls=sum(map(len, result.values())),
               cpu_s=sum(row["cpu_s"] for rs in result.values() for row in rs.values()),
               controller_cpu_s=process_time() - started)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("plan", "run"))
    args = parser.parse_args()
    (protocols if args.action == "plan" else tolerance)()
