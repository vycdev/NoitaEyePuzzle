"""Independently recount the graded pilot from its published gap counts."""

from collections import Counter
import json
from math import ceil, floor, fsum, isclose, sqrt
from pathlib import Path
from time import CLOCK_UPTIME_RAW, clock_gettime, process_time


OUT = Path(__file__).resolve().parents[1] / "results/bankstep_2037_20261128"


def read(name):
    return json.loads((OUT / f"{name}.json").read_bytes())


def score(counts, opportunities, forbidden, weights):
    M, R = sum(opportunities), sum(counts)
    if weights is None:
        share = sum(n for n, mask in zip(opportunities, forbidden) if mask) / M
        obs = sum(r for r, mask in zip(counts, forbidden) if mask)
        var = R * share * (1 - share) * (M - R) / (M - 1)
        return (R * share - obs) / sqrt(var)
    weighted = [w * n for w, n in zip(weights, opportunities)]
    share = fsum(v for v, mask in zip(weighted, forbidden) if mask) / fsum(weighted)
    values = [w * (share - mask) for w, mask in zip(weights, forbidden)]
    var = R * (M - R) / (M * (M - 1)) * fsum(n * v * v for n, v in zip(opportunities, values))
    return fsum(c * v for c, v in zip(counts, values)) / sqrt(var)


def verify():
    start = read("START")
    elapsed = clock_gettime(CLOCK_UPTIME_RAW) - start["uptime_at_start"]
    assert elapsed < start["hard_awake_seconds"]
    frozen, pilot, receipt = map(read, ("FREEZE", "STAGE1", "PILOT_SCORES"))
    panels = receipt["panels"]
    spacings = receipt["spacing_order"]
    sites = {s: set(j * s % 83 for j in range(27)) for s in spacings}
    diffs = {s: {(a - b) % 83 for a in bank for b in bank} for s, bank in sites.items()}
    assert [s for s in spacings if 1 not in diffs[s]] == [
        s for s in spacings if frozen["geometry"]["by_spacing"][str(s)]["separated"]]
    for arm, n in (("calibration", 20), ("fresh_null", 4)):
        assert Counter((r["language"], r["move_size"]) for r in panels[arm]) == {
            (lang, m): n for lang in ("en", "fi") for m in frozen["pilot"]["null_move_sizes"]}
    rows = [r for arm in panels.values() for r in arm]
    assert len(rows) == len({r["label"] for r in rows}) == len({r["source"]["source_seed"] for r in rows}) == 320

    max_error = 0.0
    for stat, length in (("unit", 81), ("survival", 39)):
        gaps, opp = receipt["gaps"][:length], receipt["opportunities"][:length]
        masks = {s: [int(g not in diffs[s]) for g in gaps] for s in spacings}
        weights = [pow(1 - 0.17 * 16 / 83, g) for g in gaps] if stat == "survival" else None
        results = {}
        for row in rows:
            assert all(0 <= c <= n for c, n in zip(row["counts"], receipt["opportunities"], strict=True))
            z = [score(row["counts"][:length], opp, masks[s], weights) for s in spacings]
            saved = row["scores"][stat]
            error = max(abs(a - b) for a, b in zip(z, saved["z"], strict=True))
            max_error = max(max_error, error)
            assert error < 1e-12
            top = [s for s, x in zip(spacings, z, strict=True) if max(z) - x < 1e-12]
            assert saved["top_spacing"] in top and saved["unique_top"] == (len(top) == 1)
            results[row["label"]] = (max(z), top)
        null = sorted(results[r["label"]][0] for r in panels["calibration"])
        rank = .95 * (len(null) - 1)
        threshold = null[floor(rank)] + (rank - floor(rank)) * (null[ceil(rank)] - null[floor(rank)])
        saved = pilot["grades"][stat]
        assert isclose(threshold, saved["threshold"], abs_tol=1e-12)

        def flag(r):
            return results[r["label"]][0] > threshold

        def correct(r):
            return flag(r) and results[r["label"]][1] == [r["spacing"]]

        for m in (16, 32):
            for s, values in saved[f"m{m}_by_spacing"].items():
                group = [r for r in panels[f"m{m}"] if r["spacing"] == int(s)]
                assert (len(group), sum(map(correct, group)), sum(map(flag, group))) == (
                    values["drawn"], values["correct"], values["above_threshold"])
        hits = {lang: sum(correct(r) for r in panels["m16"] if r["language"] == lang) for lang in ("en", "fi")}
        n_spacings = sum(v["correct"] >= 6 for v in saved["m16_by_spacing"].values())
        shuffle = sum(map(flag, panels["glyph_shuffle"]))
        fresh = sum(map(flag, panels["fresh_null"]))
        assert all(hits[lang] == report["correct"] for lang, report in saved["correct_by_language"].items())
        assert n_spacings == saved["spacings_with_6_of_8"]
        assert fresh == saved["fresh_null_false_alarms"] and shuffle == sum(saved["shuffled_false_alarms"].values())
        assert saved["P"] == (n_spacings >= 7 and min(hits.values()) >= 30)
        assert saved["F"] == (fresh <= 4 and shuffle <= 2)

    stopped = read("STAGE2")
    assert stopped["status"] == "GATED_OFF" and stopped["eye_glyph_reads"] == 0
    assert not (OUT / "BANK_CONSTRAINTS.json").exists()
    print(json.dumps(dict(status="PASS", rows=len(rows), z_scores=2 * len(rows) * len(spacings),
                          max_abs_z_error=max_error, decisions_reproduced=True,
                          cpu_seconds=process_time(), awake_at_start=elapsed), indent=2))


if __name__ == "__main__":
    verify()
