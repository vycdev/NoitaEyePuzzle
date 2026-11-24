"""Recount the ranks and gate from sealed practice scores without the fitter."""

import hashlib
import math
import os
import random
import statistics

for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np

from ap1745_inputs import CARDS, OUT, WORK, clock, digest, pin, read, write


def log_rank(matrix, slots):
    ranks = []
    for scores, slot in zip(matrix, slots, strict=True):
        values = scores.tolist()
        target = values[slot]
        ordered = sorted(values, reverse=True)
        first = ordered.index(target) + 1
        tied = values.count(target)
        ranks.append(statistics.mean(math.log(p) for p in range(first, first + tied)))
    return statistics.mean(ranks)


def audit():
    clock("audit_begin")
    protocol = read(OUT / "PROTOCOL.json")
    panel = read(OUT / "PILOT.json")
    seal = read(OUT / "SCORES_SEAL.json")
    assert panel["seal"] == pin(OUT / "SCORES_SEAL.json")
    assert seal["protocol"] == pin(OUT / "PROTOCOL.json")
    standard = panel["panels"]["standard"]
    biased = panel["panels"]["reader_biased"]
    drawn = read(OUT / "DRAWS.json")
    sample = protocol["cohorts"]["test"]
    uniform = statistics.mean(math.log(p) for p in range(1, 84))
    cases, chars, arrows, counts = 0, 0, 0, {}
    for name, splits in drawn.items():
        for split, rows in splits.items():
            cipher = read(WORK / f"{name}_{split}.inputs.json")
            answers = read(WORK / f"{name}_{split}.truth.json")
            for packet, answer, proof in zip(cipher, answers, rows, strict=True):
                assert tuple(map(len, packet)) == tuple(protocol["messages"])
                assert sorted(answer) == list(CARDS)
                assert digest(packet) == proof["ciphertext_sha256"]
                assert digest(answer) == proof["reset_truth_sha256"]
                assert all(proof["roundtrip"][field] for field in ("decoded", "forward", "reverse"))
                cases += 1
                chars += proof["roundtrip"]["letters"]
                arrows += proof["checks"]
    results = {"standard": standard, "reader_biased": biased,
               **{f"marker_{name}": row for name, row in panel["marker_diagnostic"].items()}}
    for name, result in results.items():
        arm = "standard" if name == "standard" else "reader_biased"
        truth = read(WORK / f"{arm}_test.truth.json")
        with np.load(WORK / f"{name}.scores.npz", allow_pickle=False) as packed:
            matrices = [np.round(packed[key], 10) for key in ("baseline", "arrow")]
        hashes = [hashlib.sha256(m.astype("<f8").tobytes()).hexdigest() for m in matrices]
        assert dict(zip(("baseline", "arrow"), hashes, strict=True)) == seal["matrices"][name]
        passes = [0, 0, 0]
        for index, (expected, case, labeled) in enumerate(zip(truth, sample, result["cases"], strict=True)):
            shuffled = random.Random(case["shuffle_seed"]).sample(expected, 83)
            baseline, arrow = (log_rank(m[index], expected) for m in matrices)
            null_base, null_arrow = (log_rank(m[index], shuffled) for m in matrices)
            contrasts = [uniform - baseline, baseline - arrow, null_base - null_arrow]
            for value, key in zip(contrasts, ("baseline_over_uniform", "improvement", "shuffled_improvement"),
                                  strict=True):
                assert abs(value - labeled[key]) < 1e-12
            passes = [count + (value >= protocol["decision"]["margin_nats"])
                      for count, value in zip(passes, contrasts, strict=True)]
        counts[name] = dict(zip(("baseline_over_uniform_passes", "arrow_over_baseline_passes", "shuffled_passes"),
                                passes, strict=True))
        assert all(result["summary"][field] == value for field, value in counts[name].items())
    threshold = protocol["decision"]
    qualified = {name: row["arrow_over_baseline_passes"] >= threshold["held_out_passes_min"] and
                 row["shuffled_passes"] <= threshold["shuffled_passes_max"] for name, row in counts.items()}
    assert qualified["standard"] == panel["normal_gate"]
    assert qualified["reader_biased"] == panel["physical_positive_powered"]
    assert (qualified["standard"] and qualified["reader_biased"]) == panel["stage3_authorized"]
    assert read(OUT / "STAGE3.json")["status"] == ("EYE_SCORE_COMPLETE" if panel["stage3_authorized"]
                                                   else "SKIPPED_BY_PREREGISTERED_GATE")
    assert (OUT / "EYE_PRIOR.json").is_file() == panel["stage3_authorized"]
    write(OUT / "AUDIT.json", dict(puzzle_packets=cases, letters=chars, arrow_checks=arrows,
                                   recomputed_deck_grades=len(sample) * len(results), counts=counts,
                                   gate=panel["stage3_authorized"], scores_verified_before_rank_recount=True))
    clock("audit_checkpoint", decks=cases, rank_recounts=len(sample) * len(results))


if __name__ == "__main__":
    audit()
