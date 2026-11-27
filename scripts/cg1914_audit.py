"""Compare the sealed step 1914 releases to the synthetic planted schedules."""
from collections import defaultdict
from pathlib import Path
import re

from cg1914_intake import WD, WR, WORK, begin, checkpoint, load, receipt, setup
from ft1578_runtime import GIB, pin, read, verify
from rc1879_moves import equivalent_row
from wr1784_rule import bans


def missing_rows(entry):
    packet, truth, menus = (load(entry[name]) for name in ("packet", "truth", "menu"))
    observed = bans(packet["crib"], packet["ciphertext"], packet["a"])
    fixed = dict(packet["moves"])
    missing = []
    for row, options in enumerate(menus):
        if truth["T"][row] in options:
            continue
        if not any((row not in fixed or move == fixed[row]) and
                   equivalent_row(packet, truth, row, move, observed[row]) for move in options):
            missing.append(row)
    return missing


def audit():
    decisions = read(receipt("DECISIONS"))
    assert decisions and decisions["status"] == "SEALED"
    for tag, decision in decisions["decks"].items():
        if decision["status"] != "NOT_RUN":
            seal = read(receipt(f"SEALED_{tag}"))
            assert seal is not None
            if seal["raw"]:
                verify(seal["raw"])
    begin("STAGE4", decisions=pin(receipt("DECISIONS")))
    archived_en = WR / "wr1910_ORACLE.json"
    prior_en = read(archived_en)["outcomes"]
    prior_360 = defaultdict(list)
    table_pin = verify(read(WD / "wd1909_STAGE4.json")["recall_targets"])
    for tag, value in re.findall(r"^\| (FA-360|FB-360) \| (\d+) \|",
                                 Path(table_pin["path"]).read_text(), re.M):
        prior_360[tag].append(int(value))
    assert len(prior_360["FA-360"]) == 15 and len(prior_360["FB-360"]) == 13
    results = {}
    for tag, entry in read(receipt("INPUTS"))["decks"].items():
        decision = decisions["decks"].get(tag, {})
        release_round = {}
        for step in decision.get("search", {}).get("rounds", []):
            for row in step.get("released", []):
                assert row not in release_round
                release_round[row] = step["round"]
        assert set(release_round) == set(decision.get("released", []))
        if "truth" not in entry:
            results[tag] = dict(status=decision.get("status", "GATED"), release_round=release_round,
                                reason="Matched shuffles have no planted schedule.")
            continue
        missing = missing_rows(entry)
        if tag in prior_en:
            assert missing == prior_en[tag]["A"]["missing_independent_replay_moves"]
        prior_missing = prior_360.get(tag)
        if prior_missing:
            assert set(prior_missing) <= set(missing)
        captured = [row for row in missing if row in release_round]
        extra = sorted(set(release_round) - set(missing))
        results[tag] = dict(status=decision.get("status", "GATED"), release_round=release_round,
                            missing_arm_A=missing, archived_missing_union_B=prior_missing,
                            missing_released=captured, missing_unreleased=sorted(set(missing) - set(captured)),
                            released_with_menu_equivalent=extra,
                            precision=len(captured) / len(release_round) if release_round else None,
                            missing_row_release_round={row: release_round.get(row) for row in missing})
    checkpoint("ORACLE", status="POST_DECISION", decks=results, sources=[pin(archived_en), table_pin],
               scope="A single-row substitution must replay all nine planted texts with the planted "
                     "reset and all other moves fixed. Coordinated or different-reset keys can differ.")


def retain():
    files = [path for path in sorted(WORK.rglob("*")) if path.is_file()]
    original = sum(path.stat().st_size for path in files)
    size = original
    removed = []
    disposable = [path for path in files if path.is_relative_to(WORK / "tmp")]
    for path in sorted(disposable, key=lambda p: p.stat().st_size, reverse=True):
        if size <= GIB:
            break
        spec = pin(path)
        path.unlink()
        size -= spec["bytes"]
        removed.append(spec)
    assert size <= GIB
    return checkpoint("RETENTION", status="RECORDED", original_bytes=original, retained_bytes=size,
                      pruned=removed, files=[pin(path) for path in files if path.exists()],
                      material="Frozen synthetic packets, clue masks, menus, evaluator files, native "
                               "deadline library and owned solver logs/progress/outputs.")


if __name__ == "__main__":
    setup()
    audit()
    retained = retain()
    checkpoint("STAGE4", status="COMPLETE", oracle=pin(receipt("ORACLE")),
               retention=pin(receipt("RETENTION")),
               measured_cpu_s=round(read(receipt("DECISIONS"))["step_cpu_s"] + retained["invocation_cpu_s"], 6))
