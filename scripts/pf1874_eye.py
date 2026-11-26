"""Read the published width score once, then use historical match coordinates."""

import argparse
from collections import Counter
from math import exp
from pathlib import Path

from fd1847_setup import git, pin
from pf1874_design import band_counts, endpoints, likelihood
from pf1874_runtime import OUT, WORK, checkpoint, cpu_limit, load, save
from pf1874_stage0 import OLD_TIES, TRIM, eye_packet


def confirmed(revision):
    remote = git("rev-parse", "origin/main").decode().strip()
    git("merge-base", "--is-ancestor", revision, remote)
    pin(OUT / "FREEZE.json", revision)
    frozen = load(OUT / "FREEZE.json")
    for row in [frozen[key] for key in ("design", "cells", "practice", "stage0")] + frozen["own_code"]:
        assert pin(row["path"], revision) == row
    return frozen, remote


def published_matches():
    # The old full-tail census provides all the pairs; keep only positions.
    archive = load(OLD_TIES)
    rows = [(r["i"], r["j"], r["position"], r["L"]) for r in archive["cells"]]
    matches = set(rows)
    assert len(matches) == len(rows) == 98
    return matches


def overlap(cells):
    early = {tuple(row) for band in cells["B"][:3] for row in band}
    matches = published_matches().intersection(early)
    credited = endpoints(matches)
    assert len(credited) == load(OUT / "STAGE0.json")["eye_replay"]["score"]
    archive = load(TRIM)
    assert archive["trim"] == [9, 9]
    spans = archive["trimmed"]
    assert len(spans) == 18
    window_cells = {(message, p)
                    for a, s, b, t, width in spans
                    for message, start in ((a, s), (b, t)) for p in range(start, start + width)}
    by_message = Counter(cells["message_names"][i] for i, p in credited & window_cells)
    return dict(positions=len(credited), inside_trimmed_windows=sum(by_message.values()),
                by_message=dict(by_message), trimmed_windows=len(spans), trim=archive["trim"],
                scope="Step 1274 positional matches filtered by the 1872 comparison mask, intersected "
                      "with the distinct endpoint cells of step 1761's trimmed windows.")


def read_width(revision, retry):
    frozen, remote = confirmed(revision)
    checkpoint("eye_start", 2, freeze=revision, origin_main=remote)
    cells = load(OUT / "CELLS.json")
    stage0 = load(OUT / "STAGE0.json")
    assert frozen["A"]["eye_read_eligible"] is False
    result_path = OUT / "B_READING.json"
    assert not (OUT / "STAGE2.json").exists()
    if frozen["B"]["powered"]:
        assert not result_path.exists()
        started = WORK / "pf1874_B_started"
        marker = started
        if retry:
            assert started.is_file() and not result_path.exists()
            marker = started.with_suffix(".retry")
        with marker.open("x") as stream:
            stream.write(revision + "\n")
        from pf1874_practice import geometry_and_design
        geometry, _ = geometry_and_design()
        packet = eye_packet(revision, stage0["eye_inputs"][0], geometry)
        counts = band_counts(packet, cells["B"])
        scores = likelihood(frozen["B_distributions"], counts)
        relative = {lang: {law: exp(v - logs["C0nd"]) for law, v in logs.items()}
                    for lang, logs in scores.items()}
        rank = sorted(scores["mix"], key=scores["mix"].__getitem__, reverse=True)
        save("B_READING.json", dict(status="EXPLORATORY", freeze=revision, band_counts=counts,
                                    opportunities=cells["counts"]["B"], log_likelihoods=scores,
                                    likelihood_ratios_vs_free=relative, ranking=rank,
                                    eye_score_reads=1, attempt=2 if retry else 1))
        reads = 1
    else:
        assert not retry
        save("B_READING.json", dict(status="UNPOWERED", eye_score_reads=0, freeze=revision,
                                    families_at_bar=frozen["B"]["families_at_bar"]))
        reads = 0
    record_disposition(revision, reads, cells)


def record_disposition(revision, reads, cells):
    stage0 = load(OUT / "STAGE0.json")
    save("STAGE2.json", dict(
        freeze=revision, A=dict(status="ARCHIVED_ONLY", eye_score_reads=0,
                                untouched_comparisons=cells["counts"]["A"],
                                prior_raw=stage0["ledger"]["archived_late"],
                                score=None, tail=None, flag=None, observed_odds=None),
        B=load(OUT / "B_READING.json"), overlap=overlap(cells), readable_text=False))
    checkpoint("eye_complete", 2, new_eye_scores=reads, raw_eye_A=0, raw_eye_B=reads)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("freeze")
    parser.add_argument("--retry-without-output", action="store_true")
    args = parser.parse_args()
    cpu_limit()
    read_width(args.freeze, args.retry_without_output)
