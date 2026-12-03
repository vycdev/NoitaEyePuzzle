"""Follow-up H paired null-menu attribution for one synthetic failure."""

from time import perf_counter
import json

from exposure import fixture_stream
from screen import OUT, atlas_masks, geometry, save, utc
from variation import SEEDS, compact_verse, genuine_scores
from variation_nulls import SEED_BASE, run_nulls, selected_arms, verify_selection


def main():
    timer = perf_counter()
    started = utc()
    j = 6
    receipts = json.loads((OUT / "variation_nulls_first.json").read_text(encoding="utf-8"))
    row = next(row for row in receipts["rows"] if row["packet"] == j + 1)["plant"]
    assert row["p_pass"] is False
    masks = atlas_masks()
    windows = geometry(masks)
    stream = fixture_stream(masks, windows, j + 1, 0, SEEDS, compact_verse())
    for bodies, _, fixture in stream:
        if fixture["packet"] == j + 1:
            break
    selected = selected_arms(bodies, windows)
    verify_selection(bodies, selected)
    observed = max(genuine_scores(bodies, selected, fixture))
    observed_width3 = max(genuine_scores(bodies, selected, fixture, widths=(3,)))
    assert list(observed) == row["observed_score"]
    diagnostic = {}
    replay, counts = run_nulls(bodies, masks, windows, observed, SEED_BASE + 4 * j,
                              diagnostic, observed_width3)
    assert json.loads(json.dumps(replay)) == row["nulls"]
    save("width_audit.json", {
        "started_utc": started, "finished_utc": utc(),
        "elapsed_seconds": perf_counter() - timer, "packet": j + 1,
        "observed_full": observed, "observed_width3": observed_width3,
        "full_nulls": replay, "by_width": diagnostic, "verified_nulls": counts,
    })


if __name__ == "__main__":
    main()
