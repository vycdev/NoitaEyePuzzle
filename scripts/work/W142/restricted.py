"""Follow-up I width-3-only paired calibration on the original G fixtures."""

import argparse
import json
from time import perf_counter

from exposure import fixture_stream
from plant_nulls import passes_tails
from screen import OUT, atlas_masks, geometry, save, utc
from variation import SEEDS, compact_verse, genuine_scores
from variation_nulls import SEED_BASE, max_score, run_nulls, selected_arms, verify_selection


def diagnostic_width3(bodies, name, fixture, original, masks, windows, seed, reused=None):
    selected = selected_arms(bodies, windows, widths=(3,))
    verify_selection(bodies, selected)
    score = max_score(selected)
    assert list(score) <= original["menu_score"]
    observed = max(genuine_scores(bodies, selected, fixture, widths=(3,)), default=None)
    if name == "decoy":
        observed = score
    result = {"observed_score": observed, "menu_score": score, "true_call": name == "plant" and bool(observed),
              "structural_call": observed is not None and observed[0] >= 3}
    if not result["structural_call"]:
        return {**result, "p_pass": False, "disposition": "structural_threshold_missed"}
    if reused is not None:
        assert reused["observed_width3"] == list(observed)
        tails = {kind: {"tail": row["width3_tail"]} for kind, row in reused["by_width"].items()}
        return {**result, "p_pass": passes_tails(tails), "disposition": "reused_width_audit",
                "tails": tails}
    caps = {k: original["nulls"][k]["cap"] for k in ("shuffle", "rotation")
            if "cap" in original["nulls"][k]}
    if caps:
        assert original["p_pass"] is None
        return {**result, "p_pass": None, "disposition": "original_proposal_stream_capped",
                "caps": caps}
    nulls, replayed = run_nulls(bodies, masks, windows, observed, seed, widths=(3,))
    return {**result, "p_pass": passes_tails(nulls), "disposition": "rescored_complete_streams",
            "nulls": nulls, "replayed_nulls": replayed}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", choices=("first", "second"))
    args = parser.parse_args()
    started = utc()
    timer = perf_counter()
    masks = atlas_masks()
    windows = geometry(masks)
    raw = json.loads((OUT / f"variation_nulls_{args.group}.json").read_text(encoding="utf-8"))
    originals = {row["packet"]: row for row in raw["rows"]}
    assert sorted(originals) == ([7, 8, 9] if args.group == "first" else [10, 11, 12])
    reused = json.loads((OUT / "width_audit.json").read_text(encoding="utf-8"))
    rows = []
    for plant, decoy, fixture in fixture_stream(masks, windows, max(originals), 0, SEEDS, compact_verse()):
        packet = fixture["packet"]
        if packet not in originals:
            continue
        row = {"packet": packet, "omission": fixture["omission"]}
        for a, (name, bodies) in enumerate((("plant", plant), ("decoy", decoy))):
            seed = SEED_BASE + 4 * (packet - 1) + 2 * a
            width_audit = reused if a == 0 and packet == reused["packet"] else None
            row[name] = diagnostic_width3(bodies, name, fixture, originals[packet][name],
                                          masks, windows, seed, width_audit)
        rows.append(row)
        print(f"{utc()} width-3 packet {packet}: {row['plant']['p_pass']}", flush=True)
        save(f"restricted_{args.group}.json", {
            "started_utc": started, "last_completed_utc": utc(),
            "elapsed_seconds": perf_counter() - timer, "rows": rows,
        })


if __name__ == "__main__":
    main()
