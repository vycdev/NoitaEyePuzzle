"""Retest the one name reassignment on the authorized opened cases."""
from ft1578_runtime import pin, read
import hf1715_run as v2
import hl1712_run as baseline
import rn1718_run as run
from rn1718_names import settings
from ss1686_moves import prefix_hits


def inputs():
    opened_pairs, opened_answers, _ = v2.opened_cases()
    earlier = read(run.OLD / "STAGE1.json")["cases"]
    selections = {tag: case["selection"] for tag, case in earlier.items()}
    old_intake = read(run.BASE / "SEALED_INPUTS.json")
    old_decisions = read(run.OLD / "SEALED_DECISIONS.json")["cases"]
    for tag in (*run.OLD_EN, *run.OLD_FI):
        opened_pairs[tag] = run.pair_of(old_intake["inputs"][tag])
        opened_answers[tag] = run.file_of(old_intake["commitments"][tag])
        selections[tag] = old_decisions[tag]["selection"]
    for tag in run.OLD_EN:
        null = tag + "-shuffle"
        opened_pairs[null] = run.pair_of(old_intake["inputs"][null])
    return opened_pairs, opened_answers, selections


def develop():
    diagnosis = read(run.OUT / "DIAGNOSIS.json")
    assert diagnosis["status"] == "OPENED_ONLY"
    end = run.begin(1, 4500)
    caps = run.bind()
    pairs, answers, selections = inputs()
    opened_en, opened_fi = baseline.OPENED
    plant_tags = (*run.OLD_EN, opened_en, *run.OLD_FI, opened_fi, baseline.REPLAY)
    null_bases = (opened_en, *run.OLD_EN)
    run.checkpoint("CHANGE", status="DECLARED_BEFORE_NAME_TRIALS",
                   diagnosis=pin(run.OUT / "DIAGNOSIS.json"),
                   settings=settings(), baseline_caps=caps,
                   reason="The best reset assignment depends on the move rows. "
                          "Match the reset permutation conditionally when testing alternate rows, "
                          "then rerank glyph paths again.",
                   opened_plants=plant_tags, opened_shuffles=[tag+"-shuffle" for tag in null_bases])

    cases, grades, shuffles = {}, {}, {}
    for tag in plant_tags:
        pair = pairs[tag]
        before = selections[tag]
        assert prefix_hits(read(pair[0]), read(run.file_of(before["proposal"]))) == before["prefix_hits"]
        selected = run.rename(tag, pair, before, end)
        cases[tag] = v2.primary_and_repair(tag, pair, selected, caps, end)
        truth = read(answers[tag])
        guess = read(run.file_of(selected["proposal"]))
        grades[tag] = baseline.grade_case(cases[tag], read(pair[0]), truth) | dict(
            before_supplied_hits=before["prefix_hits"], supplied_hits=selected["prefix_hits"],
            before_reset_names=sum(x == y for x, y in
                                   zip(read(run.file_of(before["proposal"]))["q"], truth["q"], strict=True)),
            reset_names=sum(x == y for x, y in zip(guess["q"], truth["q"], strict=True)),
            primary=cases[tag]["primary"]["status"],
            repair=cases[tag].get("repair", {}).get("status", "UNRUN"),
            name_step=selected["name_step"]["status"])
        run.checkpoint("DEVELOPMENT_PROGRESS", status="OPENED_ONLY", cases=cases, grades=grades,
                       shuffles=shuffles)
    for tag in null_bases:
        shuffles[tag+"-shuffle"] = v2.matched_shuffle(tag, pairs, cases[tag]["selection"],
                                                    caps["shuffle"], end)
        run.checkpoint("DEVELOPMENT_PROGRESS", status="OPENED_ONLY", cases=cases, grades=grades,
                       shuffles=shuffles)
    english = sum(grades[tag]["qualifying"] for tag in run.OLD_EN)
    regressions = all(grades[tag]["qualifying"] for tag in (*run.OLD_FI, opened_fi, baseline.REPLAY))
    no_shuffle = all(row["status"] in ("PROVED_KEYLESS", "TIME_CAP") for row in shuffles.values())
    reliable = all(row["name_step"] not in ("ERROR", "TIME_CAP") for row in grades.values())
    passed = english > 0 and regressions and no_shuffle and reliable
    cause = None
    if not english:
        cause = ("The bounded conditional name reassignment did not find a qualifying legal key "
                 "for either graded English miss. The oracle scores isolate dependence on the "
                 "move rows. A reset permutation scored with the v2 rows cannot restore the planted replay.")
    elif not passed:
        cause = "A Finnish read, the 43-card regression, or a shuffle control failed under the name step."
    run.checkpoint("STAGE1", status="PASS_V3" if passed else "DID_NOT_PASS_V3",
                   english_qualifying=english, tests_passed=dict(regressions=regressions,
                                                                 no_shuffle_key=no_shuffle,
                                                                 name_step_completed=reliable),
                   cases=cases, grades=grades, shuffles=shuffles, cause=cause)
