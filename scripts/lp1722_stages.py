"""Run, checkpoint and grade the row repair and supplied-letter ladder."""
import os

import hf1715_run as v2
import hl1712_run as baseline
import lp1722_run as run
import rn1718_run as v3
import sp1710_fresh as frozen
import sp1710_run as history
from ft1578_runtime import ROOT, awake, pin, read, write
from lp1722_pair import PAIR_CAP, row_details, settings

ORACLE_ENGINE = 55
ORACLE_REPAIR = 34
REQUIRED = (
    "fresh-57-en0-960", "fresh-57-en1-960", "fresh-57-fi0-960",
    "old-57-fi0-960", "old-57-fi1-960", "old-57-fi-opened-960",
    "old-43-en1-sp1710-960",
)
DEV_SHUFFLES = ("57-en0-960", "57-fi1-960")


def pick_soft(selection):
    first = read(run.file_of(selection["first"]))
    return run.file_of(first["soft"])


def pair_step(tag, inputs, selection, end):
    packet = read(inputs[0])
    target = sum(x is not None for body in packet["crib"] for x in body)
    before = selection["prefix_hits"]
    if before == target:
        return selection | dict(pair_step=dict(status="FULL_PREFIX", before=before, after=before))
    chosen = run.file_of(selection["proposal"])
    soft = pick_soft(selection)
    updated, receipt = run.output(tag + ".paired"), run.output(tag + ".pair-step")
    timing = run.launch("lp1722_worker.py", ("pair", *inputs, chosen, soft,
                        history.ASSETS / "rank.dylib", run.TMP / "lp1722_pair.dylib",
                        updated, receipt), f"{tag}-pair", PAIR_CAP, end)
    if not history.good(timing):
        status = "TIME_CAP" if timing["watchdog"] == "time" else "ERROR"
        return selection | dict(pair_step=dict(status=status, before=before, after=before, timing=timing))
    info = read(receipt)
    assert before == info["before"] and info["after"] == read(updated)["prefix_hits"]
    result = selection | dict(pair_step=info | dict(timing=timing, receipt=pin(receipt)))
    if info["after"] > before:
        first = history.make_first(read(updated), soft, run.output(tag + ".paired-first"),
                                   selected_start=selection["index"])
        result.update(proposal=pin(updated), first=pin(first), prefix_hits=info["after"],
                      pre_pair_proposal=selection["proposal"])
    return result


def compact_timing(row):
    if row is None:
        return None
    return {k: row[k] for k in ("awake_seconds", "cpu_seconds", "cap_awake_seconds",
                               "watchdog", "peak_rss_bytes", "log") if k in row}


def compact_search(row):
    if not row:
        return dict(status="UNRUN")
    result = {k: row[k] for k in ("status", "raw", "lower_bound", "scope", "replay",
                                 "independent_replay") if k in row}
    return result | dict(timing=compact_timing(row["timing"]))


def assessment(case, pair, answer):
    return baseline.grade_case(case, read(pair[0]), read(answer)) | dict(
        primary=case["primary"]["status"], repair=case.get("repair", {}).get("status", "UNRUN"))


def oracle(end, opened, caps):
    rows = {}
    for tag in run.MISS:
        pair, answer, selection = opened[tag]
        folder = run.RUNS / f"oracle-{tag}"
        folder.mkdir(exist_ok=True)
        receipt = run.output(f"oracle-{tag}.observations")
        timing = run.launch("lp1722_worker.py", ("oracle", *pair,
                            run.file_of(selection["proposal"]), answer, receipt, folder),
                            f"oracle-{tag}-observations", 30, end)
        assert history.good(timing), timing
        rows[tag] = read(receipt) | dict(prepared=pin(receipt), trials=[])
    run.checkpoint("ORACLE_OBSERVATIONS", status="OPENED_ONLY", cases=rows)
    for tag, detail in rows.items():
        pair, answer, selection = opened[tag]
        folder = run.RUNS / f"oracle-{tag}"
        packet = read(pair[0])
        for request in detail["oracle_trials"]:
            x, y = request["rows"]
            label = f"oracle-{tag}-{x}-{y}"
            changed = folder / f"{x}-{y}.proposal.json"
            narrowed = folder / f"{x}-{y}.root.json"
            trial_pair = (pair[0], narrowed)
            first = history.make_first(read(changed), pick_soft(selection), run.output(label + ".first"))
            original_cap = frozen.PLANT_CAP
            frozen.PLANT_CAP = ORACLE_ENGINE
            try:
                case = dict(primary=frozen.primary(label, trial_pair, dict(proposal=pin(changed)), end))
            finally:
                frozen.PLANT_CAP = original_cap
            if case["primary"]["status"] != "REPLAY":
                case["repair"] = history.run_proof(label, "repair", label + ".repair",
                                                   ORACLE_REPAIR, end, pair=trial_pair, first=first)
            graded = baseline.grade_case(case, packet, read(answer))
            detail["trials"].append(request | dict(grade=graded, primary=compact_search(case["primary"]),
                                                   repair=compact_search(case.get("repair"))))
            run.checkpoint("ORACLE_PROGRESS", status="OPENED_ONLY", cases=rows)
            if graded["qualifying"]:
                break
    return run.checkpoint("DIAGNOSIS", status="OPENED_ONLY", cases=rows,
                          per_pair_caps=dict(engine=ORACLE_ENGINE, repair=ORACLE_REPAIR),
                          all_pairs_scored=True,
                          search_scope="Up to six pairs of wrong rows used in supplied trajectories per miss. "
                                       "Stop at a qualifying legal replay.")


def stage1():
    assert read(run.OUT / "STAGE0.json")["status"] == "PASS"
    end = run.begin(1, 3600)
    caps = run.bind()
    opened = run.historical_cases()
    diagnosis = read(run.OUT / "DIAGNOSIS.json") or oracle(end, opened, caps)
    run.checkpoint("CHANGE", status="DECLARED_BEFORE_PAIR_TRIALS",
                   diagnosis=pin(run.OUT / "DIAGNOSIS.json"), method=settings(),
                   settings_code=pin(ROOT / "scripts/lp1722_pair.py"),
                   native_code=pin(ROOT / "scripts/lp1722_pair.c"),
                   inherited_caps=caps, misses=run.MISS, regressions=REQUIRED, shuffles=DEV_SHUFFLES)
    frozen_decisions = read(run.V3 / "SEALED_DECISIONS.json")["cases"]
    open_decisions = read(run.V3 / "STAGE1.json")["cases"]
    selected, grades, shuffles = {}, {}, {}
    for tag in (*run.MISS, *REQUIRED):
        pair, answer, original = opened[tag]
        selection = pair_step("dev-" + tag, pair, original, end)
        selected[tag] = selection
        before = original["prefix_hits"]
        if tag in REQUIRED and selection["pair_step"]["status"] == "FULL_PREFIX":
            # The new branch is bypassed. Independently replay the archived witness.
            archive = frozen_decisions if tag.startswith("fresh-") else open_decisions
            case = archive[tag.split("-", 1)[1]]
            used_archive = True
        else:
            case = v2.primary_and_repair("dev-" + tag, pair, selection, caps, end)
            used_archive = False
        row = assessment(case, pair, answer)
        grades[tag] = row | dict(before=before, after=selection["prefix_hits"],
                                 pair_step=selection["pair_step"], reused_witness=used_archive,
                                 original_proposal=original["proposal"], selected_proposal=selection["proposal"],
                                 packet=pin(pair[0]), root=pin(pair[1]),
                                 primary_receipt=compact_search(case["primary"]),
                                 repair_receipt=compact_search(case.get("repair")))
        run.checkpoint("DEVELOPMENT_PROGRESS", status="OPENED_ONLY", grades=grades, shuffles=shuffles)
    historical_intake = read(run.V3 / "SEALED_INPUTS.json")
    pairs = {tag: run.pair_of(row) for tag, row in historical_intake["inputs"].items()}
    for tag in DEV_SHUFFLES:
        row = v2.matched_shuffle(tag, pairs, selected["fresh-" + tag], caps["shuffle"], end)
        shuffles[tag+"-shuffle"] = compact_search(row)
        run.checkpoint("DEVELOPMENT_PROGRESS", status="OPENED_ONLY", grades=grades, shuffles=shuffles)
    rescued = [tag for tag in run.MISS if grades[tag]["qualifying"] and
               grades[tag]["pair_step"]["status"] == "IMPROVED"]
    regressions = all(grades[tag]["qualifying"] for tag in REQUIRED)
    silent = all(row["status"] in ("PROVED_KEYLESS", "TIME_CAP") for row in shuffles.values())
    passed = bool(rescued and regressions and silent)
    version = "v4" if passed else "v3"
    previous = read(run.V3 / "PREREGISTRATION.json")
    panel = previous["forecast_awake_seconds"] - 2*caps["shuffle"] + (4*PAIR_CAP if passed else 0)
    run.checkpoint("STAGE1", status="FROZEN_V4" if passed else "RETAIN_V3", version=version,
                   rescued=rescued, regressions_read=regressions, shuffles_silent=silent,
                   grades=grades, shuffles=shuffles, historical_decisions=pin(run.V3 / "SEALED_DECISIONS.json"),
                   forecast=dict(panel_awake_seconds=panel, per_plant_awake_seconds=panel/4,
                                 per_shuffle_awake_seconds=caps["shuffle"],
                                 origin="1718 measured-work forecast carried forward, remove two shuffles "
                                        "and add full pair caps when v4 is frozen.",
                                 absolute_per_plant_cap_seconds=16*caps["proposal"]+60+180+
                                 caps["engine"]+caps["repair"]+(PAIR_CAP if passed else 0)))


def main(command):
    if command == "develop":
        stage1()
    else:
        import lp1722_ladder

        getattr(lp1722_ladder, command)()
