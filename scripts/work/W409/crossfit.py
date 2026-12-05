"""Nine-body edge detection with three held-out folds and conditional refitting."""

import argparse
from collections import Counter
from fractions import Fraction
from itertools import chain
import json
from math import prod
from pathlib import Path
import random
from time import perf_counter

from power import ARMS, BULK, hash_file, plan_body, protocol_hash, read, save
from score import train_rank, unpack, upper_tail


STAGE = "crossfit"
HEADER = "### Follow-up 3 — Test rotating held-out thirds on nine bodies"
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
PACKETS = 24
SHUFFLES = 199
MINIMUM = 172


def rng(*parts):
    return random.Random(":".join(str(item) for item in (20261203409, STAGE) + parts))


def occupied():
    prior = [read(f"{stage}_answers")["editions"] for stage in ("primary", "power")]
    indices = {edition: [] for edition in ("EN", "FI")}
    for pool in prior:
        for edition, record in pool.items():
            for packet in record["packets"]:
                for index, (runo, lo, _) in enumerate(packet["roots"]):
                    used = max(bodies[index]["words"] for bodies in packet["doses"].values())
                    indices[edition].append((runo, lo, lo + used))
    return indices


def build():
    from generate import EDITIONS, codebook, inventory, load_words, named_map, sample_envelopes

    freeze = protocol_hash(HEADER)
    reserved = occupied()
    bank, answers = [], {}
    for edition in EDITIONS:
        words, digest = load_words(edition)
        roots = sample_envelopes(words, rng("roots", edition), PACKETS * len(LENGTHS), reserved[edition], letters=MINIMUM)
        units = inventory(words)
        code = codebook(units)
        answers[edition] = {"sha256": digest, "inventory": units, "packets": []}
        for packet in range(PACKETS):
            anchors = roots[packet * len(LENGTHS):(packet + 1) * len(LENGTHS)]
            naming = named_map(words, code, rng("naming", edition, packet))
            truth = {"roots": anchors, "naming": naming, "doses": {50: []}}
            answers[edition]["packets"].append(truth)
            arms = {arm: [] for arm in ARMS}
            for body, (nominal, (runo, lo, hi)) in enumerate(zip(LENGTHS, anchors)):
                frames, item = plan_body(words[runo][lo:hi], edition, packet, body, 50, nominal, code, naming, draw=rng)
                truth["doses"][50].append(item)
                for arm, frame in frames.items():
                    arms[arm].append(frame)
            bank.extend(((edition, packet, 50, arm), arms[arm]) for arm in ARMS)
    rng("tickets").shuffle(bank)
    views, names = {}, {}
    for index, (conditions, tape) in enumerate(bank):
        ticket = f"t{index:03d}"
        views[ticket] = tape
        names[ticket] = conditions
    save(f"{STAGE}_views", views)
    save(f"{STAGE}_answers", {"editions": answers, "lookup": names, "protocol_sha256": freeze})
    print(f"wrote {len(views)} fresh cross-fit tickets")


def fold_evidence(earlier, held, side):
    rank = train_rank(earlier, side)
    selected = set(rank)
    if not selected:
        return rank, Counter(), []
    slot = (0, -1)[side]
    hits = Counter()
    counts = []
    for word in held:
        if len(word) < 3:
            continue
        if word[slot] in selected:
            hits[word[slot]] += 1
        n = sum(ch in selected for ch in word)
        if n:
            counts.append((n, len(word)))
    return rank, hits, counts


def joint(chunks, detail=False):
    tallies = [[], []]
    for fold in range(3):
        training = list(chain.from_iterable(words for i, words in enumerate(chunks) if i != fold))
        test = chunks[fold]
        for side in range(2):
            tallies[side].append(fold_evidence(training, test, side))
    summaries, valid = [], True
    for folds in tallies:
        total = sum(n for _, _, counts in folds for n, _ in counts)
        hits = sum(sum(labels.values()) for _, labels, _ in folds)
        valid &= hits >= 2 and 5 * hits >= 4 * total
        if detail:
            combined = Counter()
            for _, labels, _ in folds:
                combined.update(labels)
            summaries.append({"hits": dict(combined), "total": total, "ranks": [rank for rank, _, _ in folds]})
    statistic = Fraction(1)
    if valid:
        products = (prod(upper_tail(sum(hits.values()), counts) for _, hits, counts in folds) for folds in tallies)
        statistic = max(products)
    return (statistic, summaries) if detail else statistic


def chunk_words(bodies):
    return [unpack(bodies[low:low + 3]) for low in (0, 3, 6)]


def permutation(chunks, draw):
    reordered = [[word[:] for word in chunk] for chunk in chunks]
    for word in chain.from_iterable(reordered):
        draw.shuffle(word)
    return reordered


def score_ticket(ticket, tape):
    from power import decide

    chunks = chunk_words(tape)
    observed, details = joint(chunks, detail=True)
    draw = rng("calibration", ticket)
    nulls = [joint(permutation(chunks, draw)) for _ in range(SHUFFLES)]
    at_least = sum(null <= observed for null in nulls)
    return {"stat": [observed.numerator, observed.denominator], "details": details,
            "equal_or_better_null": at_least, "strictly_better_null": sum(null < observed for null in nulls),
            "non_abstained_null": sum(null < 1 for null in nulls),
            "call": (1 + at_least) * 20 <= 1 + SHUFFLES,
            "baseline": decide(tape, 6, 3)}


def score():
    begin = perf_counter()
    views = read(f"{STAGE}_views")
    scores = {}
    for ticket, tape in views.items():
        scores[ticket] = score_ticket(ticket, tape)
    checksum = save(f"{STAGE}_scores", scores)
    save(f"{STAGE}_seal", {"views_sha256": hash_file(BULK / f"{STAGE}_views.json"), "scores_sha256": checksum,
                           "score_sha256": hash_file(Path(__file__).with_name("score.py")),
                           f"{STAGE}_sha256": hash_file(Path(__file__)), "tickets": len(scores),
                           "seconds": perf_counter() - begin})
    print(f"sealed {len(scores)} predictions and {len(scores) * SHUFFLES} shuffled refits: {checksum}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("build", "score"))
    {"build": build, "score": score}[parser.parse_args().stage]()
