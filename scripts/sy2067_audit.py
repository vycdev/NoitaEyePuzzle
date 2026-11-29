"""Summarize coverage and check the pooled-500 reading of the Stage 0 gate."""

from time import process_time

from sy2067_run import OUT, WORK, check, checkpoint, read
from sy2067_oracle import N, PAIRS, TOP_PAIRS, VoteTable

import numpy as np


def audit():
    check()
    cpu = process_time()
    result = read(OUT / "ORACLE.json")
    pooled = []
    per_sheet = {}
    combined = []
    for tag, row in result["rows"].items():
        case = read(WORK / "dev" / tag / "answer.json")
        table = VoteTable(case["glyphs"])
        positions = np.argsort(case["key"]["physical"])
        _, scores = table.votes(case["glyphs"])
        scores = scores[PAIRS]
        offsets = (positions[PAIRS[1]] - positions[PAIRS[0]]) % N
        top = np.partition(scores, -2, axis=1)[:, -2:]
        gap = top[:, 1] - top[:, 0]
        correct = (np.abs(scores[np.arange(len(offsets)), offsets] - top[:, 1]) <= 1e-12) & (gap > 1e-12)
        pooled.extend(zip(gap.tolist(), correct.tolist(), strict=True))
        seen = np.array(row["frame"]["reads_per_glyph"])
        reset = np.array(row["frame"]["at_reset_per_glyph"])
        assert (seen > 0).all()
        by_rate = {}
        bands = {
            "lowest_20": np.argsort(seen, kind="stable")[:20],
            "highest_20": np.argsort(-seen, kind="stable")[:20],
        }
        for label, order in bands.items():
            by_rate[label] = dict(zero_at_reset=int((reset[order] == 0).sum()),
                                  median_observed=float(np.median(seen[order])),
                                  median_at_reset=float(np.median(reset[order])))
        per_sheet[tag] = dict(no_reset=int((reset == 0).sum()), at_most_one_reset=int((reset <= 1).sum()),
                              median_at_reset=float(np.median(reset)), frequency_bands=by_rate)
        combined.append([seen, reset])
    seen, reset = np.concatenate(combined, axis=1)
    by_rate = {}
    bands = {"3-8": seen <= 8, "9-14": (seen >= 9) & (seen <= 14), "15+": seen >= 15}
    for label, mask in bands.items():
        by_rate[label] = dict(glyph_instances=int(mask.sum()), zero_at_reset=int((reset[mask] == 0).sum()),
                              at_most_one_at_reset=int((reset[mask] <= 1).sum()))
    pooled_top = sum(hit for _, hit in sorted(pooled, key=lambda pair: -pair[0])[:TOP_PAIRS])
    checkpoint("ORACLE_AUDIT", status="STOP_POWER", pooled_top500_unique_correct=pooled_top,
               alternative_interpretation="The same confidence scores globally pooled across the eight sheets.",
               all_glyphs_observed=True, by_frequency=by_rate, per_sheet_coverage=per_sheet,
               vote_receipt_field_correction="glyphs_observed is a count of distinct-glyph pairs with positive "
               "raw votes. Every sheet actually observed all 83 glyphs.",
               cpu_s=round(process_time() - cpu, 6))


if __name__ == "__main__":
    audit()
