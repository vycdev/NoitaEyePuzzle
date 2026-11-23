"""Audit admissibility against the pinned complete synthetic archive."""

import asyncio

from ep1681_worker import reopen, suffix_touches
from fb1701_archive import INDEX, PREVIOUS
from fb1701_bound import FLOOR, layout, opened_bodies, static_upper
from fb1701_runtime import OUT, ROOT, WORK, Workers, begin, checked, checkpoint, committed, pin
from fm1577_common import read, write
from ps1648_selector import load_model


async def stage_one():
    stop = begin("Stage 1 soundness before freeze", 1800)
    assert read(checked(OUT_SPEC := pin(OUT/"REPLAY.json")))["status"] == "PASS"
    prior = read(checked(committed(PREVIOUS/"FREEZE.json")))
    assert prior["absolute"]["min_mean_log2_bits"] == FLOOR
    job, tiny, _ = await Workers().run("stage1-tiny", "tiny", stop, cap=240)
    assert job["status"] == "EXIT" and tiny["status"] == "PASS", (job, tiny)
    write(OUT/"TINY.json", tiny)
    models = {spec["path"].split("_")[-1][:2]:load_model(checked(spec))[5] for spec in prior["models"]}
    archive = read(INDEX)["cases"]
    rows = {}
    for name, item in archive.items():
        if not (item["exact"] or item["silent"]):
            continue
        request, old, stock = (read(checked(item[key])) for key in ("request", "previous", "stock"))
        packet, key, fixed = (request[field] for field in ("packet", "key", "fixed"))
        first, cuts, _ = suffix_touches(packet, key)
        model = models[request["language"]]
        pair_fixed = fixed
        if old["status"] == "COMPLETE":
            ranked, witnesses = old["ranked"], old["witnessed_rows"]
            if request["stock_accepted"] and ranked[1] not in witnesses:
                pair_fixed = reopen(fixed, first, cuts, ranked[0])
        else:
            assert old["status"] == "NO_PAIR"
        opened = opened_bodies(pair_fixed, fixed)
        _, _, roots = layout(packet, pair_fixed, opened, model)
        _, _, baseline = layout(packet, fixed, opened, model)
        upper = max(static_upper(roots), static_upper(baseline))
        maximum = stock["absolute"]["best_score"]
        accepted = (old.get("absolute", stock["absolute"])["eligible"] or {}).get("score")
        for observed in (maximum, accepted):
            assert observed is None or upper >= observed, (name, upper, observed)
        rows[name] = dict(category="plant" if item["exact"] else "control", static_upper_bits=upper,
                          archived_one_row_body_maximum_bits=maximum,
                          archived_effective_candidate_bits=accepted, empty=maximum is None and accepted is None,
                          reopened_bodies=[x+1 for x in opened])
    assert sum(row["category"] == "control" for row in rows.values()) == 18
    assert sum(row["category"] == "plant" for row in rows.values()) == 8
    validation = OUT/"VALIDATION.json"
    write(validation, checkpoint("Stage 1 soundness before freeze", "PASS",
          tiny_cases=12, archive_cases=rows, replay=OUT_SPEC, tiny=pin(OUT/"TINY.json")))
    code = [pin(path) for path in sorted((ROOT/"scripts").glob("fb1701_*"))]
    inherited = [pin(ROOT/"scripts"/name) for name in ("tk1693_top.cpp", "tk1693_search.py",
                 "tk1693_selector.py", "sl1685_panel.py", "sl1685_run.py", "pr1688_run.py")]
    native = [pin(WORK/"tmp"/f"{name}.dylib") for name in ("top", "floor", "stock", "trace",
                                                         "deadline", "diagnosis", "reopen")]
    frozen = prior | dict(step=1701, previous=committed(PREVIOUS/"FREEZE.json"), validation=pin(validation),
        code=code, inherited_code=inherited, native=native, input_index=pin(INDEX),
        opened_gate="Four archived planned seeded plants. At least three >=1007/1027 with nine exact replays, zero wrong accepts, four full shuffles and sixteen matched nulls silent.",
        sealed_gate=prior["sealed_gate"],
        limits=prior["limits"] | dict(max_workers=1, blocker_awake_seconds=900,
            fresh_floor_probe_seconds=25, min_awake_remaining_for_sealed_solve=4200),
        bound=dict(floor_bits=FLOOR, rounding_bits=1e-8,
            score="Minimum per-body mean over nonsupplied five-gram ends in the union of reopened bodies.",
            admissibility="Exact evaluated prefix, plus the sum of each remaining gram's maximum over its unresolved letters. Intersect each term by taking the smaller of its template-only and available prefix-context maxima. A minimum over reopened bodies bounds the case; a maximum over the disjoint search frontier and the complete one-row union bounds all legal readings.",
            branch_order="Fully pinned bodies first, followed by increasing unresolved suffix length, then body index.",
            floor_use="Strict upper bound below floor proves silence before any matched-reference ranking. The same check prunes EN1 acceptance branches. If any branch can clear the floor, retain original unfiltered ranking; a low-body-score reading can still be a rank competitor.",
            reference_use="Apply the same matched-reference rule using complete exact maxima and availability. If a floor-proved reference is still needed to decide a case, run its unfiltered ranking. Unavailable exact evidence is unresolved. Never replace a rank maximum with the body bound.",
            stage2_order=["700/en0-null1-repeat", "700/en0-null0-repeat", "660/en1"],
            blocker_stop="Either repeat upper bound at or above floor or EN1 still unresolved or wrongly accepted stops both fresh panels.",
            fresh_design="1693 source menu, four frozen opened seeds, shuffle and repeat recipes, prefix and row rules. The user specifies the four-plant version and 3/4 opened gate.",
            sealed_design="1685 source disjointness and 1693 recipes. Commit input hashes before blind solver and commit decisions before grading."))
    write(OUT/"FREEZE.json", frozen)
    checkpoint("Stage 1 freeze", "FROZEN", freeze=pin(OUT/"FREEZE.json"))


if __name__ == "__main__":
    asyncio.run(stage_one())
