"""Translate the released letter ties into crib costs and witness rejections."""

from collections import Counter
from unittest.mock import patch

import cw1891_precheck
import cw1891_intake
from cw1891_metrics import Geometry
from cw1891_run import design_curves, eye_curves, reference
from ft1578_runtime import pin, read
from rh1951_runtime import ROOT, begin, checkpoint, receipt, remaining, setup
from rh1951_scripture import asset, run as filter_scripture


CRIB = ROOT / "results/cribworth_1891_20261127"
LANGUAGES = ("English", "Finnish")
BASELINE = {"English": [327, 397], "Finnish": [324, 370]}


def crib_study(previous):
    try:
        return read(asset(previous["curves"]))["natural"], "byte-verified archived 1891 curve"
    except FileNotFoundError:
        intake = read(CRIB / "cw1891_INTAKE.json")

        def input_json(label):
            spec = intake["files"][label]["local"]
            return read(asset(spec))

        results = {}
        with patch.object(cw1891_precheck, "input_json", input_json), \
                patch.object(cw1891_intake, "input_json", input_json):
            for tag in cw1891_precheck.LANGUAGE:
                remaining()
                text, geometry = cw1891_precheck.practice(tag)
                refs, historical, _ = reference(tag, text, geometry)
                expected = previous["results"]["natural"]["decks"][tag]
                assert refs == expected["reference"] and historical == expected["reference_one_hop"]
                results[tag] = dict(reference=refs, curves=design_curves(text, geometry))
        return results, "1891 natural curves rebuilt from pinned practice inputs"


def crossing(result):
    return {lang: [result["tree_prefixes"][lang]["thresholds"][q]["crib_for_distinct_pairs"]
                   for q in ("480", "600")] for lang in LANGUAGES}


def costs(ties):
    previous = read(CRIB / "cw1891_STAGE1.json")
    baseline = read(CRIB / "cw1891_STAGE2.json")
    study, mode = crib_study(previous)
    refs = previous["results"]["natural"]["languages"]
    hard = Geometry(ties["lengths"], ties["forks"], [])
    assert len(hard.classes) == baseline["hard_classes"] == 918
    hard_result = eye_curves(hard, hard, study, refs)
    assert crossing(hard_result) == BASELINE
    assert crossing(baseline["hard"]) == BASELINE
    geometries = {"hard": hard, "hard_plus_released": Geometry(hard.lengths, hard.forks, ties["released"]),
                  "revised_windows": Geometry(hard.lengths, hard.forks, ties["revised_window_edges"]),
                  "revised_windows_plus_released": Geometry(hard.lengths, hard.forks,
                                                             ties["revised_window_edges"] + ties["released"])}
    results = {"hard": hard_result}
    for name, geometry in geometries.items():
        if name != "hard":
            remaining()
            results[name] = eye_curves(hard, geometry, study, refs)
    return dict(curve_mode=mode, archived_curve_pin=previous["curves"],
                historical_summary=pin(CRIB / "cw1891_STAGE2.json"),
                classes={name: len(geometry.classes) for name, geometry in geometries.items()},
                tree_guesses={name: crossing(result) for name, result in results.items()},
                all_placements=results)


def known_text(decks):
    rows = {}
    for law in decks[0]["laws"]:
        counts = Counter()
        failed = []
        for deck in decks:
            law_row = deck["laws"][law]
            _, accepted_true, accepted_false = law_row["counts"]["related"]
            assert accepted_false == len(law_row["false_related"])
            counts["decks"] += 1
            counts["no_ties"] += accepted_true + accepted_false == 0
            counts["survives"] += accepted_false == 0
            if accepted_false:
                failed.append(dict(deck=deck["label"], different_loci=law_row["false_related"]))
        rows[law] = dict(counts, false_rejections=failed)
    return dict(laws=rows, all_true_texts_survive=all(not row["false_rejections"] for row in rows.values()))


def run():
    begin("STAGE4")
    assert read(receipt("STAGE2"))["status"] == "PASS"
    assert read(receipt("STAGE3"))["status"] == "APPLICATION_COMPLETE"
    assert not receipt("STAGE4").exists()
    ties = read(receipt("TIES"))
    assert ties["status"] == "FROZEN_APPLICATION"
    decks = read(receipt("DECKS"))
    practice = known_text(decks)
    crib = costs(ties)
    checkpoint("CRIB", "MEASURED", **crib)
    scripture = filter_scripture(ties, read(receipt("SEEDS"))["shuffle"])
    checkpoint("SCRIPTURE", "COMPARED", error_control=practice, **scripture)
    checkpoint("STAGE4", "MEASURED" if practice["all_true_texts_survive"] else "TRUE_TEXT_CONTROL_FAILED",
               crib=pin(receipt("CRIB")), scripture=pin(receipt("SCRIPTURE")),
               no_legal_reencryption_attempted=True, no_readable_plaintext=True)


if __name__ == "__main__":
    setup()
    run()
