"""Lower-tail check of W195's frozen Eye gain against fresh rotated sources."""

import argparse
import json
import math
import time

import numpy as np

from audit import OUT, literal_predictive_gains, physical_words
from plant_audit import chart_indices, direct_settings, replay_plant
from screen import BANKS, GLYPH_BANK, MENU, TOL, plant, rank_map, read_eye, rng_for, select, write_receipt


EYE_GAIN = -5.397811196151887
EXPONENTS = (.25, .5, .75, 1., 1.25, 1.5)
REPEATS = 1023


def batched_plant(tapes, predecessors, exponent, cases):
    """Same guarded inverse CDF as the per-packet sampler, broadcast over cases."""
    rngs = [rng_for(17, case) for case in cases]
    weights = np.array([rng.permutation(np.arange(1, 29, dtype=float) ** -exponent) for rng in rngs])
    settings = np.array([rng.integers(28, size=3) for rng in rngs])
    batch = np.arange(len(cases))
    glyph_weights = weights[batch[:, None], rank_map(settings)]
    laws = np.zeros((3, len(batch), 83))
    for b, bank in enumerate(BANKS):
        used = glyph_weights[:, bank]
        laws[b, :, bank] = used / used.sum(axis=1, keepdims=True)
    panels = []
    for tape, predecessor in zip(tapes, predecessors, strict=True):
        uniforms = np.array([rng.random(len(tape)) for rng in rngs]).T
        path_weights = np.empty((len(tape), len(batch), 83))
        downstream = np.ones((len(batch), 83))
        for i in range(len(tape) - 1, -1, -1):
            step = laws[tape[i]] * downstream
            path_weights[i] = step / step.sum(axis=1, keepdims=True)
            downstream = 1 - path_weights[i]
        previous = np.full(len(batch), predecessor)
        paths = np.empty((len(batch), len(tape)), dtype=np.int16)
        for i, (row, draw) in enumerate(zip(path_weights, uniforms, strict=True)):
            cdf = np.column_stack((np.zeros(len(batch)), np.cumsum(row, axis=1)))
            removed = row[batch, previous]
            target = draw * (cdf[:, -1] - removed)
            target += removed * (target >= cdf[batch, previous])
            chosen = (cdf[:, 1:] <= target[:, None]).sum(axis=1)
            assert np.all(chosen != previous) and np.all(chosen < 83)
            paths[:, i] = chosen
            previous = chosen
        assert np.array_equal(GLYPH_BANK[paths], np.broadcast_to(tape, paths.shape))
        counts = np.bincount((paths + 83 * batch[:, None]).ravel(), minlength=83 * len(batch))
        panels.append(counts.reshape(-1, 83))
    return np.stack(panels, axis=1).astype(np.int16)


def run_prior_check(cpu_cap, resume=False):
    wall0, cpu0 = time.perf_counter(), time.process_time()
    eye = json.loads((OUT / "eye.json").read_text())
    assert eye["selected"]["gain"] == EYE_GAIN
    predecessors, words = read_eye()
    tapes = tuple(GLYPH_BANK[word] for word in words)
    base = json.loads((OUT / "prior_check.json").read_text()) if resume else {}
    cohorts = base.get("cohorts", [])
    replayed = 0
    if resume:
        for group, exponent in enumerate(EXPONENTS):
            indices = [REPEATS * group + case for case in (0, 7, 63, 511, 1022)]
            reference = [plant(tapes, predecessors, exponent, True, rng_for(17, case))[0] for case in indices]
            assert np.array_equal(batched_plant(tapes, predecessors, exponent, indices), reference)
            replayed += len(indices)
    for group, exponent in enumerate(EXPONENTS):
        cohort = cohorts[group] if group < len(cohorts) else {}
        scores = cohort.get("scores", [])
        settings = cohort.get("settings", [])
        if len(scores) == REPEATS:
            continue
        stride = 64 if resume else 16
        for start in range(len(scores), REPEATS, stride):
            if time.process_time() - cpu0 > cpu_cap:
                break
            cases = range(REPEATS * group + start, REPEATS * group + min(start + stride, REPEATS))
            if resume:
                panels = batched_plant(tapes, predecessors, exponent, cases)
            else:
                panels = np.stack([
                    plant(tapes, predecessors, exponent, True, rng_for(17, case))[0] for case in cases
                ])
            rows = select(panels)
            settings.extend(row["setting"] for row in rows)
            scores.extend(row["gain"] for row in rows)
        if not scores:
            break
        hits = sum(score <= EYE_GAIN + TOL for score in scores)
        tail = (hits + 1) / (REPEATS + 1) if len(scores) == REPEATS else None
        finished = {
            "exponent": exponent, "scores": scores, "settings": settings, "hits": hits,
            "tail": tail, "adjusted_tail": min(1., tail * len(EXPONENTS)) if tail is not None else None,
            "quantiles": np.quantile(scores, [0, .05, .5, .95, 1]).tolist(),
        }
        if group < len(cohorts):
            cohorts[group] = finished
        else:
            cohorts.append(finished)
        print(f"Exponent {exponent:g}: {len(scores)} cases and {hits} lower hits, "
              f"{time.process_time() - cpu0:.1f} CPU seconds", flush=True)
    write_receipt("prior_check.json", {
        "eye_gain": EYE_GAIN, "menu": MENU, "cohorts": cohorts,
        "capped": sum(len(row["scores"]) for row in cohorts) != len(EXPONENTS) * REPEATS,
        "batched_parity_packets": replayed,
        "cpu_seconds": time.process_time() - cpu0 + base.get("cpu_seconds", 0.),
        "wall_seconds": time.perf_counter() - wall0 + base.get("wall_seconds", 0.),
    })


def audit_prior_check():
    wall0, cpu0 = time.perf_counter(), time.process_time()
    receipt = json.loads((OUT / "prior_check.json").read_text())
    assert receipt["eye_gain"] == EYE_GAIN
    geometry = physical_words()
    index_maps = chart_indices()
    checked = []
    error = 0.
    for group, cohort in enumerate(receipt["cohorts"]):
        indices = {i for i, score in enumerate(cohort["scores"]) if score <= EYE_GAIN + TOL}
        assert len(indices) == cohort["hits"]
        if len(cohort["scores"]) == REPEATS:
            tail = (1 + len(indices)) / (1 + REPEATS)
            assert tail == cohort["tail"]
            assert min(1., tail * len(EXPONENTS)) == cohort["adjusted_tail"]
        indices.update(range(0, len(cohort["scores"]), 64))
        closest = sorted(range(len(cohort["scores"])), key=lambda i: abs(cohort["scores"][i] - EYE_GAIN))
        indices.update(closest[:4])
        indices = sorted(indices)
        panels = [replay_plant(geometry, cohort["exponent"], "rotated", REPEATS * group + case, 17)[0]
                  for case in indices]
        found = direct_settings(np.array(panels, dtype=np.int16), index_maps, False)
        for case, packet, setting in zip(indices, panels, found, strict=True):
            assert list(setting) == cohort["settings"][case]
            replayed = math.fsum(literal_predictive_gains(packet, setting))
            error = max(error, abs(replayed - cohort["scores"][case]))
            assert (replayed <= EYE_GAIN + TOL) == (cohort["scores"][case] <= EYE_GAIN + TOL)
        checked.append(len(indices))
    assert error < TOL
    write_receipt("prior_audit.json", {
        "checked_cases": checked, "max_gain_error": error,
        "cpu_seconds": time.process_time() - cpu0, "wall_seconds": time.perf_counter() - wall0,
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("run", "resume", "audit"))
    parser.add_argument("--cpu-cap", type=float, default=160)
    args = parser.parse_args()
    if args.stage in ("run", "resume"):
        run_prior_check(args.cpu_cap, resume=args.stage == "resume")
    else:
        audit_prior_check()
