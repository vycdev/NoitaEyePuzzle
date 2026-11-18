"""Apply committed GUARD38 rules to SELECT38's complete saved pool roster."""
from collections import Counter
import hashlib
import math

from gd1404_calibrate import PICK_ORDER, committed
from gd1404_clock import OUT, clock, load, pin, verify, write
from gd1404_guard import allows, features, np

PANEL = ("EN_a", "FI0", "EN_b", "FI_c", "FI_b")
PANEL_COHORT = "1400 portfolio"
EN1 = ("1398 fresh", "en1")


def key(row):
    return (row["cohort"], row["tag"])


def grade(row):
    returned = row["returned"]
    passing = returned and row["equivalent"] and (row["correct"] or 0) >= 1007
    assert row["false_accept"] == (returned and not passing)
    return dict(returned=returned, pass98=passing, false_accept=returned and not passing,
                correct=row["correct"], exact=row["exact"], equivalent=row["equivalent"],
                text_sha256=row["text_sha256"])


def score_saved():
    clock("Stage 2 begin", 2, begin=True)
    threshold_path = OUT / "GUARD_THRESHOLDS.json"
    threshold_commit = committed(threshold_path)
    freeze = load(threshold_path)
    assert freeze["pick_order"] == PICK_ORDER
    design = load(verify(freeze["design"]))
    for spec in design["implementation"] + design["model_pins"]:
        verify(spec)

    control = load(OUT / "STAGE1.json")
    assert control["threshold_commit"] == threshold_commit
    active = control["advance"]
    stage0_path = OUT / "STAGE0.json"
    stage0 = load(stage0_path)
    assert stage0["status"] == "PASS"
    saved = load(verify(stage0["quarantined_r0_selections"]))
    selected = {key(row): row for row in saved}
    assert len(selected) == len(saved) == stage0["returns"]
    rows = []
    table = {name: Counter(returns=0, false_accepts=0, panel_passes=0,
                           exact_returns=0, en1_pass=0, null_returns=0)
             for name in ["R0", *active]}
    breaks = {name: [] for name in table}
    for old in stage0["replay"]:
        identity = key(old)
        baseline = grade(old)
        variants = {"R0": baseline}
        row = dict(cohort=identity[0], tag=identity[1], role=old["role"], rules=variants)
        is_panel = identity[0] == PANEL_COHORT and identity[1] in PANEL
        if baseline["returned"]:
            item = selected.pop(identity)
            binary = bytes.fromhex(item["text"])
            assert hashlib.sha256(binary).hexdigest() == old["text_sha256"]
            assert [len(crib) for crib in item["known"]] == item["lengths"]
            text = np.frombuffer(binary, np.uint8)
            quality = features(text, item["known"], item["language"], active) if active else {}
            if active:
                assert math.isclose(quality["four_gram"], old["order4"], rel_tol=0, abs_tol=1e-12)
                row["guard_quality"] = {name: quality[name] for name in active}
        for name in active:
            cutoffs = freeze["cutoffs"][name]
            ok = baseline["returned"] and allows(name, cutoffs, quality, item["language"], item["known"])
            variants[name] = baseline if ok else grade(dict(
                returned=False, correct=None, equivalent=False, exact=False,
                false_accept=False, text_sha256=None))
        for name, result in variants.items():
            counts = table[name]
            counts["returns"] += result["returned"]
            counts["false_accepts"] += result["false_accept"]
            counts["panel_passes"] += is_panel and result["pass98"]
            counts["exact_returns"] += result["exact"]
            counts["en1_pass"] += identity == EN1 and result["pass98"]
            counts["null_returns"] += old["role"] == "null" and result["returned"]
            if result["false_accept"] or ((is_panel or identity == EN1) and not result["pass98"]):
                breaks[name].append(dict(cohort=identity[0], tag=identity[1],
                                         outcome="false accept" if result["false_accept"] else "lost required pass",
                                         correct=result["correct"]))
        rows.append(row)

    assert not selected and len(rows) == 134
    assert dict(table["R0"]) == dict(returns=33, false_accepts=1, panel_passes=5,
                                     exact_returns=31, en1_pass=1, null_returns=0)
    ranking = sorted(active, key=lambda name: (
        table[name]["false_accepts"], -table[name]["panel_passes"], -table[name]["en1_pass"],
        -table[name]["returns"], freeze["parameter_counts"][name], active.index(name)))
    best = ranking[0] if ranking else None
    ok = best is not None and (
        table[best]["false_accepts"] == 0 and table[best]["panel_passes"] == 5
        and table[best]["en1_pass"] == 1 and table[best]["null_returns"] == 0)
    path = OUT / "STAGE2.json"
    write(path, dict(
        status="PASS" if ok else "FAIL", pools=len(rows),
        ranking=ranking, best=best, table={name: dict(counts) for name, counts in table.items()},
        breaks=breaks, dropped={name: "Less than 90% of check positives retained"
                               for name in design["candidates"] if name not in active},
        calibration=pin(OUT / "STAGE1.json"), threshold_commit=threshold_commit,
        r0_base_and_equivalence=pin(stage0_path), saved_grades=rows,
        **clock("Stage 2 checkpoint", 2)))
    write(OUT / "SELECTION.json", dict(
        status="FROZEN" if ok else "NO_GUARD_QUALIFIED",
        rule=best if ok else None, best_replay_candidate=best,
        thresholds=pin(threshold_path), evaluation=pin(path),
        success_rule="Zero false accepts, all five 3/8 panel passes, 1398 en1 pass, all matched nulls abstained.",
        gate_packet_authorized=ok))


if __name__ == "__main__":
    score_saved()
