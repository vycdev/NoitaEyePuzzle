"""W195's frozen count screen. Run from the repository root with Python -B."""

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.special import gammaln

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "W146"))
from frequency import NAMES, emission_words, read_csv


ROOT = Path("results/work/W195")
SEED = 19520261203
TRIM = 24
TRAIN = 6
REPS = 399
TOL = 1e-10
RANKS = 28
BANKS = (slice(0, 28), slice(28, 56), slice(56, 83))
SIZES = (28, 28, 27)
GLYPH_BANK = np.repeat(np.arange(3), SIZES)
RANK = np.arange(RANKS)
CYCLE = (RANK[:, None] + RANK) % RANKS
BACK = (RANK - RANK[:, None]) % RANKS
MENU = RANKS ** 3
BATCH = 16
LOG_COUNT = np.log(np.arange(1, 10001))
COUNT_LOG_COUNT = np.arange(len(LOG_COUNT)) * LOG_COUNT
FACTORIAL_LOG = gammaln(np.arange(1, len(LOG_COUNT) + 1))


def rng_for(stage, case=0):
    return np.random.default_rng(np.random.SeedSequence([SEED, stage, case]))


def read_eye():
    predecessors, words = read_csv()
    messages = json.loads(Path("data/derived/messages.json").read_text())["messages"]
    for name, predecessor, word in zip(NAMES, predecessors, words, strict=True):
        body = messages[name]["values"][1:]
        assert body[TRIM - 1] == predecessor
        assert np.array_equal(body[TRIM:], word)
    return predecessors, words


def counts_of(words):
    return np.array([np.bincount(word, minlength=83) for word in words], dtype=np.int16)


def rank_map(settings):
    """Return one glyph-to-rank row for each (second start, third start, omission)."""
    second, third, omitted = settings.T
    ring = CYCLE[third]
    shortened = ring[ring != omitted[:, None]].reshape(-1, 27)
    return np.concatenate((np.broadcast_to(RANK, (len(settings), 28)),
                           CYCLE[second], shortened), axis=1)


def pooled_terms(counts, terms):
    """Sum a per-rank score using prefix and suffix sums around one omission.

    With d the first two banks' aligned counts, a third-bank walk at s3 sees
    d[(s3+k)%28] at step k. It adds third-bank count k before omission step q
    and third-bank count k-1 after q. The missing rank retains its d count.
    """
    pair = counts[:, None, BANKS[0]] + counts[:, 28 + BACK]
    walk = pair[:, :, CYCLE]
    third = counts[:, None, None, BANKS[2]]
    scores = terms[walk]
    scores[..., 1:] += np.cumsum(terms[walk[..., :-1] + third], axis=-1)
    after = terms[walk[..., 1:] + third]
    scores[..., :-1] += np.cumsum(after[..., ::-1], axis=-1)[..., ::-1]
    return scores, walk


def train_scores(counts, posterior=False):
    table = FACTORIAL_LOG if posterior else COUNT_LOG_COUNT
    scores, walk = pooled_terms(counts, table)
    n12 = counts[:, :56].sum(axis=1)[:, None, None, None]
    n3 = counts[:, BANKS[2]].sum(axis=1)[:, None, None, None]
    total = n12 + n3 + RANKS
    if posterior:
        # Beta-binomial factor for the omitted rank and Dirichlet factor for
        # the remaining ranks. Their factorial h! terms cancel in this form.
        scores += FACTORIAL_LOG[n12 - walk + 26]
        scores -= FACTORIAL_LOG[n12 + 27]
        scores -= FACTORIAL_LOG[total - walk - 2]
        scores += FACTORIAL_LOG[27]
    else:
        scores -= n3 * LOG_COUNT[total - walk - 2]
        scores -= n12 * LOG_COUNT[total - 1]
    # The walk axis q is relative to the third start. Use absolute omission
    # on the last axis so array order is the specified lexicographic order.
    return np.take_along_axis(scores, BACK[None, None, :, :], axis=-1)


def predictive_gains(train, held, settings, baseline, posterior=False):
    mapping = rank_map(settings)
    weights = np.ones((len(train), RANKS), dtype=np.int16)
    rows = np.arange(len(train))[:, None]
    np.add.at(weights, (rows, mapping), train)
    totals = weights.sum(axis=1)
    omitted_weights = weights[np.arange(len(train)), settings[:, 2]]
    third_totals = totals - omitted_weights
    full_totals = third_totals if posterior else totals
    denominators = np.column_stack((full_totals, full_totals, third_totals))
    pooled = np.log(weights[rows, mapping].astype(np.float64)) - np.log(denominators[:, GLYPH_BANK])
    if posterior:
        n12 = train[:, :56].sum(axis=1) + RANKS
        omitted = (mapping[:, :56] == settings[:, 2, None])
        present_log = np.log(n12 - omitted_weights) - np.log(n12)
        omitted_log = np.log(omitted_weights.astype(np.float64)) - np.log(n12)
        pooled[:, :56] = np.where(omitted, omitted_log[:, None], pooled[:, :56] + present_log[:, None])
    return ((pooled - baseline)[:, None, :] * held).sum(axis=-1)


def select(panels, capture_ties=False, unaligned=False, posterior=False):
    """Refit the whole selector for one or more complete nine-panel tables."""
    outputs = []
    for start in range(0, len(panels), BATCH):
        block = panels[start:start + BATCH]
        train = block[:, :TRAIN].sum(axis=1, dtype=np.int16)
        held = block[:, TRAIN:]
        bank_totals = np.column_stack([(train[:, bank] + 1).sum(axis=1) for bank in BANKS])
        baseline = np.log(train.astype(np.float64) + 1) - np.log(bank_totals[:, GLYPH_BANK])
        all_scores = train_scores(train, posterior=posterior)
        scores = all_scores.reshape(-1, MENU)
        max_scores = scores.max(axis=1)
        winners = scores >= max_scores[:, None] - TOL
        first = winners.argmax(axis=1)
        settings = np.column_stack(np.unravel_index(first, (RANKS,) * 3))
        gains = predictive_gains(train, held, settings, baseline, posterior=posterior)

        if unaligned:
            unaligned_scores = all_scores[:, 0, 0, :]
            unaligned_winners = unaligned_scores >= unaligned_scores.max(axis=1)[:, None] - TOL
            omissions = unaligned_winners.argmax(axis=1)
            unaligned_settings = np.column_stack((np.zeros((len(block), 2), dtype=int), omissions))
            unaligned_gains = predictive_gains(train, held, unaligned_settings, baseline, posterior=posterior)

        for i, setting in enumerate(settings):
            output = {
                "setting": setting.tolist(),
                "train_log_likelihood": float(scores[i, first[i]]),
                "panel_gains": gains[i].tolist(),
                "gain": float(gains[i].sum()),
            }
            if capture_ties:
                tied = np.flatnonzero(winners[i])
                coordinates = np.column_stack(np.unravel_index(tied, (RANKS,) * 3))
                output["ties"] = coordinates.tolist()
                output["tied_maps"] = len(np.unique(rank_map(coordinates), axis=0))
            if unaligned:
                output["unaligned"] = {
                    "omission": int(omissions[i]),
                    "tied_omissions": np.flatnonzero(unaligned_winners[i]).tolist(),
                    "train_log_likelihood": float(unaligned_scores[i, omissions[i]]),
                    "panel_gains": unaligned_gains[i].tolist(),
                    "gain": float(unaligned_gains[i].sum()),
                }
            outputs.append(output)
    return outputs


def shuffled_counts(panels, rng, *, global_charts=False, repeats=REPS):
    output = np.empty((repeats, *panels.shape), dtype=panels.dtype)
    chart_count = 1 if global_charts else len(panels)
    for bank, size in zip(BANKS, SIZES, strict=True):
        shapes = (repeats, chart_count, size)
        indices = rng.permuted(np.broadcast_to(np.arange(size), shapes), axis=-1)
        output[:, :, bank] = np.take_along_axis(panels[None, :, bank], indices, axis=-1)
    return output


def decision(observed, references):
    null_gains = np.array([reference["gain"] for reference in references])
    hits = int(np.count_nonzero(null_gains >= observed["gain"] - TOL))
    tail = (hits + 1) / (len(references) + 1)
    positives = sum(gain > TOL for gain in observed["panel_gains"])
    return {
        "upper_hits": hits,
        "tail": tail,
        "positive_panels": positives,
        "call": observed["gain"] > TOL and positives >= 2 and tail <= .05,
        "null_quantiles": np.quantile(null_gains, [0, .05, .5, .95, 1]).tolist(),
    }


def plant(tapes, predecessors, exponent, shared, rng, arbitrary=False):
    truth = None
    if arbitrary:
        weights = rng.permutation(np.arange(1, 29, dtype=float) ** -exponent)
        omitted = rng.integers(RANKS)
        glyph_weights = np.concatenate((weights, rng.permutation(weights),
                                        rng.permutation(np.delete(weights, omitted))))
    elif shared:
        weights = rng.permutation(np.arange(1, 29, dtype=float) ** -exponent)
        truth = rng.integers(RANKS, size=3)
        glyph_weights = weights[rank_map(truth[None, :])[0]]
    else:
        glyph_weights = np.concatenate([
            rng.permutation(np.arange(1, size + 1, dtype=float) ** -exponent) for size in SIZES
        ])
    probabilities = np.zeros((3, 83), dtype=float)
    for b, bank in enumerate(BANKS):
        probabilities[b, bank] = glyph_weights[bank] / glyph_weights[bank].sum()
    words = []
    for tape, predecessor in zip(tapes, predecessors, strict=True):
        word = emission_words(probabilities[tape], predecessor, 1, rng)[0]
        assert word[0] != predecessor and np.all(word[1:] != word[:-1])
        assert np.array_equal(GLYPH_BANK[word], tape)
        words.append(word)
    return counts_of(words), truth


def grade_truth(selected, truth):
    if truth is None:
        return {}
    tied = np.array(selected["ties"])
    omissions = set(tied[:, 2])
    true_map = rank_map(truth[None, :])[0]
    tied_maps = rank_map(tied)
    return {
        "truth": truth.tolist(),
        "omission_in_ties": int(truth[2]) in omissions,
        "unique_correct_omission": omissions == {int(truth[2])},
        "map_in_ties": bool(np.any(np.all(tied_maps == true_map, axis=1))),
        "unique_correct_map": bool(np.all(tied_maps == true_map)),
        "raw_offsets_ambiguous": len(np.unique(tied[:, :2], axis=0)) > 1,
        "lexicographic_tuple_exact": selected["setting"] == truth.tolist(),
    }


def write_receipt(filename, data):
    ROOT.mkdir(parents=True, exist_ok=True)
    with (ROOT / filename).open("w") as handle:
        json.dump(data, handle, separators=(",", ":"), allow_nan=False)
        handle.write("\n")


def run_eye(panels, global_charts=False):
    wall0, cpu0 = time.perf_counter(), time.process_time()
    selected = select(panels[None, :, :], capture_ties=True, unaligned=True)[0]
    stage = 5 if global_charts else 1
    controls = shuffled_counts(panels, rng_for(stage), global_charts=global_charts)
    references = select(controls)
    result = decision(selected, references)
    write_receipt("chart_eye.json" if global_charts else "eye.json", {
        "seed": SEED, "menu": MENU, "panels": panels.tolist(), "selected": selected,
        "references": references, "decision": result, "global_charts": global_charts,
        "wall_seconds": time.perf_counter() - wall0, "cpu_seconds": time.process_time() - cpu0,
    })
    print(json.dumps({"selected": selected, "decision": result}), flush=True)


def supplied_gains(panels, truth):
    train = panels[:TRAIN].sum(axis=0, dtype=np.int16)[None, :]
    held = panels[None, TRAIN:, :]
    bank_totals = np.array([(train[:, bank] + 1).sum() for bank in BANKS])
    baseline = np.log(train.astype(np.float64) + 1) - np.log(bank_totals[GLYPH_BANK])
    return predictive_gains(train, held, truth[None, :], baseline)[0].tolist()


def run_calibration(tapes, predecessors, cpu_cap, global_charts=False):
    wall0, cpu0 = time.perf_counter(), time.process_time()
    cases = []
    capped = False
    for case in range(96):
        if time.process_time() - cpu0 > cpu_cap:
            capped = True
            break
        shared = case < 48
        exponent = (.5, 1.)[(case % 48) // 24]
        counts, truth = plant(tapes, predecessors, exponent, shared, rng_for(2 if shared else 3, case))
        selected = select(counts[None, :, :], capture_ties=True, unaligned=True)[0]
        stage = 6 if global_charts else 4
        references = select(shuffled_counts(counts, rng_for(stage, case), global_charts=global_charts))
        result = decision(selected, references)
        record = {
            "case": case, "shared": shared, "exponent": exponent, "selected": selected,
            "decision": result, "truth_grade": grade_truth(selected, truth),
        }
        if global_charts and shared:
            record["supplied_panel_gains"] = supplied_gains(counts, truth)
        cases.append(record)
        if (case + 1) % 8 == 0:
            print(f"{case + 1}/96 calibration cases, {time.process_time() - cpu0:.1f} CPU seconds",
                  flush=True)
    write_receipt("chart_plants.json" if global_charts else "plants.json", {
        "seed": SEED, "menu": MENU, "control_count": REPS, "cases": cases,
        "global_charts": global_charts,
        "cpu_cap": cpu_cap, "capped": capped,
        "wall_seconds": time.perf_counter() - wall0, "cpu_seconds": time.process_time() - cpu0,
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("eye", "calibrate", "chart-eye", "chart-calibrate"))
    parser.add_argument("--cpu-cap", type=float, default=1900)
    args = parser.parse_args()
    predecessors, words = read_eye()
    global_charts = args.stage.startswith("chart")
    if args.stage.endswith("eye"):
        run_eye(counts_of(words), global_charts=global_charts)
    else:
        run_calibration(tuple(GLYPH_BANK[word] for word in words), predecessors, args.cpu_cap,
                        global_charts=global_charts)


if __name__ == "__main__":
    main()
