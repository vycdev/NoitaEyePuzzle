"""Compare unmodified C1 with a guarded margin normalized by the runner-up gaps."""
from collections import Counter
from hashlib import sha256
from math import isclose
from statistics import median

from se1468_grade import FLOOR, MARGIN, definitions
from se1468_packets import ASSETS, replay
from se1468_runtime import iter_lines, native_path

TOP = 20
MINIMUM = 1007


def distance(left, right):
    return sum(a != b for a, b in zip(left, right, strict=True))


def top_pool(packet, budget, meta_path, witness_paths):
    rows = [row for row in iter_lines(meta_path) if row["seconds"] <= budget]
    ranked = sorted(rows, key=lambda row: (-row["S"], row["rank"]))
    needed = {row["rank"] for row in ranked[:TOP]}
    witnesses = {}
    for path in witness_paths:
        for row in iter_lines(path):
            if row["rank"] in needed:
                prior = witnesses.setdefault(row["rank"], row)
                assert prior == row
        if needed <= witnesses.keys():
            break
    if needed - witnesses.keys():
        raise ValueError(f"Missing top witnesses at {meta_path}: {sorted(needed - witnesses.keys())}")
    buffers = []
    for row in ranked[:TOP]:
        entry = witnesses[row["rank"]]
        assert entry["seconds"] == row["seconds"]
        decoded = replay(packet, entry["witness"])
        assert sha256(decoded).hexdigest() == row["text_sha256"]
        buffers.append(decoded)
    return ranked, buffers


def summarize(packet, ranked, buffers, rule):
    if not ranked:
        return dict(certificates=0, floor_certificates=0, C1=None, C1_source=None,
                    R2=None, profile=None)
    import numpy as np

    table_path = ASSETS / f"lm_{packet['language']}.bin"
    lms = dict(packet, lm_path=table_path, S_path=ASSETS / f"S_{packet['language']}.bin")
    texts = np.frombuffer(b"".join(buffers), dtype=np.uint8).reshape(len(buffers), 1027)
    scores = definitions("scripts/bp1400_run.py", {"scores"}, dict(np=np))["scores"]
    for order, name in ((4, "old4"), (5, "S")):
        assert all(isclose(float(x), row[name], abs_tol=1e-10, rel_tol=0)
                   for x, row in zip(scores(texts, lms, order), ranked[:TOP], strict=True))
    table = lambda lang, order: np.memmap(table_path, dtype="<f8", mode="r")
    guard = definitions("scripts/gd1404_guard.py", {"features", "gram_indices", "allows"},
                        dict(np=np, ALPHABET=27, table=table, CANDIDATES=("worst_message",)))
    known = [[x is not None for x in row] for row in packet["crib"]]
    language = packet["language"]
    quality = guard["features"](texts[0], known, language, ("worst_message",))
    first = ranked[0]
    assert isclose(quality["four_gram"], first["old4"], abs_tol=1e-10, rel_tol=0)
    guarded = guard["allows"]("worst_message", rule["worst_message"], quality, language, known)
    consensus = bytes(Counter(column).most_common(1)[0][0] for column in zip(*buffers, strict=True))
    medoid_idx = min(range(len(buffers)), key=lambda i: distance(buffers[i], consensus))
    radius = max(distance(buffers[medoid_idx], other) for other in buffers)
    medoid = ranked[medoid_idx]
    lead = first["S"] - ranked[1]["S"] if len(ranked) >= 2 else None
    spread = first["S"] - ranked[len(buffers) - 1]["S"]
    ratio = lead / spread if spread > 0 else None
    runner_gaps = [ranked[i]["S"] - ranked[i+1]["S"] for i in range(1, len(buffers)-1)]
    typical_gap = median(runner_gaps) if runner_gaps else None
    gap_ratio = lead / typical_gap if typical_gap else None
    r2 = medoid if medoid["old4"] >= FLOOR and radius <= .02 * len(consensus) else None
    r0 = first if first["old4"] >= FLOOR and guarded and (lead is None or lead > MARGIN) else None
    profile = dict(first=first, medoid=medoid, top_count=len(buffers), radius=radius, lead=lead,
                   spread=spread, relative_lead=ratio, median_runner_gap=typical_gap,
                   lead_over_median_runner_gap=gap_ratio, guarded=bool(guarded),
                   worst_message=quality["worst_message"],
                   first_to_consensus=distance(buffers[0], consensus),
                   first_median_distance=median(distance(buffers[0], other) for other in buffers))
    return dict(certificates=len(ranked), floor_certificates=sum(row["old4"] >= FLOOR for row in ranked),
                C1=r2 or r0, R2=r2, C1_source="R2" if r2 else "guarded R0" if r0 else None,
                profile=profile)


def c1s(pool, config):
    if config is None or not pool["profile"]:
        return None, None
    profile = pool["profile"]
    if pool["C1"]:
        return pool["C1"], pool["C1_source"]
    if (profile["first"]["old4"] >= FLOOR and profile["guarded"]
            and profile["top_count"] >= config["min_candidates"]
            and profile["first"]["rank"] == profile["medoid"]["rank"]
            and profile["first_to_consensus"] <= config["max_first_to_consensus"]
            and profile["lead_over_median_runner_gap"] is not None
            and profile["lead_over_median_runner_gap"] >= config["min_gap_ratio"]):
        return profile["first"], "guarded relative S margin"
    return None, None


def result(pick, ranked, buffers, truth):
    if pick is None:
        return None
    index = next(i for i, row in enumerate(ranked[:TOP]) if row["rank"] == pick["rank"])
    residuals = None if truth is None else [
        i for i, (a, b) in enumerate(zip(buffers[index], truth, strict=True)) if a != b]
    return dict(pick, reencrypted_messages=9,
                correct=None if residuals is None else len(truth) - len(residuals),
                equivalent_differences=residuals)


def load_live(tag, packet, seconds):
    return top_pool(packet, seconds, native_path(tag, ".certificates.jsonl"),
                    [native_path(tag, ".texts.jsonl")])
