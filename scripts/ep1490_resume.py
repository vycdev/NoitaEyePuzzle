"""Finish pilot comparison from sealed outputs after the archived path adapter error."""
from pathlib import Path

from ep1490_grade import grade_panel, previous_trials
from ep1490_run import MINIMUM, PILOT, baseline_1488, verify_freeze
from ep1490_watch import OUT, checkpoint, setup
from sc1409_replay_io import read, verify


def archived_with_paths(label):
    arms = baseline_1488(label)
    for row in arms.values():
        row["output"]["path"] = Path(row["output"]["path"])
    return arms


def resume():
    setup()
    assert not (OUT / "STAGE1.json").exists()
    entries = verify_freeze()
    seals = read(OUT / "PILOT_SEAL.json")["cases"]
    prior = read(OUT / "PILOT_DECISIONS.json")["cases"]
    checkpoint("PILOT_COMPARISON_RESUME", status="SEALED_REPLAY",
               reason="The archived comparison passed a string to a Path-only reader.",
               action="Normalize only archived output paths. Keep the engine, solver outputs, and selector frozen.")
    grades = grade_panel("pilot_regrade", entries, seals, use_proofs=False)
    new = read(OUT / "PILOT_REGRADE_DECISIONS.json")["cases"]
    for label in seals:
        before, after = (read(verify(spec)["path"]) for spec in (prior[label], new[label]))
        assert before == after
    comparisons = previous_trials(PILOT, entries, archived_with_paths)
    for case in comparisons.values():
        for row in case["1488"].values():
            row["output"]["path"] = str(row["output"]["path"])
    go = (any((row["best_correct"] or 0) >= MINIMUM or row["C1"] for row in grades.values())
          or grades["opened_en0"]["certificates"] > 0)
    checkpoint("STAGE1", status="CONTINUE" if go else "STOP_RULE", cases=grades, comparisons=comparisons,
               solver_reruns=0)
    if not go:
        checkpoint("STAGE2", status="HELD_BY_PILOT", opened_run=0, dev_run=0, nulls_run=0, union_run=False)
        checkpoint("STAGE3", status="HELD_BY_STAGE2", packets_generated=0, solver_calls=0)


if __name__ == "__main__":
    resume()
