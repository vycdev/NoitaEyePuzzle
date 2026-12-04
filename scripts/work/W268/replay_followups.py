"""Literal independent replays for the fresh cohorts and permutation moments."""

import argparse
import math
import random
import time
from collections import Counter
from functools import lru_cache
from itertools import permutations
from statistics import mean, pvariance

from experiment import RESULTS, read_json, utc, write_json
from inventory import boundary_moments
from replay import (FILES, RecountedModel, book_parts, cost, gradient_error, independent_decoy,
                    independent_shuffle, minmax_minimum, replay_window_coordinates, vectors)


ARMS = ("ordinary", "search_max", "block")
AUDIT_CASES = (0, 11, 23)


def words_bank(words, stage, source, split, i):
    stem = f"20261204268:{stage}:{source}:{split}:{i}"
    internal = words[1:-1]
    blocks = [internal[k:k + 8] for k in range(0, len(internal), 8)]
    picks = independent_shuffle(list(range(len(blocks))), random.Random(f"{stem}:block"))
    block = [words[0], *(word for pick in picks for word in blocks[pick]), words[-1]]
    shuffles = [
        [words[0], *independent_shuffle(internal[:], random.Random(f"{stem}:word:{j}")), words[-1]]
        for j in range(32)
    ]
    return shuffles, block


def add_spaces(words, original):
    return " ".join(([""] if original.startswith(" ") else []) + words + ([""] if original.endswith(" ") else []))


def direct_join_sum(words, weight):
    return math.fsum(map(weight, words, words[1:]))


def direct_expectation(words, weight):
    inside = words[1:-1]
    if not inside:
        return direct_join_sum(words, weight)
    edges = [weight(a, b) for j, a in enumerate(inside) for k, b in enumerate(inside) if k != j]
    ends = [weight(words[0], word) + weight(word, words[-1]) for word in inside]
    return (math.fsum(edges) + math.fsum(ends)) / len(inside)


def sample_moments(words, weight, stage, source, i, expected, variance):
    stream = random.Random(f"20261204268:{stage}:{source}:{i}:moment_replay")
    positions = list(range(1, len(words) - 1))
    values = []
    for _ in range(4096):
        shuffled = independent_shuffle(positions[:], stream)
        indices = [0, *shuffled, len(words) - 1]
        values.append(math.fsum(weight(words[a], words[b]) for a, b in zip(indices, indices[1:])))
    if variance == 0:
        assert max(abs(value - expected) for value in values) < 1e-10
        return 0.0, 0.0
    error_mean = abs(mean(values) - expected) / math.sqrt(variance)
    error_variance = abs(pvariance(values) / variance - 1)
    assert error_mean <= 0.08 and error_variance <= 0.12
    return error_mean, error_variance


def toy_moments():
    stream = random.Random("20261204268:moments:finite")
    pool = ("AA", "B", "CCA", "AC", "AB", "CAB")
    max_mean = max_var = 0.0
    cases = 0
    for n in range(2, 10):
        for _ in range(12):
            words = [stream.choice(pool) for _ in range(n)]
            for context in (1, 2):
                weights = {(a[-context:], b[:context]): stream.uniform(-15, 5) for a in pool for b in pool}
                a, b = boundary_moments(words, weights, context)
                scores = [math.fsum(weights[w[-context:], v[:context]] for w, v in zip(order, order[1:]))
                          for order in ([words[0], *inner, words[-1]] for inner in permutations(words[1:-1]))]
                max_mean = max(max_mean, abs(mean(scores) - a))
                max_var = max(max_var, abs(pvariance(scores) - b))
                cases += 1
    assert max(max_mean, max_var) <= 2e-10
    return dict(cases=cases, max_mean_error=max_mean, max_variance_error=max_var)


def transfer_views(source, primary, arm, cell, targets, negatives):
    actual = cell["views"]
    error = 0.0
    for method, row in actual.items():
        fit = row["fit"]
        local = primary["summary"][source][arm]["fit"]
        if method in {"identity", "standardized", "logistic"}:
            assert fit == local
        elif method in {"cross", "shifted"}:
            other, = {"epic_fi", "tales_fi"} - {source}
            expected = primary["summary"][other][arm]["fit"]
            shift = 0.0
            if method == "shifted":
                shift = mean(row["clean"] for row in primary["scores"][source]["cal"]) - mean(
                    row["clean"] for row in primary["scores"][other]["cal"])
            assert all(fit[k] == expected[k] for k in ("slope", "intercept", "scale"))
            assert abs(fit["center"] - expected["center"] - shift) <= 1e-13
        else:
            pairs = primary["scores"]["epic_fi"]["cal"] + primary["scores"]["tales_fi"]["cal"]
            assert gradient_error(*vectors(pairs, arm), fit) <= 1e-12
        if method == "identity":
            a, b = 0.0, 1.0
        elif method == "standardized":
            a, b = 0.0, 1 / fit["scale"]
        else:
            a, b = fit["intercept"], fit["slope"] / fit["scale"]
        target = [a + b * (x - fit["center"]) for x in targets]
        decoy = [a + b * (x - fit["center"]) for x in negatives]
        assert row["target_positive"] == sum(value >= 0 for value in target)
        assert row["decoy_positive"] == sum(value >= 0 for value in decoy)
        error = max(error, abs(cost(target, decoy) - row["cllr"]))
    actual_min = minmax_minimum(targets, negatives)
    return max(error, abs(actual_min - cell["discrimination"]["minimum"]))


def transfer_audit(primary, transfer, books, models):
    score_error = cost_error = 0.0
    for source, parts in books.items():
        receipt = transfer["scores"][source]["eval"]
        model = models[source]
        exclude = primary["scores"][source]["eval"]
        coordinates = replay_window_coordinates(parts["eval"], source, "eval", len(receipt), exclude, "transfer")
        items = []
        for i, ((position, text), row) in enumerate(zip(coordinates, receipt)):
            assert position == row["position"]
            clean = model.score(text)
            score_error = max(score_error, abs(clean - row["clean"]))
            decoys = {}
            for arm in ("word", "char"):
                shuffled = independent_decoy(text, arm, source, "eval", i, "transfer")
                decoys[arm] = model.score(shuffled)
                score_error = max(score_error, abs(decoys[arm] - row["decoys"][arm]))
                assert sum(a != b for a, b in zip(text, shuffled)) == row["edits"][arm]
            items.append(dict(clean=clean, decoys=decoys))
        for arm in ("word", "char"):
            err = transfer_views(source, primary, arm, transfer["summary"][source][arm], *vectors(items, arm))
            cost_error = max(cost_error, err)
    assert max(score_error, cost_error) <= 2e-12
    return dict(scores=216, max_score_error=score_error, max_cost_error=cost_error)


def stage_rows(stage, receipt, earlier, books):
    for source, book in books.items():
        for split in ("cal", "eval"):
            excluded = [row for old in earlier for row in old["scores"][source][split]]
            expected = receipt["scores"][source][split]
            sampled = replay_window_coordinates(book[split], source, split, len(expected), excluded, stage)
            for i, ((position, text), row) in enumerate(zip(sampled, expected)):
                assert row["position"] == position
                yield source, split, i, text, row


def make_weights(books, models, long_terms):
    output = {}
    for source in ("epic_en", "epic_fi"):
        lang = "EN" if source == "epic_en" else "FI"
        totals = Counter()
        heads = Counter()
        for _, _, text in books[source]["train"]:
            tokens = text.split()
            for i in range(len(tokens) - 1):
                a, b = tokens[i][-2:], tokens[i + 1][:2]
                totals[a, b] += 1
                heads[a] += 1
        assert sum(totals.values()) == sum(heads.values()) == long_terms[lang]

        def trigram(a, b, model=models[source]):
            return model.logp(a[-1] + " " + b[0])

        @lru_cache(maxsize=None)
        def longer_flanks(a, b, counts=totals, left=heads):
            return math.log(counts[a, b] + 1) - math.log(left[a] + 870)

        def longer(a, b, flanks=longer_flanks):
            return flanks(a[-2:], b[:2])

        output[source] = (trigram, longer)
    output["tales_fi"] = output["epic_fi"]
    return output


def audit_inventory(row, text, bank, block, model, weight):
    natural = model.score(text)
    raw_bank = [model.score(add_spaces(words, text)) for words in bank]
    tests = [abs(natural - row["clean"]["raw"])] + [abs(a - b) for a, b in zip(raw_bank, row["bank_scores"])]
    top = max(range(len(raw_bank)), key=raw_bank.__getitem__)
    assert top == row["max_index"]
    words = text.split()
    expect = direct_expectation(words, weight)
    tests.append(abs(expect - row["boundary_expected"]))
    sigma = math.sqrt(row["boundary_variance"])
    assert sigma > 0

    def normalized(token_list, raw, expected):
        diff = direct_join_sum(token_list, weight) - expect
        return max(abs(diff / 1025 - expected["centered"]), abs(diff / sigma - expected["z"]), abs(raw - expected["raw"]))

    tests.append(normalized(words, natural, row["clean"]))
    for arm, tokens, raw in zip(ARMS, (bank[0], bank[top], block), (raw_bank[0], raw_bank[top], model.score(add_spaces(block, text)))):
        tests.append(normalized(tokens, raw, row["decoys"][arm]["scores"]))
        assert row["decoys"][arm]["edits"] == sum(a != b for a, b in zip(text, add_spaces(tokens, text)))
    return max(tests), add_spaces(bank[top], text)


def audit_boundary(row, text, bank, block, weights):
    words = text.split()
    error, same_maximum = 0.0, True
    for method, weight in zip(("trigram", "two_sided"), weights):
        data = row[method]
        expect = direct_expectation(words, weight)
        sigma = math.sqrt(data["variance"])
        assert sigma > 0
        sums = [direct_join_sum(shuffled, weight) for shuffled in bank]
        top = max(range(len(sums)), key=sums.__getitem__)
        same_maximum = same_maximum and top == data["max_index"]
        assert abs(sums[top] - sums[data["max_index"]]) <= 1e-12
        error = max(error, abs(expect - data["expectation"]))
        observed = [direct_join_sum(words, weight), sums[0], sums[top], direct_join_sum(block, weight), *sums]
        recorded = [data["clean"], *(data[arm] for arm in ARMS), *data["bank"]]
        error = max(error, *(abs((value - expect) / sigma - stored) for value, stored in zip(observed, recorded)))
    return error, same_maximum


def score_metrics(receipt, by_cell, mode):
    max_min = max_fitted = max_gradient = 0.0
    for (source, arm, form), (dev_t, dev_d, eval_t, eval_d) in by_cell.items():
        stats = receipt["summary"][source][arm][form]
        model = stats["fit"]
        minimum = minmax_minimum(eval_t, eval_d)
        max_min = max(max_min, abs(minimum - stats["minimum"]))
        max_gradient = max(max_gradient, gradient_error(dev_t, dev_d, model))
        logits = [[model["intercept"] + model["slope"] * (x - model["center"]) / model["scale"] for x in v]
                  for v in (eval_t, eval_d)]
        max_fitted = max(max_fitted, abs(cost(*logits) - stats["logistic"]["cllr"]))
        assert sum(a > b for a, b in zip(eval_t, eval_d)) == stats["wins"], (mode, source, arm, form)
    assert max(max_min, max_gradient, max_fitted) <= 2e-12
    return dict(max_min_cllr_error=max_min, max_fit_gradient=max_gradient, max_cllr_error=max_fitted)


def stage_audit(stage, receipt, earlier, books, models, weights):
    moments = []
    examples = {}
    best_error = 0.0
    changed_index = 0
    measures = {}
    forms = ("raw", "centered", "z") if stage == "inventory" else ("trigram", "two_sided")
    for source, split, i, text, row in stage_rows(stage, receipt, earlier, books):
        bank, block = words_bank(text.split(), stage, source, split, i)
        if stage == "inventory":
            error, maximizer = audit_inventory(row, text, bank, block, models[source], weights[source][0])
            if split == "eval":
                gap = row["clean"]["raw"] - row["decoys"]["search_max"]["scores"]["raw"]
                if source not in examples or gap < examples[source][0]:
                    examples[source] = (gap, text, maximizer, i)
        else:
            error, same_index = audit_boundary(row, text, bank, block, weights[source])
            changed_index += not same_index
        best_error = max(best_error, error)
        if split == "eval" and i in AUDIT_CASES:
            for context in range(1, 2 if stage == "inventory" else 3):
                moments_row = row if stage == "inventory" else row[forms[context - 1]]
                key = "boundary_" if stage == "inventory" else ""
                expect_key = "expected" if stage == "inventory" else "expectation"
                moments.append(sample_moments(text.split(), weights[source][context - 1], stage, source, i,
                                              moments_row[key + expect_key], moments_row[key + "variance"]))
        for arm in ARMS:
            for form in forms:
                t, d = (row["clean"][form], row["decoys"][arm]["scores"][form]) if stage == "inventory" else (
                    row[form]["clean"], row[form][arm])
                cell = measures.setdefault((source, arm, form), ([], [], [], []))
                place = 0 if split == "cal" else 2
                cell[place].append(t)
                cell[place + 1].append(d)
    assert best_error <= 2e-10
    return dict(**score_metrics(receipt, measures, stage), windows=144, candidate_strings=4896,
                max_score_or_moment_error=best_error, maximum_index_equivalent_changes=changed_index,
                sampled_moments=len(moments), sample_per_moment=4096,
                max_monte_carlo_mean_error_in_sd=max(row[0] for row in moments),
                max_monte_carlo_relative_variance_error=max(row[1] for row in moments)), examples


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--examples", action="store_true", help="Print the weakest natural/max-null pairs")
    args = parser.parse_args()
    started = utc()
    timer = time.perf_counter()
    primary, transfer, inventory, boundary = [read_json(RESULTS / f"{name}.json")
                                              for name in ("primary", "transfer", "inventory", "boundary")]
    books = {source: book_parts(source, primary["sources"][source]) for source in FILES}
    models = {source: RecountedModel([text for _, _, text in books[source]["train"]])
              for source in ("epic_en", "epic_fi")}
    for model in models.values():
        model.logp = lru_cache(maxsize=30**3)(model.logp)
    models["tales_fi"] = models["epic_fi"]
    weights = make_weights(books, models, boundary["train_joins"])

    transfer_result = transfer_audit(primary, transfer, books, models)
    inventory_result, examples = stage_audit("inventory", inventory, [primary, transfer], books, models, weights)
    boundary_result, _ = stage_audit("boundary", boundary, [primary, transfer, inventory], books, models, weights)
    toy = toy_moments()
    if args.examples:
        for source, (gap, text, decoy, i) in examples.items():
            print(f"{source} evaluation index {i}, lowest raw clean-minus-max gap {gap:.8f}")
            print(f"Source\n{text}\n\nSelected word permutation\n{decoy}\n")
    result = dict(start=started, end=utc(), wall_seconds=time.perf_counter() - timer,
                  transfer=transfer_result, inventory=inventory_result, boundary=boundary_result, toy=toy)
    write_json(RESULTS / "replay_followups.json", result)
    print(result)


if __name__ == "__main__":
    main()
