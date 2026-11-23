"""Reproduce the full archived gate before freezing the combined search."""

import asyncio
from hashlib import sha256

from fb1701_bound import FLOOR, ROUNDING
from fm1577_common import read, write
from rf1706_archive import BLOCKERS, INDEX, PREVIOUS
from rf1706_runtime import FREEZE, OUT, ROOT, WORK, Workers, begin, checked, checkpoint, committed, pin
from sl1685_run import exact_check
from sr1652_pool import opens_more_bodies
from tk1693_selector import decide


def rank_digest(raw):
    def digest(key):
        return sha256(bytes(key["q"])+b"".join(map(bytes, key["T"]))).hexdigest()
    return dict(scores=[entry["score"] for entry in raw["top"]],
                keys_sha256=[digest(entry["certificate"]) for entry in raw["top"]])


async def validate():
    stop = begin("Stage 1 archived ranks, keys and decisions", 4300)
    assert read(OUT/"REPLAY.json")["status"] == "PASS"
    prior = read(checked(committed(PREVIOUS/"FREEZE.json")))
    original = read(checked(committed(PREVIOUS/"TOP_SETS.json")))["cases"]
    original_decisions = read(checked(committed(PREVIOUS/"REGRESSION.json")))["rungs"]
    cases = read(INDEX)["cases"]
    assert prior["absolute"]["min_mean_log2_bits"] == FLOOR
    workers = Workers()
    job, tiny, _ = await workers.run("frozen-literal", "fused-tiny", stop, cap=240)
    assert job["status"] == "EXIT" and tiny["status"] == "PASS", job
    write(OUT/"TINY.json", tiny)
    results = {}
    for tag, case in cases.items():
        if not (case["exact"] or case["silent"] or tag in BLOCKERS[:2]):
            continue
        label = "reg-"+tag.replace("/", "-")
        mode = "silence" if tag in BLOCKERS[:2] else "archived"
        req_path, pool_path = (checked(case[k]) for k in ("request", "pool"))
        job, raw, _ = await workers.run(label, mode, stop, req_path, pool_path, cap=1500)
        previous = read(checked(case["previous"]))
        assert job["status"] == "EXIT" and raw["ranked"] == previous["ranked"], (tag, job, raw)
        assert raw["witnessed_rows"] == previous["witnessed_rows"], tag
        report = dict(job=job, ranked_rows=raw["ranked"], status=raw["status"],
                      bound_search=raw.get("bound_search"), floor_proof=raw.get("floor_proof"))
        if mode == "silence":
            proof = raw["floor_proof"]
            assert proof["status"] == "FLOOR_SILENT" and proof["upper_bits"] < FLOOR, (tag, proof)
            report.update(silent=True, floor_margin_bits=FLOOR-proof["upper_bits"])
        else:
            assert raw["status"] == previous["status"], (tag, raw, previous)
            if raw["status"] == "NO_PAIR":
                stock = read(checked(case["stock"]))
                request = read(req_path)
                request["latest"] = not stock.get("stored_fallback") and opens_more_bodies(
                    request["fixed"], request["weak"])
                score_req = WORK/"tmp"/f"{label}-stock-rank-input.json"
                write(score_req, request)
                stock_job, ranks, _ = await workers.run(label+"-stock-ranks", "stock-ranks", stop,
                                                         score_req, pool_path, cap=180)
                assert stock_job["status"] == "EXIT" and ranks == original[tag+"/one"], (tag, stock_job, ranks)
                raw = stock
                report["rank"] = ranks
            else:
                assert all(raw[field] == previous[field] for field in ("top", "absolute", "profiles")), tag
                report["rank"] = rank_digest(raw)
            pick, reason = decide(raw, case["references"], prior)
            rung, name = tag.split("/")
            assert reason == original_decisions[rung][name]["decision"]["reason"], (tag, reason)
            report.update(decision=reason, identical_ranks_keys=True)
            if case["exact"]:
                assert pick == read(checked(case["selection"])), tag
                score = exact_check(read(checked(case["packet"])), pick, read(checked(case["answer"])))
                assert score["exact"], (tag, score)
                report.update(score)
            else:
                assert pick is None, tag
                report.update(silent=True)
        results[tag] = report
        write(OUT/"REGRESSION_PROGRESS.json", results)
    assert sum(bool(c["silent"]) for c in cases.values()) == 18
    assert all(results[tag]["silent"] for tag,c in cases.items() if c["silent"])
    assert sum(results[tag]["exact"] for tag,c in cases.items() if c["exact"] and tag != "660/fi0") == 8
    assert results["660/fi0"]["exact"]
    write(OUT/"REGRESSION.json", checkpoint("Stage 1 archived ranks, keys and decisions", "PASS",
          exact_archived_panel_plants=8, silent_archived_controls=18, additional_repeat_proofs=2,
          additional_exact_fi0=1, literal_cases=len(tiny["cases"]), rows=results))
    (OUT/"REGRESSION_PROGRESS.json").unlink()


def freeze():
    begin("Stage 1 publish protocol before EN1")
    assert read(OUT/"REGRESSION.json")["status"] == "PASS"
    predecessor = ROOT/"results/floorbound660_1701_20261123/FREEZE.json"
    previous = read(checked(committed(predecessor)))
    sources = {cohort: list(rows) for cohort, rows in previous["source_reservations"].items()}
    archive_books = [committed(ROOT/"results/smoothladder29_1685_20261123"/f"{cohort}_SOURCES.json")
                     for cohort in ("OPENED", "SEALED")]
    for rows in sources.values():
        for source in archive_books:
            if source not in rows:
                rows.append(source)
    inherited = [pin(ROOT/"scripts"/name) for name in (
        "fb1701_bound.py", "fb1701_selector.py", "fb1701_search.py", "fb1701_top.cpp",
        "tk1693_top.cpp", "tk1693_search.py", "tk1693_checks.py", "tk1693_selector.py",
        "sl1685_panel.py", "sl1685_run.py", "sl1685_runtime.py", "pr1688_run.py",
        "pr1688_search.py", "ps1690_search.py", "ps1690_stream.py", "sr1652_rule.py")]
    current = {path.name: pin(path) for path in sorted((ROOT/"scripts").glob("rf1706_*"))}
    native = [pin(WORK/"tmp"/f"{name}.dylib") for name in (
        "top", "floor", "rankfloor", "stock", "trace", "deadline", "diagnosis", "reopen")]
    protocol = previous | dict(step=1706, previous=committed(predecessor),
        validation=pin(OUT/"REGRESSION.json"), code=list(current.values()), inherited_code=inherited,
        native=native, input_index=pin(INDEX), source_reservations=sources,
        limits=previous["limits"] | dict(archived_en1_awake_seconds=1800, per_pair_awake_seconds=780,
            per_repair_awake_seconds=900, opened_awake_seconds=3600, total_awake_seconds=12600,
            max_workers=1, threads_per_worker=1, child_rss_bytes=5<<30, min_free_disk_bytes=6<<30,
            rank_fringe_readings=200_000, min_awake_remaining_for_sealed_solve=4200),
        bound=dict(floor_bits=FLOOR, rounding_bits=ROUNDING,
            proof="One traversal tracks separate upper bounds for minimum reopened-body mean and the all-end mean. An accepting leader must meet both the body cutoff and the kth-leader test. A branch below either threshold can still affect the other proof, so it is pruned only once its outstanding rank, mask and floor obligations are all discharged.",
            rank_mask="Every five-gram outside the final adaptive mask is common to all legal readings. Adding those grams to all sums preserves mathematical rank. Keep all challenger texts within the rounding margin of the current runner-up, then score those and the original one-row pool with the exact witnessed mask and the archived tie order.",
            traversal="Prefer a saturated-width identity outside its support. For a fixed emission, reverse a fully resolved suffix of its glyph path to force the final unassigned arc. Keep archive body and projected-key order.",
            ranked_modes="EN1 and both panel cohorts use exact ranks. The two archived repeat controls are tested as standalone floor-silence proofs. Frozen reference decisions use exact maxima or abstain.",
            archived_gate="Repeat-control proofs in Stage 1, then one exact archived 660 EN1 traversal with no matched references, as in the archive. Exact planted reading or certified silence passes.",
            panels="Use frozen 1693 seeds, source menu, and recipes with additional archive-book reservations for the opened panel. Both panels use four plants and twenty evaluated controls. Seal inputs before blind scoring and output before grading."),
        rerun="~/eyeloop/venv/bin/python -B scripts/rf1706_run.py {blockers,opened,draw,solve,grade}")
    write(FREEZE, protocol)
    checkpoint("Stage 1 publish protocol before EN1", "FROZEN", freeze=pin(FREEZE))


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["freeze"]:
        freeze()
    else:
        asyncio.run(validate())
