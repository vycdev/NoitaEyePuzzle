"""Audit the 840/868 crops and commit the frozen proposal and ending rule."""

import sys

from nj1606_common import replay
from nj1606_prepare import cuts_for
from ss1686_moves import ITERATIONS, SMOOTH_SEED
from ss1686_run import seal

from lt1698_endings import ENDING_CAP, MODEL_DIR, RULE, candidates, closure_stats, scan, witness
from lt1698_packets import BASE, archived, assets, opened
from lt1698_runtime import (ENDINGS, LABELS, OLD, OUT, ROOT, STOCK, TMP, awake, boundary,
                           checkpoint, child, external, hard_end, pin, read, setup,
                           success, verify, write)

LEVELS = (840, 868)
ARMS = ("P8", "R6")
PROPOSAL_CAP = 600
ARM_CAP = 900
MIN_CORRECT = 1007
SEALED_MIN_REMAINING = 4800
SOURCE_SEED = 1698000000
HIDING = ROOT / "results/sealed840_1669_20261123/PROTOCOL.json"
LANGUAGE_FREEZE = ROOT / "results/topkpair660_1693_20261123/FREEZE.json"
FILES = tuple(sorted(path for path in (ROOT / "scripts").glob("lt1698_*")
                     if path.name != "lt1698_close.py"))
EXCLUDED = ("prefixrepair43_1695", "rowrefute57_1697", "wholetext57_1694")


def at(spec):
    return ROOT / verify(spec)["path"]


def stage0():
    end = boundary("STAGE0", hard_end() - 12600 + 1800)
    reference = read(HIDING)["law"]
    assert list(cuts_for(840)) == reference["supplied_cuts"]
    write(OUT / "ENDING_RULE.json", dict(rule=RULE, nominal_scan_and_score_caps_each=ENDING_CAP, scorer=pin(LANGUAGE_FREEZE)))
    inherited = assets()
    archives = archived()
    compile_timing = external(("clang++", "-O3", "-std=c++17", ROOT / "scripts/lt1698_endings.cpp",
                               "-o", ENDINGS), "build-endings", min(45, end - awake()))
    success(compile_timing)
    results, known, endings = {}, {}, {}
    for level in LEVELS:
        panel = opened(archives, level, end)
        results[str(level)] = panel
        for tag, spec in panel["answers"].items():
            answer = at(spec)
            packet, root = [at(panel["inputs"][tag][name]) for name in ("packet", "root")]
            output = TMP / f"{tag}.known.json"
            timing = child("lt1698_worker.py", ("known", output, packet, root, answer),
                           f"known-{tag}", min(180, end - awake()))
            success(timing)
            item = read(output)
            assert item["planted_prefix_sat"] and item["changed_prefix_unsat"]
            assert item["single_supplied_cell_change_rejected"]
            known[tag] = item | dict(timing=timing, supplied=level)
            data, key = read(packet), read(answer)
            rows, by_key = scan(data, key, TMP, end, f"planted-{tag}")
            # Independently replay a witness for each variable position and the farthest reading.
            stats = closure_stats(rows)
            reference_text = b"".join(rows[0][3])
            verified = set()
            for candidate in rows[1:]:
                changed = {i for i, (before, after) in enumerate(
                    zip(reference_text, b"".join(candidate[3]), strict=True)) if before != after}
                if changed - verified or candidate[0] == stats["max_difference_key_index"]:
                    replay(data, witness(key, candidate), "L1249")
                    verified.update(changed)
            assert len(verified) == stats["variable_positions"]
            endings[tag] = by_key | stats | dict(hidden=1027 - level,
                    universal_difference_upper_bound=1027 - level, independently_witnessed=len(verified))

    tiny, specimens = TMP / "tiny.json", TMP / "tiny-packets.json"
    timing = child("lt1698_worker.py", ("tiny", tiny, specimens), "tiny", min(180, end - awake()))
    success(timing)
    audit = read(tiny)
    audit["timing"] = timing
    for item in read(specimens):
        rows, counts = scan(item["packet"], item["key"], TMP, end, f"tiny-{item['case']}")
        expected = {tuple(map(bytes, entry)) for entry in item["readings"]}
        assert {row[3] for row in rows} == expected
        audit["cases"][item["case"]]["ending_readings"] = counts["distinct_readings"]
    assert awake() < end
    checkpoint("STAGE0", status="PASS", panels=results, known=known, endings=endings, tiny=audit,
               inherited=inherited, archives=archives, compile=compile_timing, ending_binary=pin(ENDINGS))


def stage0_joint():
    """Extend the exact one-row counts with legal simultaneous-row witnesses."""
    end = boundary("STAGE0_JOINT", hard_end() - 12600 + 1800)
    preflight = read(OUT / "STAGE0.json")
    assert preflight["status"] == "PASS"
    certificates = {}
    for panel in preflight["panels"].values():
        for tag, spec in panel["answers"].items():
            packet, truth = read(at(panel["inputs"][tag]["packet"])), read(at(spec))
            initial = preflight["endings"][tag]
            rows, _ = candidates(at(initial["readings"]), truth, list(map(len, packet["crib"])))
            base = b"".join(rows[0][3])

            def distance(entry):
                text = b"".join(entry[3])
                return sum(before != after for before, after in zip(base, text, strict=True))

            start = next(row for row in rows if row[0] == initial["max_difference_key_index"])
            key = witness(truth, start)
            maximum = distance(start)
            steps = []
            for depth in (2, 3):
                if maximum == 0:
                    break
                rows, evidence = scan(packet, key, TMP, end, f"joint-{tag}-depth{depth}")
                choice = max(rows, key=lambda row: (distance(row), -row[0]))
                best = distance(choice)
                assert best >= maximum
                steps.append(evidence | dict(best_distance=best, best_key_index=choice[0]))
                if best == maximum:
                    break
                key = witness(key, choice)
                replay(packet, key, "L1249")
                maximum = best
            path = TMP / f"farthest-{tag}.json"
            write(path, key)
            replay(packet, key, "L1249")
            certificates[tag] = dict(one_row_maximum=initial["max_single_reading_differences"],
                                     certified_joint_maximum=maximum, steps=steps,
                                     differing_rows=sum(x != y for x, y in zip(truth["T"], key["T"], strict=True)),
                                     witness=pin(path))
    assert awake() < end
    checkpoint("STAGE0_JOINT", status="PASS", cases=certificates,
               scope="Two farthest-reading expansions around the planted fixed-reset one-row neighborhood. "
                     "Distances are witnessed bounds. Joint-row and reset alternatives were not exhausted.")


def stage1():
    from lt1698_run import ending_selection, open_grade, qualifies

    end = boundary("STAGE1")
    stage = read(OUT / "STAGE0.json")
    assert stage["status"] == read(OUT / "STAGE0_JOINT.json")["status"] == "PASS"
    regressions = {}
    for label in LABELS:
        item = stage["archives"][label]
        packet, raw, answer = [at(item[field]) for field in ("packet", "witness", "answer")]
        directory = TMP / f"899-regression-{label}"
        directory.mkdir(exist_ok=True)
        snapshot = read(raw)
        selected = ending_selection(packet, raw, label[:2], directory, end, snapshot["pins"])
        assert selected["status"] == "COMPLETE"
        score = open_grade(dict(status="REPLAY", snapshot=pin(raw), ending=selected), packet, read(answer))
        original = item["correct_at_899"]
        regressions[label] = dict(stock_correct=original, selected_correct=score["correct"], selection=selected,
                                  passed=qualifies(score) and score["correct"] >= original)
    unchanged_or_better = all(row["passed"] for row in regressions.values())
    checkpoint("STAGE1", status="PASS" if unchanged_or_better else "REGRESSION", archived_regressions=regressions)
    assert unchanged_or_better, "The frozen language rule worsened an archived 899-letter grade"
    source_freeze = read(OLD / "FREEZE.json")
    paths = [*FILES, BASE, STOCK, HIDING, LANGUAGE_FREEZE, OLD / "FREEZE.json",
             OLD / "SEALED_INPUTS.json", OLD / "SEALED_DECISIONS.json", OLD / "SEALED_SOURCES.json",
             ROOT / "scripts/ps1648_selector.py", ROOT / "scripts/tk1693_search.py",
             ROOT / "scripts/ss1691_packets.py"]
    dependencies = (*stage["inherited"]["inherited_scripts"].values(), *stage["inherited"]["assets"],
                    stage["ending_binary"], *map(pin, paths), *read(LANGUAGE_FREEZE)["models"],
                    *(item for name, item in source_freeze["dependencies"].items() if name.endswith(".so")))
    freeze = dict(status="FROZEN_BEFORE_OPENED_SEARCH", cards=37, alphabet=27, model="L1249",
                  levels=list(LEVELS), cuts={str(x): cuts_for(x) for x in LEVELS},
                  reader="floor(37 * letter / 27)",
                  hiding="Largest remainder on nine body lengths, ties by body index (1669).",
                  proposal=dict(seed=SMOOTH_SEED, iterations=ITERATIONS, cap_seconds=PROPOSAL_CAP,
                                matched="Reuse the identical supplied-prefix proposal for the pair."),
                  arms=dict(P8="Stock 1696, eight most frequent variable rows, ties by letter index",
                            R6="Stock 1696, report only, at most six whole row changes"),
                  arm_cap_seconds=ARM_CAP, ending_rule=pin(OUT / "ENDING_RULE.json"),
                  schedule=dict(order="840 P8 then 840 R6. Use 868 only when 840 fails. "
                                      "At a passing level, seal a fresh 2+2 and matched shuffles. "
                                      "Search sealed P8 only with 4800 awake seconds remaining at stage entry.",
                                total_awake_seconds=12600, closeout_reserve_seconds=240,
                                reserve_per_pending_proposal_seconds=130,
                                reserve_per_pending_arm_seconds=105,
                                reserve_for_fallback_after_840_p8_failure_seconds=2400,
                                source_packet_reserve_seconds=480, report_arm_minimum_reserve_seconds=840),
                  read="At least 1007/1027, and the planted and selected legal keys each replay all nine "
                       "ciphertexts. Every residual is thereby certified equivalent.",
                  opened_pass="P8 reads at least three of four. All four matched shuffles exhaust or cap "
                              "keyless under both arms.",
                  sealed_pass="P8 reads at least three of four. All four matched shuffles exhaust or cap keyless.",
                  source_seed=SOURCE_SEED, source_rule="1696 public edition rules and early Finnish ID/title filter",
                  sealed_commitments="Input hashes before search. Committed decisions before reading answers to grade.",
                  synthetic_only=True, excluded_task_receipts=list(EXCLUDED),
                  dependencies={item["path"]: item for item in dependencies},
                  stage0=pin(OUT / "STAGE0.json"), stage0_joint=pin(OUT / "STAGE0_JOINT.json"),
                  stage1=pin(OUT / "STAGE1.json"))
    write(OUT / "FREEZE.json", freeze)
    receipts = [OUT / f"{name}.json" for name in (
        "START", "STAGE0_START", "ENDING_RULE", "STAGE0", "STAGE0_JOINT_START", "STAGE0_JOINT",
        "STAGE1_START", "STAGE1", "FREEZE")]
    revision = seal([*FILES, *receipts], "Freeze the 840 and 868 letter 37-card puzzle panels")
    print("Freeze committed", revision, flush=True)


if __name__ == "__main__":
    setup()
    command = sys.argv[1]
    try:
        {"stage0": stage0, "stage0_joint": stage0_joint, "stage1": stage1}[command]()
    except Exception as exc:
        checkpoint(f"{command.upper()}_FAILURE", status="STOPPED_PREFLIGHT", error=repr(exc))
        raise
