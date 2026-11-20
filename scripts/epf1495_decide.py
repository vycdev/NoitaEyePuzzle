"""Compare opened controls and record the Stage 2 decision before search."""
from pathlib import Path
import sys

from epf1495_common import DIAG, OUT, check_headroom, checkpoint, pin, read, setup

setup()

from epf1495_run import FIX_BUDGET, TARGETS, baseline


def comparison(rows, arm):
    ratios = {}
    for name in DIAG:
        ref, treatment = rows[name]["E+P"], rows[name][arm]
        first = treatment["first_model_seconds"]
        old = ref["first_model_seconds"]
        if old is None:
            ratios[name] = None if first is None else ref["time_cap"] / first
        else:
            ratios[name] = old / (first or treatment["time_cap"])
    miss = ratios["pilot_fi0"]
    return dict(miss_speedup_lower_bound=miss,
                contrast_speedup_or_upper_bounds={name: ratios[name] for name in DIAG[1:]},
                separates=miss is not None and all(miss > ratios[name] for name in DIAG[1:]))


def decide():
    check_headroom()
    rows = read(OUT / "STAGE1.json")["cases"]
    fresh_file = OUT / "STAGE1_BASELINES.json"
    fresh = read(fresh_file)["cases"] if fresh_file.is_file() else {}
    extension_file = OUT / "STAGE1_EXTENSION.json"
    current_miss = (read(extension_file)["result"] if extension_file.is_file()
                    else fresh.get("pilot_fi0", {}).get("E"))
    paired = {}
    for name in DIAG:
        pair = fresh.get(name, {}).copy()
        if name == "sealed_fi1":
            pair["E"] = rows[name]["E"]
        if "E" in pair and "E+P" in pair:
            paired[name] = {mode: dict(time=pair[mode]["first_model_seconds"], conflicts=pair[mode]["conflicts"],
                                       cap=pair[mode]["time_cap"]) for mode in pair}

    # Use the paired fresh control when it reaches a first model. Keep the
    # longer archive clock for censored controls and the archived miss.
    comparison_rows = {name: rows[name].copy() for name in DIAG}
    for name in DIAG[1:]:
        pair = fresh.get(name, {})
        if pair.get("E+P", {}).get("first_model_seconds") is not None:
            comparison_rows[name].update(pair)
    if current_miss:
        comparison_rows["pilot_fi0"]["E"] = current_miss
    arms = {arm: comparison(comparison_rows, arm) for arm in ("E", "P1-4", "P5-9", "deck", "hidden10")}
    contradicted = []
    for name, pair in paired.items():
        e, p = pair["E"], pair["E+P"]
        if name == "pilot_fi0":
            if p["time"] is not None and p["time"] < (e["time"] or e["cap"]):
                contradicted.append(name)
        elif e["time"] is not None and e["time"] < (p["time"] or p["cap"]):
            contradicted.append(name)
    p_interaction = bool(current_miss and current_miss["first_model_seconds"] and not contradicted
                         and arms["E"]["separates"] and all(
        upper < 1 for upper in arms["E"]["contrast_speedup_or_upper_bounds"].values()))
    supported = [arm for arm in ("P1-4", "P5-9") if arms[arm]["separates"]]
    fix = cause = None
    if supported:
        fix = max(supported, key=lambda arm: sum(rows[name][arm]["first_model_seconds"] is not None
                                               for name in DIAG[1:]))
        cause = f"Full-prefix constraint interaction. {fix} preferentially recovered a first model on the Finnish miss."
    elif p_interaction:
        fix = "split"
        cause = "Full-prefix constraint interaction. Removing P recovered the Finnish miss and delayed both contrasts."
    elif arms["deck"]["separates"]:
        fix = "deck-phase"
        cause = "Initial-deck uncertainty. Supplying the deck preferentially recovered a first model on the Finnish miss."
    elif arms["hidden10"]["separates"]:
        fix = "hidden-phase"
        cause = "Hidden-letter uncertainty. Supplying 58 hidden letters preferentially recovered a first model on the Finnish miss."
    checkpoint("DIAGNOSIS", status="CAUSE" if cause else "NONE", cause=cause, chosen_arm=fix,
               comparison=arms, full_P_reversal=p_interaction, same_host_reruns=paired, pair_reversals=contradicted,
               current_plain_E_miss=current_miss,
               archive_footnote="Baseline timing windows differ. Capped misses supply lower bounds on speedup. "
                                "A capped contrast supplies an upper bound. Fresh solved E+P contrasts replace their archived clocks. Pilot and dev fi0 are one packet.",
               oracle_footnote="Oracle results localize observed search sensitivity. The proposed phase rules use only known inputs.")
    if fix is None:
        return
    stages = ("STAGE0.json", "STAGE1.json", "PROPAGATION.json", "DIAGNOSIS.json", "PINS.json")
    if fresh_file.is_file():
        stages += (fresh_file.name,)
    if extension_file.is_file():
        stages += (extension_file.name,)
    code = sorted(Path("scripts").glob("epf1495_*.py"))
    rules = {
        "split": "600 s E+P then 600 s E, with an early stop after exhaustion, UNSAT, or 400 texts. "
                 "Deduplicate by hash in encounter order and retain the first 400 certificates.",
        "deck-phase": "Full E+P with one deterministic initial deck matching used for phase hints. "
                      "Use the smallest live domains first and ascending available glyphs in the matching search.",
        "hidden-phase": "Full E+P with preferred phases at the same 58 hidden positions. "
                        "Rank letters by the existing frozen known-context scorer, then by ascending letter ID.",
    }
    checkpoint("STAGE2_FREEZE", status="FROZEN", cause=cause, arm=fix, budget_seconds=FIX_BUDGET,
               order=list(TARGETS), alias={"dev_fi0": "pilot_fi0"}, seal_before_grading=True,
               rule=rules.get(fix, "Use the selected message subset for P and leave E on all nine messages."),
               pass_rule="Two distinct archived misses must gain a C1 recovery or legal certificate at 1007/1027 "
                         "or better. Both regression cases must return C1 at 1027/1027. The archived shuffle must have "
                         "C1 abstention and zero candidates above the frozen old4 cutoff.",
               archived_plain_E={name: baseline(name, "E") if name in ("pilot_fi0", "pilot_en1") else None
                                 for name in TARGETS},
               pins=[pin(OUT / file) for file in stages] + [pin(path) for path in code])


if __name__ == "__main__":
    assert len(sys.argv) == 1
    assert not (OUT / "STAGE2_FREEZE.json").exists()
    decide()
