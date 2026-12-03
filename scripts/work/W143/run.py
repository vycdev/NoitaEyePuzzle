"""Run controls, seal Eye predictions, and grade them in separate processes."""

import argparse
from time import perf_counter

from scripts.work.W143 import plants, replay, screen


CONTROLS = screen.RESULTS / "controls.json"
SEALED = screen.RESULTS / "predictions.json"
REPORT = screen.RESULTS / "eye.json"


def controls():
    start = perf_counter()
    report = plants.controls()
    replay.replay_null_order()
    report["seconds"] = perf_counter() - start
    screen.write_json(CONTROLS, report)
    print(f"Controls passed: {report['passed']} in {report['seconds']:.3f} s")
    assert report["passed"]


def seal_eye():
    start = perf_counter()
    assert screen.read_json(CONTROLS)["passed"]
    bodies = screen.eye_bodies()
    prepared = screen.prepare_menu(bodies)
    digest = screen.write_json(SEALED, prepared)
    print(f"Sealed {digest} in {perf_counter() - start:.3f} s")


def grade_eye():
    start = perf_counter()
    assert screen.read_json(CONTROLS)["passed"]
    prepared = screen.read_json(SEALED)
    bodies = screen.eye_bodies()
    independent = replay.physical_eye()
    assert bodies == independent
    fork_counts = screen.verify_openings(independent)
    verifier = replay.verifier(independent, prepared)
    observed = screen.grade_menu(bodies, screen.PAIRS, prepared)
    verifier(screen.PAIRS, observed)
    null = screen.null_menus(bodies, prepared, observed, verifier)
    observed_score = screen.max_score(observed, 3)
    totals = {str(cap): screen.menu_totals(observed, cap) for cap in screen.CAPS}
    if observed_score >= 2 and null["arms"]["3"]["p"] <= 0.05:
        verdict = "SIGNAL"
    elif totals["3"]["joint_with_training"] == 0:
        verdict = "NOTHING"
    else:
        verdict = "UNCLEAR"

    report = {
        "verdict": verdict,
        "subject_offset": screen.SUBJECT,
        "confirmer_offset": screen.CONFIRMER,
        "pairs": screen.PAIRS,
        "opening_pair_depths": fork_counts,
        "independently_extracted_trigrams_including_frames": sum(map(len, independent)) + len(independent),
        "predictions_sha256": screen.file_hash(SEALED),
        "training_legal_pair_counts": {
            str(cap): sum(row["training"]["chart"] is not None for row in prepared[str(cap)])
            for cap in screen.CAPS
        },
        "observed_scores": {str(cap): screen.max_score(observed, cap) for cap in screen.CAPS},
        "totals": totals,
        "observed": observed,
        "null": null,
        "seconds": perf_counter() - start,
    }
    screen.write_json(REPORT, report)
    print(f"{verdict}: score {observed_score}, p={null['arms']['3']['p']:.3f}, "
          f"{totals['3']['joint_with_training']} joint held-out matches in {report['seconds']:.3f} s")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "seal-eye", "grade-eye"))
    stage = parser.parse_args().stage
    {"controls": controls, "seal-eye": seal_eye, "grade-eye": grade_eye}[stage]()


if __name__ == "__main__":
    main()
