"""Recheck the context ladder, including exact counts and transport bounds."""

import math
import random
from collections import Counter

from decoys import GENERATED, LENGTHS, RESULTS, write_json
from verify_main import PositionalModel, counts, digest, load, parse, replay_window
from verify_optimized import BoundReplay


def fraction_free(matrix):
    rows = [row.copy() for row in matrix]
    if not rows:
        return 1
    scale = 1
    for k in range(len(rows) - 1):
        pivot = rows[k][k]
        assert pivot > 0
        for i in range(k + 1, len(rows)):
            for j in range(k + 1, len(rows)):
                value = rows[i][j] * pivot - rows[i][k] * rows[k][j]
                rows[i][j], remainder = divmod(value, scale)
                assert remainder == 0
            rows[i][k] = 0
        scale = pivot
    return rows[-1][-1]


def contraction_count(grams, root):
    rows = {gram[:-1]: Counter() for gram in grams if gram[:-1] != root}
    for gram, n in grams.items():
        left, right = gram[:-1], gram[1:]
        if left != right and left != root:
            rows[left][right] += n
    factor = 1
    while True:
        leaf = next((node for node, edges in rows.items() if len(edges) == 1), None)
        if leaf is None:
            break
        (successor, weight), = rows.pop(leaf).items()
        factor *= weight
        for node, edges in rows.items():
            amount = edges.pop(leaf, 0)
            if amount and node != successor:
                edges[successor] += amount
    nodes = sorted(rows)
    matrix = [[sum(rows[a].values()) if a == b else -rows[a][b] for b in nodes] for a in nodes]
    trees = factor * fraction_free(matrix)
    outgoing = Counter()
    for gram, n in grams.items():
        outgoing[gram[:-1]] += n
    labelled = trees * math.factorial(outgoing.pop(root, 0))
    for amount in outgoing.values():
        labelled *= math.factorial(amount - 1)
    size, remainder = divmod(labelled, math.prod(math.factorial(n) for n in grams.values()))
    assert size > 0 and not remainder
    return size


def uncontracted_count(grams, root):
    vertices = sorted(({gram[:-1] for gram in grams} | {gram[1:] for gram in grams}) - {root})
    row_index = {vertex: i for i, vertex in enumerate(vertices)}
    matrix = [[0 for _ in vertices] for _ in vertices]
    for gram, n in grams.items():
        source, dest = gram[:-1], gram[1:]
        if source == root:
            continue
        i = row_index[source]
        matrix[i][i] += n
        if dest != root:
            matrix[i][row_index[dest]] -= n
    return fraction_free(matrix)


def verify_transport(grams, start, end, model, witness):
    states = sorted({gram[:-1] for gram in grams} | {gram[1:] for gram in grams}, reverse=True)
    char_of = {state: chr(0x1000 + k) for k, state in enumerate(states)}
    label_of = {symbol: state for state, symbol in char_of.items()}
    meta = {char_of[gram[:-1]] + char_of[gram[1:]]: n for gram, n in grams.items()}

    def weight(gram):
        word = label_of[gram[0]] + label_of[gram[1]][-1] + label_of[gram[2]][-1]
        return round(1e9 * math.log((model.joint[word] + 1) / (model.prefix[word[:-1]] + 30)))

    replay = BoundReplay(meta, char_of[start], char_of[end], weight)
    root = replay.relax(frozenset(), frozenset())
    assert root[0] == witness["root_bound"]
    return replay.certify(witness["upper"], root)


def main():
    paired = load(RESULTS / "paired.json")
    bank = load(RESULTS / "uniform_banks.json")
    opt = load(RESULTS / "optimized.json")
    receipt = load(RESULTS / "contexts.json")
    for name in ("input", "evaluator", "seal"):
        assert digest(GENERATED / f"contexts.{name}.json") == receipt["hashes"][name]
    inputs = load(GENERATED / "contexts.input.json")
    answers = load(GENERATED / "contexts.evaluator.json")
    solved = load(GENERATED / "contexts.seal.json")
    results = {}
    for lang, local in answers.items():
        runes, _ = parse(lang)
        assert runes[:25] == inputs["books"][lang]["train"]
        models = {n: PositionalModel(runes[:25], n) for n in range(3, 9)}
        occupied = [set() for _ in runes[25:]]
        earlier = paired["books"][lang]["rows"] + bank["batches"][lang]["packets"] + opt["books"][lang]["packets"]
        for row in earlier:
            for rune, start, width in row["offsets"]:
                occupied[rune].update(range(start, start + width))
        rng = random.Random(local["seed"])
        audit = Counter()
        max_error = 0.0
        for i, (row, packet, expected) in enumerate(zip(
            local["packets"], solved["books"][lang], receipt["books"][lang]["packets"]
        )):
            sources = row["original"]
            for width, offset, source in zip(LENGTHS, row["offsets"], sources):
                rune, start, size = replay_window(runes[25:], occupied, width, rng)
                assert offset == [rune, start, size] and source == runes[rune + 25][start : start + size]
            true_scores = {n: math.fsum(model.score(body) for body in sources) for n, model in models.items()}
            for matched, witnesses in packet.items():
                order = int(matched)
                changes = []
                witness_scores = {n: [] for n in range(order + 1, 9)}
                for j, (source, witness) in enumerate(zip(sources, witnesses)):
                    alternative = witness["text"]
                    grams = counts(source, order)
                    start, end = source[:order - 1], source[1 - order:]
                    assert start == alternative[:order - 1] and end == alternative[1 - order:]
                    assert len(source) == len(alternative) and grams == counts(alternative, order)
                    assert all(counts(source, k) == counts(alternative, k) for k in range(1, order))
                    changes.append(sum(a != b for a, b in zip(source, alternative)))
                    independently_counted = contraction_count(grams, end)
                    assert int(witness["type_size"]) == independently_counted
                    if i in (0, 15) and j == 0:
                        from context_types import reduced_laplacian, sparse_determinant
                        assert uncontracted_count(grams, end) == sparse_determinant(reduced_laplacian(grams, end))
                        audit["uncontracted_determinants"] += 1
                    upper_verified, steps = verify_transport(grams, start, end, models[order + 1], witness)
                    assert upper_verified
                    audit["independently_certified_bounds"] += 1
                    audit["integer_optima"] += witness["lower"] == witness["upper"]
                    audit["transport_nodes"] += steps
                    for n in witness_scores:
                        witness_scores[n].append(models[n].score(alternative))
                    rounding = (len(source) - order) / 2e9
                    assert abs(witness_scores[order + 1][-1] - witness["lower"] / 1e9) <= rounding + 1e-10
                sub = expected["orders"][matched]
                for n, scores in witness_scores.items():
                    margin = math.fsum(scores) - true_scores[n]
                    error = abs(margin - sub["optimized_margins"][str(n)])
                    max_error = max(max_error, error)
                    audit["packet_score_cells"] += 1
                assert changes == sub["changes_by_body"]
        assert max_error < 1e-10
        results[lang] = dict(audit, largest_margin_error_nats=max_error)
    write_json(RESULTS / "contexts_replay.json", results)


if __name__ == "__main__":
    main()
