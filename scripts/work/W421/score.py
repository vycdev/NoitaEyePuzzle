"""Score the sealed blind menus and lock validation decisions using development."""

import argparse
from collections import Counter
import math
import sys
import time

from protocol import (
    ARMS, BULK, EPS, METHODS, OUT, PHASES, QUOTA, ROOT, SOURCE_PATHS, phase_path,
    pins, read, utc, verify, verify_freeze, write,
)

sys.path.insert(0, str(ROOT / "scripts/work/W403"))
from screen import PALETTES, RANK, counts_for, load_w372, local_mean, tables_for


def types(tokens, method):
    if method == "word":
        return set(tokens)
    return {token[:4] for token in tokens if len(token) >= 4}


def document_counts(training, method):
    counts = Counter()
    for section in training:
        counts.update(types(section, method))
    return dict(counts)


def jaccard(head, tail, idf):
    union = head | tail
    if not union:
        return 0.0
    common = head & tail
    return math.fsum(idf[key] for key in common) / math.fsum(idf[key] for key in union)


def describe(matrix):
    row_picks = [
        [i for i, score in enumerate(row) if score >= max(row) - EPS] for row in matrix
    ]
    means = [
        (matrix[0][j] + matrix[1][1 - j]) / 2 for j in range(2)
    ]
    best = max(means)
    return {
        "matrix": matrix, "row_picks": row_picks, "assignment_means": means, "best": best,
        "assignments": [j for j, score in enumerate(means) if score >= best - EPS],
    }


def score_menus(rows, docs, tables):
    unseen = 1 + math.log(17)
    vocab = {source: {
        method: {key: 1 + math.log(17 / (count + 1)) for key, count in counts.items()}
        for method, counts in methods.items()
    } for source, methods in docs.items()}
    for row in rows:
        source, heads = row["source"], row["openers"]
        lang = "EN" if source == "epic_en" else "FI"
        arms = {}
        for arm, tails in row["offers"].items():
            if tails is None:
                arms[arm] = None
                continue
            arms[arm] = {}
            for method in METHODS[:2]:
                a, b = [types(tokens, method) for tokens in heads], [types(tokens, method) for tokens in tails]
                weights = dict.fromkeys(set.union(*a, *b), unseen)
                weights.update({key: vocab[source][method].get(key, unseen) for key in weights})
                arms[arm][method] = describe([[jaccard(x, y, weights) for y in b] for x in a])
            ranks = [
                tuple(RANK[c] for token in tokens for c in token
                      if c in RANK and RANK[c] < PALETTES[lang])
                for tokens in heads + tails
            ]
            arms[arm]["w403"] = describe([
                [local_mean(a + b, tables[lang]) for b in ranks[2:]] for a in ranks[:2]
            ])
        yield {"id": row["id"], "source": source, "arms": arms}


def verify_inputs(*paths):
    seal = read(OUT / "input_seal.json")
    verify(seal["freeze"])
    verify({str(path.relative_to(ROOT)): seal["bulk"][str(path.relative_to(ROOT))] for path in paths})


def score():
    start = time.perf_counter()
    verify_freeze()
    input_files = [BULK / "training.json.gz", *(phase_path(phase, "menus") for phase in PHASES)]
    verify_inputs(*input_files)
    training = read(input_files[0])
    docs = {source: {method: document_counts(sections, method) for method in METHODS[:2]}
            for source, sections in training.items()}
    counts = counts_for(load_w372())
    tables = tables_for(counts)
    docs_path = BULK / "document_frequencies.json.gz"
    write(docs_path, docs)
    outputs = [docs_path]
    for phase in PHASES:
        output = phase_path(phase, "scores")
        write(output, list(score_menus(read(phase_path(phase, "menus")), docs, tables)))
        outputs.append(output)
    write(OUT / "score_seal.json", {
        "utc": utc(),
        "input_seal": pins([OUT / "input_seal.json"]),
        "bulk": pins(outputs),
        "document_types": {source: {method: len(counts) for method, counts in methods.items()}
                           for source, methods in docs.items()},
        "w403_training_terms": {lang: sum(row[-1] for row in table) for lang, table in counts.items()},
        "wall_seconds": time.perf_counter() - start,
        "regenerate": "python3 -B scripts/work/W421/score.py score",
    })


def assigned_column(truth):
    return truth["column_order"]["natural"].index(0)


def lock():
    start = time.perf_counter()
    verify_freeze()
    score_seal = read(OUT / "score_seal.json")
    verify(score_seal["input_seal"])
    verify(score_seal["bulk"])
    dev_truth = phase_path("development", "truth")
    verify_inputs(dev_truth)
    development = read(phase_path("development", "scores"))
    truths = read(dev_truth)
    values = {source: {method: [] for method in METHODS} for source in SOURCE_PATHS}
    for row, truth in zip(development, truths):
        assert row["id"] == truth["id"]
        col = assigned_column(truth)
        for method, scored in row["arms"]["natural"].items():
            values[row["source"]][method].append(scored["assignment_means"][col])
    cutoffs = {source: {method: sorted(scores)[5] if len(scores) == QUOTA else None
                        for method, scores in methods.items()}
               for source, methods in values.items()}
    decisions = []
    for row in read(phase_path("validation", "scores")):
        arms = {}
        for arm in ARMS:
            data = row["arms"][arm]
            arms[arm] = None if data is None else {}
            if data is None:
                continue
            for method, scored in data.items():
                cutoff = cutoffs[row["source"]][method]
                accepts = [value >= cutoff - EPS for value in scored["assignment_means"]] if cutoff is not None else None
                arms[arm][method] = {
                    "row_picks": scored["row_picks"], "assignments": scored["assignments"],
                    "max_accept": any(accepts) if accepts is not None else None, "accepts": accepts,
                }
        decisions.append({"id": row["id"], "source": row["source"], "arms": arms})
    path = phase_path("validation", "decisions")
    write(path, decisions)
    write(OUT / "decision_seal.json", {
        "utc": utc(),
        "score_seal": pins([OUT / "score_seal.json"]),
        "bulk": pins([path]),
        "cutoffs": cutoffs,
        "cutoff_development_pair_counts": {source: len(methods["word"])
                                           for source, methods in values.items()},
        "wall_seconds": time.perf_counter() - start,
        "regenerate": "python3 -B scripts/work/W421/score.py lock",
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("score", "lock"))
    command = parser.parse_args().stage
    {"score": score, "lock": lock}[command]()
