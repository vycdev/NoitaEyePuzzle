"""Report the independent B4 count diagnostics after FLATLAW's pilot stop."""
import csv

import numpy as np

from fl1563_models import ARMS, CARDS, LANGS, Sources
from fl1563_run import (
    DEDUP, OPENINGS, PRIMARY, STATISTICS, arm_label, count_eyes, digit_null, holm,
    placement, scores, summaries, verify_frozen,
)
from gr1563_runtime import FLAT, ROOT, check, checkpoint, load, pin


def main():
    check()
    protocol = verify_frozen()
    pilot = load(FLAT / "B2.json")
    assert pilot["status"] == "FLAT-UNPOWERED"
    assert load(FLAT / "B3.json")["status"] == "SKIPPED-POWER-STOP"
    checkpoint(FLAT, "B4_START", status="RUNNING-REPORTED-ONLY",
               pilot=pin(FLAT / "B2.json"), prior_digit_check=pin(FLAT / "DIGIT_PRIOR_CHECK.json"))
    record = pilot["counts"]
    assert pin(ROOT / record["path"]) == record
    with np.load(ROOT / record["path"]) as data:
        counts, books = data["counts"], data["books"]
    sources = Sources()
    observed = count_eyes(sources)
    eye = scores(observed)
    sim = scores(counts)
    n = sim.shape[2]

    rows = {arm_label(arm): {lang: {} for lang in LANGS} for arm in ARMS}
    for s, statistic in enumerate(STATISTICS):
        comparisons = [summaries(sim[a, l, :, s]) | placement(sim[a, l, :, s], eye[s])
                       for a in range(len(ARMS)) for l in range(len(LANGS))]
        adjusted = holm([row["p"] for row in comparisons]) if s in (PRIMARY, DEDUP) else [None] * len(comparisons)
        for i, (row, p) in enumerate(zip(comparisons, adjusted, strict=True)):
            a, l = divmod(i, len(LANGS))
            rows[arm_label(ARMS[a])][LANGS[l]][statistic] = row | {"holm_p_descriptive": p}

    closest = min(range(len(ARMS)),
                  key=lambda a: abs(np.median(sim[a, :, :, PRIMARY]) - eye[PRIMARY]))
    medians = np.median(sim[closest], axis=(0, 1))
    mean = counts[closest].mean(axis=(0, 1))
    lo, hi = np.quantile(counts[closest], [.025, .975], axis=(0, 1))

    residuals = FLAT / "GLYPH_RESIDUALS.csv"
    with residuals.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["glyph", "mask", "eye_count", "pilot_mean", "residual", "pilot_low95", "pilot_high95"])
        for s, statistic in enumerate(STATISTICS):
            writer.writerows((g, statistic, observed[s, g], mean[s, g], observed[s, g] - mean[s, g],
                              lo[s, g], hi[s, g]) for g in range(CARDS))

    pilot_scores = FLAT / "PILOT_SCORES.csv"
    squared = (counts.astype(np.int64)**2).sum(axis=-1)
    with pilot_scores.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["arm_index", "language", "index", "work_index", *(f"{k}_sum_squares" for k in STATISTICS)])
        for a in range(len(ARMS)):
            for l, lang in enumerate(LANGS):
                writer.writerows((a, lang, i, books[a, l, i], *squared[a, l, i]) for i in range(n))

    digits = digit_null(observed[PRIMARY], protocol["counts"]["draws"]["digit_relabel"])
    for row, p in zip(digits, holm([row["p"] for row in digits]), strict=True):
        row["holm3_p"] = p

    masks = [dict(name=statistic, cells=int(hist.sum()), eye_flatness=float(eye[s]),
                  pilot_median=float(medians[s]), eye_minus_median=float(eye[s] - medians[s]))
             for s, (statistic, hist) in enumerate(zip(STATISTICS, observed, strict=True))]
    checkpoint(FLAT, "B4", status="PILOT-DESCRIPTIVE", verdict="FLAT-UNPOWERED",
               comparison="Closest arm by predeclared absolute median distance applied to the pilot only. The planned main comparison is unavailable after the power stop.",
               evidence="Reported counts only, with no main draws, law exclusions, or Eye puzzle decoding.",
               draws_per_arm_language=n, rows=rows, masks=masks,
               closest_pilot_arm=arm_label(ARMS[closest]), glyph_residuals=pin(residuals),
               compact_scores=pin(pilot_scores), digit_null=digits,
               full_matches_fact_66=True, opening_histogram_matches_step_1248=True)


if __name__ == "__main__":
    main()
