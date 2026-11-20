"""Audit the published practice gate without reopening its evaluator seed."""
from collections import Counter
from math import ceil
import os
from stat import S_IMODE

import fr1523_precheck as step
import pr1521_run as run
from pr1521_fresh import INPUTS, PLAN, SEAL, SEED
from sc1409_replay_io import text_hash


def published_gate():
    directory = run.OUT
    opening = run.read(directory / "FRESH_GRADE_START.json")
    output_commit = opening["outputs_commit"]
    run.runtime.git("merge-base", "--is-ancestor", output_commit, "origin/main")
    commitments = {}
    for name in ("FRESH_RUN_START", "FRESH_ROOTS", "FRESH_INPUTS", "FRESH_POOLS", "FRESH_DECISIONS",
                 *(f"FRESH_SEARCH_{tag.upper()}" for tag in run.CASES)):
        path = directory / f"{name}.json"
        assert run.committed(path, output_commit) == output_commit
        commitments[name] = run.pin(path)
    grade_path = directory / "FRESH_GRADE.json"
    grade_commit = run.committed(grade_path, "origin/main")
    assert run.committed(directory / "FRESH_GRADE_START.json", "origin/main") == grade_commit
    assert grade_commit != output_commit
    run.runtime.git("merge-base", "--is-ancestor", output_commit, grade_commit)
    grade = run.read(grade_path)
    assert grade["outputs_commit"] == output_commit and opening["status"] == "OPENING_SEALED_OUTPUTS"
    decisions = run.read(directory / "FRESH_DECISIONS.json")
    assert run.checked(decisions["pools"]) == directory / "FRESH_POOLS.json"
    assert S_IMODE(SEED.stat().st_mode) == 0
    return grade, decisions["cases"], opening, dict(
        output_commit=output_commit, grade_commit=grade_commit,
        output_commitments=commitments, grade=run.pin(grade_path))


def audit_grade(grade, decisions):
    sealed = run.read(SEAL)
    assert run.checked(sealed["packets"]) == INPUTS
    assert run.checked(sealed["plan"]) == PLAN
    plan = run.read(PLAN)
    total = plan["framing"]["total"]
    cutoff = ceil(98 * total / 100)
    assert cutoff == plan["success"]["minimum_correct"] == 1007
    packets = run.read(INPUTS)
    layouts = {row["id"]: row for row in run.menu() if row["row_zero_legal"]}
    entries = run.read(run.OUT / "FRESH_ROOTS.json")["entries"]
    plants = {}
    for tag in run.CASES:
        record, decision = grade["cases"][tag], decisions[tag]
        assert record["rule"] == decision["rule"] and record["readable"] == decision["readable"]
        scores = [item[key] for item in record["layouts"].values()
                  for key in ("pre_best", "pinned_best") if item[key] is not None]
        best = max(scores, default=None)
        assert best == record["combined_best"]
        pick = record["pick"]
        certificate = None
        if pick:
            announced = decision["selected"]
            assert all(pick[field] == value for field, value in announced.items())
            layout = layouts[pick["layout"]]
            case = run.ro25_inputs.clamped(run.from_data(packets[tag]), layout)
            key = run.read(run.checked(announced["witness"]))
            assert all(key["q"][i] == x for i, x in case.names.items())
            assert all(key["T"][i] == row for i, row in case.moves.items())
            flat = run.replay(case.packet(), key)
            assert flat == run.c1.verify_key(case, key) and len(flat) == total
            assert text_hash(key["plaintext"]) == pick["text_sha256"]
            assert announced["exact_messages"] == len(case.ciphertext) == 9
            certificate = dict(layout=pick["layout"], arm=pick["arm"], rule=decision["rule"],
                               legal_key=True, exact_messages=9, text_sha256=pick["text_sha256"],
                               correct=pick.get("correct"), residuals_certified=pick.get("residuals_certified"))
            if tag != run.NULL:
                residuals = pick["residual_positions"]
                assert len(set(residuals)) == len(residuals) == total - pick["correct"]
                assert all(0 <= i < total for i in residuals)
                assert certificate["residuals_certified"] == len(residuals)
                assert best >= pick["correct"]
        else:
            assert decision["selected"] is None
        if tag == run.NULL:
            silent = bool(record["evaluable"] and not pick and not decision["readable"] and all(
                entry["root_state"] in ("ROOT_COMPLETE", "UNSAT") for entry in entries[tag].values()))
            assert silent == grade["shuffle_silent"]
            shuffle = dict(silent=silent, pick=certificate, above_readability_floor=decision["readable"],
                           distinct_texts=decision["distinct"], retained={k: v["root_state"]
                                                                        for k, v in entries[tag].items()})
            continue
        qualifies = bool(certificate and certificate["correct"] >= cutoff)
        miss = None if qualifies else ("selection" if best is not None and best >= cutoff else "search")
        plants[tag] = dict(best=best, pick=certificate, owner_qualifies=qualifies,
                           frozen_qualifies=record["qualifies"], wrong_pick=record["wrong_pick"],
                           miss=miss, frozen_miss=record["miss"], true_layout=record["true_layout"],
                           evaluable=record["evaluable"], above_readability_floor=decision["readable"],
                           distinct_texts=decision["distinct"], layouts=record["layouts"],
                           retained={k: v["root_state"] for k, v in entries[tag].items()})
    owner_passes = sum(row["owner_qualifies"] for row in plants.values())
    assert grade["passes"] == sum(row["frozen_qualifies"] for row in plants.values())
    wrong = sum(row["wrong_pick"] for row in plants.values()) + int(shuffle["pick"] is not None)
    assert wrong == grade["wrong_picks"]
    return dict(minimum_correct=cutoff, total=total, plants=plants, shuffle=shuffle,
                wrong_picks=wrong, owner_passes=owner_passes, frozen_passes=grade["passes"],
                owner_threshold_met=owner_passes >= plan["success"]["passes"] and shuffle["silent"],
                frozen_status=grade["status"])


def resources():
    fresh = run.WORK / "fresh"
    assert fresh.is_dir()
    launches = sorted(fresh.rglob("launch.json"))
    children = [run.read(path.with_name("child.json")) for path in launches]
    assert all(row["reaped"] and row["free_bytes"] >= 6 * run.GIB for row in children)
    toy = run.read(step.OUT / "STAGE0.json")["toy_child"]
    peak = max([toy, *children], key=lambda row: row["peak_rss_bytes"])
    included = sorted([*fresh.rglob("*"), *step.BULK.rglob("*"),
                       run.WORK / "handoff_clock.json"])
    paths = [path for path in included if path.is_file() and path.name != ".gitignore"]
    manifest = step.OUT / "BULK_MANIFEST.json"
    run.write(manifest, dict(
        files=[dict(run.pin(path), path=str(path.relative_to(run.ROOT))) for path in paths],
        reproduction="Sealed handoff in results/pinsolve25rw_1521_20261120/REPRODUCE.md",
        precheck="~/eyeloop/venv/bin/python -B scripts/fr1523_precheck.py",
        audit="~/eyeloop/venv/bin/python -B scripts/fr1523_closeout.py"))
    return dict(panel_children=len(children), precheck_children=1, all_reaped=True,
                max_workers=2, peak_child_rss_bytes=peak["peak_rss_bytes"],
                peak_child_argv=peak["argv"], minimum_free_before_child_bytes=min(
                    row["free_bytes"] for row in [toy, *children]),
                panel_child_awake_seconds=sum(row["awake_seconds"] for row in children),
                panel_watchdogs=dict(Counter(row["watchdog"] or "clean_exit" for row in children)),
                bulk_manifest=run.pin(manifest))


def main():
    run.setup()
    run.runtime.OUT, run.runtime.HARD = step.OUT, 14400
    os.environ["RO25B_HANDOFF_CLOCK"] = str(step.BULK / "clock.json")
    run.runtime.checkpoint("AUDIT_START", status="RUNNING")
    grade, decisions, opening, provenance = published_gate()
    run.runtime.checkpoint("STAGE1", status="COMPLETE", handoff_awake_seconds=opening["awake_seconds"],
                           grade_start_utc=opening["utc"], **provenance)
    audit = audit_grade(grade, decisions)
    limits = resources()
    run.runtime.checkpoint("STAGE2", status=audit["frozen_status"],
                           handoff_grade_awake_seconds=grade["awake_seconds"],
                           evaluator_awake_seconds=grade["awake_seconds"] - opening["awake_seconds"],
                           grade_utc=grade["utc"], **audit, **limits)


if __name__ == "__main__":
    main()
