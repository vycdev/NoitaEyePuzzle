"""Run the qualification-first test of retained PLST reference text size."""

import json
from random import Random
from time import monotonic

from controls import CUT, PANELS, EulerReference, ProtectionReplay, load_atlas, load_corpus, protected_positions
from plants import paired_packet
from reference_text import finite_reference_checks, score_word, source_reference_checks, trace
from run import EYE_DRAWS, EYE_SEEDS, OUT, PLANT_SEED, POWER_DRAWS, POWER_SEED, hash_packet, rank, store


def reference_scores(packet, compare=False, minimum=False):
    if compare or minimum:
        metrics = [trace(body[CUT:], compare=compare, solve_minimum=minimum) for body in packet]
        return [r["glyphs"] for r in metrics], [r["type_counts"][1] for r in metrics], metrics
    observed = [score_word(body[CUT:]) for body in packet]
    return [glyphs for glyphs, _ in observed], [type_two for _, type_two in observed], None


def follow_up_power(bodies):
    then = monotonic()
    saved = json.loads((OUT / "power.json").read_text())["rows"]
    draw_plants = Random(PLANT_SEED)
    rows = []
    for i, original in enumerate(saved):
        positive, negative, _ = paired_packet(bodies, draw_plants)
        variants = {}
        for label, packet, seed in (("copy", positive, POWER_SEED + 2 * i),
                                    ("no_copy", negative, POWER_SEED + 2 * i + 1)):
            assert hash_packet(packet) == original[label]["sha256"]
            observed, witnesses, details = reference_scores(packet, compare=True, minimum=True)
            assert witnesses == original[label]["observed"]
            masks = protected_positions(packet, {})
            ref = EulerReference(packet, masks)
            replay = ProtectionReplay(packet, {})
            rng = Random(seed)
            scores = []
            for ordinal in range(POWER_DRAWS):
                shuffled = ref.draw(rng)
                replay.verify(shuffled)
                counts, check, _ = reference_scores(shuffled, compare=ordinal < 2)
                assert check == original[label]["scores"][ordinal]
                scores.append(sum(counts))
            rank_row = rank(sum(observed), scores)
            variants[label] = {"observed": observed, "rank": rank_row, "scores": scores,
                               "nonconstant": len(set(scores)) > 1, "details": details}
        rows.append(variants)
        if (i + 1) % 6 == 0:
            print(f"Follow-up C power cases {i + 1}/{len(saved)}", flush=True)
    positives = sum(row["copy"]["rank"]["lower_tail"] <= .05 for row in rows)
    negatives = sum(row["no_copy"]["rank"]["lower_tail"] <= .05 for row in rows)
    variation = all(arm["nonconstant"] for row in rows for arm in row.values())
    return {"seconds": monotonic() - then, "copy_calls": positives, "no_copy_calls": negatives,
            "nonconstant_controls": variation, "qualified": positives >= 18 and negatives <= 2 and variation,
            "rows": rows}


def eye_companion(bodies):
    then = monotonic()
    saved = json.loads((OUT / "primary.json").read_text())
    atlas, independently_parsed = load_atlas()
    observed, witnesses, details = reference_scores(bodies, compare=True, minimum=True)
    assert witnesses == saved["observed"]
    summaries = {}
    for name, seed in EYE_SEEDS.items():
        masks = protected_positions(bodies, atlas if name == "atlas" else {})
        replay = ProtectionReplay(bodies, independently_parsed if name == "atlas" else {})
        ref = EulerReference(bodies, masks, support=True)
        rng = Random(seed)
        scores = []
        for ordinal in range(EYE_DRAWS):
            shuffled = ref.draw(rng)
            replay.verify(shuffled)
            assert hash_packet(shuffled) == saved["arms"][name]["hashes"][ordinal]
            counts, check, _ = reference_scores(shuffled, compare=True, minimum=ordinal < 20)
            assert check == saved["arms"][name]["draws"][ordinal]
            scores.append(counts)
        ranks = [rank(value, [r[i] for r in scores]) for i, value in enumerate(observed)]
        summaries[name] = {"ranks": ranks, "strictly_below_median": sum(v < r["median"] for v, r in zip(observed, ranks)),
                           "pooled_rank": rank(sum(observed), list(map(sum, scores))), "scores": scores}
    return {"panels": PANELS, "observed": observed, "details": details, "scores": summaries,
            "passes_companion": all(row["pooled_rank"]["lower_tail"] <= .025 and row["strictly_below_median"] >= 6
                                    for row in summaries.values()), "seconds": monotonic() - then}


def main():
    then = monotonic()
    source = source_reference_checks()
    finite = finite_reference_checks()
    print("Follow-up C reference replay", source, finite, flush=True)
    bodies = load_corpus()
    result = {"source": source, "finite": finite, "power": follow_up_power(bodies)}
    compact = {key: value for key, value in result["power"].items() if key != "rows"}
    store(OUT / "reference_power.json", result, compact=True)
    print("Follow-up C qualification", compact, flush=True)
    if result["power"]["qualified"]:
        store(OUT / "reference_eye.json", eye_companion(bodies), compact=True)
    print("Follow-up C elapsed seconds", round(monotonic() - then, 3))


if __name__ == "__main__":
    main()
