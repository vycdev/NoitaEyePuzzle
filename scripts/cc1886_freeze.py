"""Freeze the main cohort and release calibration before opening its results."""

from cc1886_chart import BASE, OUT, write
from cc1886_release import DISTANCE_CAP, GRID, SPLIT_SALT
from cc1886_run import FIRST, LAST, MAIN_SIZE, PAIR, PILOT_SIZE, check, cpu, event, history
from es1884_load import pin, read


def main():
    check()
    event("freeze_start")
    pilot = read(OUT / "PILOT_SUMMARY.json")
    variants = ["PILOT"]
    if min(r["first"]["geometry"]["decks"] for r in pilot["per_arm"].values()) < PILOT_SIZE / 2:
        pilot = read(OUT / "PILOT_FIX_SUMMARY.json")
        variants.append("PILOT_FIX")
    selected_successes = {arm: r["selected"]["geometry"]["decks"] for arm, r in pilot["per_arm"].items()}
    if min(selected_successes.values()) < PILOT_SIZE / 2:
        raise RuntimeError("The geometry pilot still misses the half-per-arm gate after the one fix")
    measurements = {r["event"]: r["command_cpu_seconds"] for r in history() if "command_cpu_seconds" in r}
    pilot_cpu = measurements[variants[-1].lower() + "_checkpoint"]
    spent = check()["cumulative_cpu_seconds"]
    forecast = spent + 4 * pilot_cpu + 240 + 45
    if forecast > 1500:
        raise RuntimeError(f"Main plus closeout forecast exceeds 1,500 CPU seconds: {forecast:.1f}")
    original_pins = [p["path"] for p in read(BASE / "FREEZE.json")["pins"]]
    own = [f"scripts/cc1886_{name}.py" for name in ("chart", "run", "release", "freeze")]
    files = own + original_pins + [str((BASE / n).relative_to(OUT.parent.parent)) for n in
                                  ("FREEZE.json", "RECIPE.json", "EYE_SUPPLY.json", "TRIMMED_CHART.json",
                                   "PRACTICE_CASES.json")]
    files += ["scripts/es1884_chart.py", "scripts/es1884_recipe.py",
              "results/treescan_1875_20261126/ts1875_sources_v2.json",
              "results/treescan_1875_20261126/ts1875_plants.json",
              "results/phrasescan_1877_20261127/SOURCES.json",
              "results/phrasescan_1877_20261127/PLANTS.json",
              "results/forklang_1881_20261127/STAGE1.json"]
    files += [f"results/treescan_1875_20261126/generated/ts1875_pg{pg}.txt" for pg in (3361, 49600)]
    files += [OUT / f"{v}_SUMMARY.json" for v in variants]
    write("PROTOCOL.json", dict(
        step=1886, baseline_recipe_commit="74cd63b10101875e7253cf2b3843ff7e5e29c5fe",
        pins=[pin(p) for p in files], main_cases_per_language_move_arm=MAIN_SIZE, pilot_cases_per_arm=PILOT_SIZE,
        pilot_successes_after_selection=selected_successes, pilot_attempts=variants,
        attempts_per_geometry_case=pilot["attempts_per_case"], forecast_total_cpu=round(forecast, 2),
        forecast_rule="Observed inclusive CPU + four times final pilot command including setup + 240 seconds for 240 baseline decks + 45 seconds for final analysis.",
        baseline="Regenerate the 40 pinned natural FORM/QUOTE decks per stratum. Verify source coordinate, plaintext and glyph digests. All existing baseline decks are retrospectively rescored for a previously unmeasured statistic. New geometry passages and keys are disjoint from the soundness and pilot variants.",
        geometry=dict(pair=list(PAIR), aligned_offset=1, passage_e4_half_open=[FIRST, LAST],
                      first_edit_e4_inclusive=[68, 80], substitutions=[1, 2, 3],
                      blind_split="Two ordered glyph-rebuilt windows on E4/E5 +1 whose nonnested distinct trimmed spans touch or overlap. Geometry ignores chart outcome, source truth and release success.",
                      selection="Use the first key attaining the blind split, or retain the last key as a geometry miss after the cap. Retain the first independent draw for an unbiased unconditional estimate and an independent-draw conditional estimate. The enriched sample replaces key misses per source and is conditional on this design."),
        control="Shuffle letters within each row outside the exact opening and protected alignment. Jointly permute aligned matching pairs and then mismatching pairs within their fixed classes so the length, offset, mismatch coordinates and each row's letter counts persist. Encrypt under the selected natural key. Rebuild blind window geometry separately.",
        checker="Unchanged 1884 detector, trim 9/9, deduplicated links with observed opening-prefix background, same necessary full tie chart closure. Enumerate archived inclusion-minimal window cores through arity four. If none exist, retain a fully checked greedy inclusion-minimal core and mark the arity census incomplete. Try every single release that intersects all certified cores.",
        reporting=dict(primary="Geometry-selected conflict rate conditional on recovered geometry, by six strata and pooled bilingual by move law. Report exact-abutment and direct split-core subgroups, overall, first-key unconditional and conditional, baseline and matched shuffles separately.",
                       interval="Two-sided Wilson 95% per deck, no pooling across move laws, each deck contributes once per estimate.",
                       rare="If upper Wilson bound below 5% in all three bilingual move arms in the primary conditional estimates, say the Eye chart conflict is rare under common-reset fixed-action decks. This is exploratory: the Eye outcome was known beforehand.",
                       ordinary="If point rate >=20% in a move arm, call the conflict ordinary for that arm under this generator.",
                       interpretation_scope="Primary rates measure any chart failure among decks with the split, not a population probability of the precise Eye arrow witness or move-width evidence."),
        ranker=dict(population="Select only natural, geometry-selected decks with the split and a conflict. Split complete decks by a salted label digest, first floor(n/2) for training and all others held out.",
                    split_salt=SPLIT_SALT,
                    features="Distance to nearest supporting trimmed edge and nearest conflicting forward/inverse arrow coordinate from a pair of adjoining same-diagonal trimmed windows. Missing/capped distance is 12.",
                    algorithm="Train softmax of negative weighted distances by mean log loss on one-error in-candidate decks. Use the smallest total weight then lexicographic tie break. Save predictions before validation read. Report coverage among all conflicts.",
                    weight_grid=GRID, distance_cap=DISTANCE_CAP,
                    adopt="Require both higher tie-aware top accuracy and lower mean log loss than candidate-uniform on held-out one-error in-candidate decks. Otherwise retain the uniform recipe. Use ascending record ID to choose a representative Eye branch among tied scores."),
        caps=dict(max_workers=1, total_cpu_seconds=1500, awake_seconds=7200),
        scientific_scripts="Run with the repository cwd, the supplied Python 3.12, -B, TMPDIR under this result's generated directory, and numerical thread counts of one."))
    event("freeze_checkpoint", status="complete", command_cpu_seconds=round(cpu(), 5))


if __name__ == "__main__":
    main()
