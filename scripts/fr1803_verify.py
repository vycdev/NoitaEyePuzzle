"""Verify the frozen weights, pilot decision and seed replay for step 1803."""

import argparse
from contextlib import nullcontext
from math import ceil, fsum, isclose, log
from unittest.mock import patch

from fr1803_run import (
    CALIBRATION_QUANTILE, CONTROLS, EYE_ALPHA, EYE_REFERENCE, LANGUAGES, MAX_GAP, MODES,
    OUT, PILOT, TRAINING, WORK, awake, check, checkpoint, draw, read, verify,
)


def same(a, b):
    return isclose(a, b, abs_tol=1e-12, rel_tol=1e-12)


def direct_score(values, front, control):
    terms = []
    for j in range(MAX_GAP):
        event = values["events"][j]
        risk = values["risk"][j]
        terms.append(event * log(front[j] / control[j]))
        terms.append((risk - event) * log((1 - front[j]) / (1 - control[j])))
    return fsum(terms)


def main(record):
    check()
    previous = read(OUT / "STAGE0.json")
    frozen = read(OUT / "FREEZE.json")
    training = read(OUT / "TRAINING.json")
    pilot = read(OUT / "STAGE2.json")
    eye = read(OUT / "STAGE3.json")
    for item in frozen["dependencies"]:
        verify(item)
    verify(read(OUT / "STAGE1.json")["freeze"])
    assert previous["all_return_replay"]["returns"] == 678
    assert previous["all_return_replay"]["opportunities"] == 57686
    assert sum(cell["replays"] for cell in previous["control_regeneration"]) == 800
    for mode, values in training["rates"].items():
        for j, hazard in enumerate(values):
            by_lang = []
            for lang in LANGUAGES:
                pitch = training["cells"][lang]["pooled"][mode]
                by_lang.append((pitch["events"][j] + .5) / (pitch["risk"][j] + 1))
            assert same(hazard, sum(by_lang) / len(LANGUAGES))
    threshold = max(
        sorted(scores)[ceil(TRAINING * CALIBRATION_QUANTILE) - 1]
        for cell in training["cells"].values() for scores in cell["calibration_scores"].values()
    )
    assert threshold == frozen["threshold"] == training["threshold"]
    member = training["rates"][frozen["primary"]]
    control = [(a + b) / 2 for a, b in zip(*(training["rates"][m] for m in CONTROLS), strict=True)]

    hits, alarms = {}, {}
    score_checks = 0
    for saved in pilot["cases"]:
        replayed = draw(2, saved["language"], saved["index"], MODES)
        assert all(saved[k] == v for k, v in replayed.items())
        lang = saved["language"]
        scores = {mode: direct_score(values, member, control) for mode, values in saved["profiles"].items()}
        for mode, value in scores.items():
            assert same(value, saved["scores"][mode])
            assert (value > threshold) == saved["alarms"][mode]
            alarms[mode, lang] = alarms.get((mode, lang), 0) + (value > threshold)
            score_checks += 1
        for mode in MODES:
            for law in CONTROLS:
                key = (mode, lang, law)
                hits[key] = hits.get(key, 0) + (scores[mode] > max(threshold, scores[law]))

    for mode in MODES:
        for lang in LANGUAGES:
            tally = pilot["decisions"][mode][lang]
            assert tally["hits"] == {law: hits[mode, lang, law] for law in CONTROLS}
            assert tally["alarms"] == {law: alarms[law, lang] for law in (*CONTROLS, f"{mode}_shuffle")}
            assert tally["passes"] == (min(tally["hits"].values()) >= 8 and max(tally["alarms"].values()) <= 1)
    passed = all(cell["passes"] for cell in pilot["decisions"][frozen["primary"]].values())
    assert (pilot["status"] == "PASS") == passed
    assert len(pilot["cases"]) == PILOT * len(LANGUAGES)
    if record:
        assert (WORK / "eye_read_started").exists() == passed

    if passed:
        assert eye["status"] == "MEASURED_ONCE"
        verify(eye["controls"])
        cells = read(OUT / "EYE_CONTROLS.json")["cells"]
        tails = []
        for result, cell in zip(eye["comparisons"], cells, strict=True):
            assert len(cell["scores"]) == EYE_REFERENCE
            assert (result["language"], result["law"]) == (cell["language"], cell["law"])
            p = (1 + sum(value >= eye["score"] for value in cell["scores"])) / (EYE_REFERENCE + 1)
            assert p == result["upper_p"]
            tails.append(p)
            assert len(result["gaps"]) == MAX_GAP
            assert same(eye["score"], fsum(row["contribution"] for row in result["gaps"]))
        assert eye["upper_p_max"] == max(tails)
        assert eye["passes"] == (max(tails) <= EYE_ALPHA and eye["score"] > threshold)
    else:
        assert eye["status"] == "SKIPPED_FAILED_PILOT"
        assert not (OUT / "EYE_CONTROLS.json").exists()

    summary = dict(practice_sets_seed_replayed=len(pilot["cases"]), independent_pilot_scores=score_checks,
                   verified_cutoff=threshold, frozen_pins=len(frozen["dependencies"]),
                   raw_eye_reads_by_verifier=0)
    if record:
        checkpoint("VERIFY", "PASS", **summary)
    else:
        print(summary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true", help="Use a fresh clock and leave existing receipts in place")
    replay = parser.parse_args().replay
    clock = dict(start_awake=awake(), hard_awake_seconds=9000)
    with patch("fr1803_run.start", return_value=clock) if replay else nullcontext():
        main(record=not replay)
