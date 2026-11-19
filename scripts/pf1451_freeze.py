"""Record the fixed portfolio decision procedure before scoring its union."""
from pathlib import Path

from pf1451_pool import (
    FRESH, OPENED, OUT, SCRAMBLE_SEED, check, checkpoint, pin, read, verified,
)


def main():
    stage0 = OUT / "STAGE0.json"
    preflight = read(stage0)
    check(preflight["status"] == "PASS" and not (OUT / "FREEZE.json").exists(), "Stage 0 or freeze state invalid")
    checkpoint("STAGE1_START", status="RUNNING")
    archive = OPENED / "launch_tree"
    output = read(FRESH / "JOB_SEALED_OUTPUTS.json")
    entry = next(row for row in output["case_seals"] if row["case"] == "en0")
    seal = read(verified(entry["file"], archive))
    native_path = next(verified(p, archive) for p in seal["files"] if p["path"].endswith("/native.json"))
    native = read(native_path)
    check(native["maximum_depth"] == 121 and native["distinct_texts"] == 0, "Archived pilot endpoint differs")
    root = read(Path("results/clauselean_1420_20261118/STAGE0.json"))["root_build"]["binary"]
    verified(root)
    sources = ("pf1451_freeze.py", "pf1451_pool.py", "pf1451_fresh.py",
               "cg1426_pool.py", "te1444_model.py", "te1444_search.py", "lr1434_score.py",
               "mc1383_run.py", "cn1420_stages.py", "bt1440_run.py", "to1442_search.py",
               "lb1394_common.py", "sl1450_audit.py")
    checkpoint(
        "FREEZE", status="FROZEN_BEFORE_UNION_SCORING", stage0=pin(stage0),
        implementation=[pin(Path("scripts") / name) for name in sources], root_program=root,
        lineage=dict(clause="1426 adaptive plain B/P", tail="1444 freeze 79bacf8d5, unchanged TAILENC",
                     fg="1436 and archived opened 1438, frozen fg1412"),
        framing=dict(cards=29, alphabet=27, law="L1249", supplied_readers=True, names_unknown=True,
                     known_prefix_letters=385, total_letters=1027, messages=9),
        union=dict(
            records="All saved clause/P and TAILENC span certificates, including eligible saved incumbents, "
                    "and all saved fg records. Replay every available witness independently across all nine "
                    "messages before digest deduplication. Keep original records, including replaced leaders, "
                    "in the union. Clause encounter order first, fg second; stable order on exact score ties.",
            archived_evictions="Keep scores, ordinals and digests for evictions, and attribute duplicate digests "
                              "with an available legal witness to both sources. Prove after deduplication "
                              "that every unavailable witness lies below rank 20, and fail if this cannot "
                              "be proved. Report accuracy only for witnesses with a retained full text.",
            selector="Apply frozen C1: R2 first, else guarded R0. Same canonical 1394 tables and -2.46 floor.",
            success="At least 1007/1027 correct and every differing letter proved equivalent by both legal "
                    "keys re-encrypting all nine. 3/4 in each panel plus clean controls. A return below "
                    "1007 is a wrong return and stops the portfolio."),
        settings=dict(
            pilot_case="en0", pilot_search_seconds=600, full_search_seconds=1800,
            full_repair_seconds=1200, per_case_solver_seconds=3000, rooted_prefix_export_seconds=90,
            workers=1, solver_threads=1, per_child_watchdog_bytes=4 << 30, disk_floor_bytes=6 << 30,
            repair="Unchanged 1444 CP-SAT model, bigrams and rank caps, stable three lowest mean hidden "
                   "R2 messages, releases 16, 32 and whole, strict R2 gain to change leaders. "
                   "Use the requested 1437 total repair cap of 1200 seconds.",
            order=["en0 pilot", "en1", "fi1", "en0", "null_en0", "fi0", "SHUFFLED"],
            optional_drop_order=["fi0", "SHUFFLED"],
            en0_full="Independent full search. Include eligible pilot certificates in the opened practice "
                     "union because the pilot is an extra explicitly budgeted step."),
        pilot_native=dict(receipt=pin(native_path), maximum_depth=native["maximum_depth"],
                          best_search_fixed=native["best_search_fixed"]),
        pilot_stop="Go on a legal certificate or if the clause trace lower bound on fixed move cells "
                   "(29 per fully fixed unsupplied row) exceeds both its root and the fg1412 maximum. "
                   "fg1412's 121 binary/multivalued key branch decisions and SAT/CDCL solver depth "
                   "use different scales. Fixed move cells give a common progress measure.",
        controls=dict(
            nulls="Saved 1400 null and opened FRESHGATE38 null use their corresponding engine unions. "
                  "C1 must abstain. A pilot stop leaves the latter as an archive-only result.",
            shuffled="Repeat tail repair with the frozen SHUFFLED weights on the first full practice "
                     "plant in order with a clause leader. Report its separate union and require "
                     "any return to meet the same accuracy/equivalence rule.",
            scrambled=f"For every tested old dev plant, seed {SCRAMBLE_SEED} applies the same "
                      "per-message hidden-position permutation to every retained full text for scoring "
                      "only, preserving all prefixes and hidden-letter histograms. C1 must abstain. "
                      "This control excludes hash/score-only records because symbols are unavailable "
                      "and their original scores cannot rank permuted texts."),
        conditional_handoff="Four new unseen books plus a matched null. Full witnesses, sealed planted "
                            "compatibility trace. fg1412 14400 s plus clause 3000 s search/repair per case, "
                            "17400 s plus at most 90 s root export. Lane 3 submits separately.",
    )


if __name__ == "__main__":
    main()
