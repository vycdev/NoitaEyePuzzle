"""Remove the expected boundary score for a candidate's own word inventory."""

import math
import time
from collections import Counter
from statistics import mean

from experiment import (BOOKS, N_BOOT, N_WINDOWS, RESULTS, WIDTH, draw_windows,
                        edit_count, load_books, permute, read_json, rng, score_text,
                        train_models, utc, write_json)
from metrics import comparison, fit, minimum_cllr, quantiles


ARMS = ("ordinary", "search_max", "block")
FORMS = ("raw", "centered", "z")
N_BANK = 32


def boundary_total(words, weight, context=1):
    return math.fsum(weight[a[-context:], b[:context]] for a, b in zip(words, words[1:]))


def boundary_moments(words, weight, context=1):
    """Mean and variance of the total under uniform internal permutations."""
    n = len(words)
    m = n - 2
    if m <= 1:
        return boundary_total(words, weight, context), 0.0
    first = [word[:context] for word in words]
    last = [word[-context:] for word in words]
    edges = [
        (i, j, weight[last[i], first[j]])
        for i in range(n - 1) for j in range(1, n)
        if i != j and (i != 0 or j != n - 1)
    ]
    edge_mean = math.fsum(w for _, _, w in edges) / len(edges)
    centered = {(i, j): w - edge_mean for i, j, w in edges}
    tail_sums = [0.0] * n
    head_sums = [0.0] * n
    for (i, j), w in centered.items():
        tail_sums[i] += w
        head_sums[j] += w
    sum_squares = math.fsum(w * w for w in centered.values())
    total = math.fsum(centered.values())
    pair_products = (total * total - sum_squares) / 2
    shared_tail = (math.fsum(w * w for w in tail_sums) - sum_squares) / 2
    shared_head = (math.fsum(w * w for w in head_sums) - sum_squares) / 2
    two_cycle = math.fsum(centered[i, j] * centered[j, i] for j in range(2, n - 1) for i in range(1, j))
    closed_end = math.fsum(centered[0, i] * centered[i, n - 1] for i in range(1, n - 1))
    compatible_pairs = pair_products - shared_tail - shared_head - two_cycle - closed_end
    second_moment = sum_squares / m + 2 * compatible_pairs / (m * (m - 1))
    var = second_moment - (total / m) ** 2
    assert var >= -1e-12
    return (m + 1) * edge_mean, max(0.0, var)


def permute_blocks(text, stream):
    words = text.split()
    interior = words[1:-1]
    blocks = [interior[i:i + 8] for i in range(0, len(interior), 8)]
    stream.shuffle(blocks)
    text_out = " ".join([words[0], *(word for block in blocks for word in block), words[-1]])
    return (" " if text.startswith(" ") else "") + text_out + (" " if text.endswith(" ") else "")


def boundary_weights(model):
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
    return {(a, b): model.log((a, " ", b)) for a in alphabet for b in alphabet}


def score_window(source, split, index, position, text, model, weight):
    words = text.split()
    expectation, variance = boundary_moments(words, weight)
    scale = math.sqrt(variance)
    raw = score_text(model, text)
    base = boundary_total(words, weight)
    histogram = Counter(words)

    def normalized_scores(score, boundary):
        departure = boundary - expectation
        return dict(raw=score, centered=departure / (WIDTH - 2), z=departure / scale if scale else 0.0)

    bank = [permute(text, "word", rng("inventory", source, split, index, "word", j)) for j in range(N_BANK)]
    bank_scores = [score_text(model, shuffled) for shuffled in bank]
    first_max = max(range(N_BANK), key=bank_scores.__getitem__)
    block = permute_blocks(text, rng("inventory", source, split, index, "block"))
    controls = dict(ordinary=(bank[0], bank_scores[0]), search_max=(bank[first_max], bank_scores[first_max]),
                    block=(block, score_text(model, block)))
    out = {}
    best_error = 0.0
    for shuffled, score in [*zip(bank, bank_scores), controls["block"]]:
        tokens = shuffled.split()
        assert Counter(tokens) == histogram and (tokens[0], tokens[-1]) == (words[0], words[-1])
        assert shuffled.startswith(" ") == text.startswith(" ") and shuffled.endswith(" ") == text.endswith(" ")
        boundary = boundary_total(tokens, weight)
        error = abs((base - boundary) / (WIDTH - 2) - (raw - score))
        best_error = max(best_error, error)
    assert best_error < 1e-12
    for name, (shuffled, score) in controls.items():
        out[name] = dict(scores=normalized_scores(score, boundary_total(shuffled.split(), weight)),
                         edits=edit_count(text, shuffled))
    return dict(position=position, clean=normalized_scores(raw, base), decoys=out,
                boundary_expected=expectation, boundary_variance=variance, internal_tokens=len(words) - 2,
                max_index=first_max, bank_scores=bank_scores, max_gap_error=best_error)


def vectors(records, arm, form):
    return [row["clean"][form] for row in records], [row["decoys"][arm]["scores"][form] for row in records]


def score_inventory(primary, transfer):
    sources = load_books()
    models = train_models(sources)
    weights = {lang: boundary_weights(model) for lang, model in models.items()}
    used = {source: {split: primary["scores"][source][split] + transfer["scores"][source][split]
                     for split in ("cal", "eval")} for source in BOOKS}
    windows = draw_windows(sources, "inventory", used=used)
    scores = {}
    for source, splits in windows.items():
        language = BOOKS[source]
        scores[source] = {
            split: [score_window(source, split, i, position, text, models[language], weights[language])
                    for i, position, text in rows] for split, rows in splits.items()
        }
    return scores


def summarize(scores):
    result = {}
    for source, records in scores.items():
        result[source] = {}
        for arm in ARMS:
            forms = {}
            for form in FORMS:
                target, decoy = vectors(records["eval"], arm, form)
                dev = vectors(records["cal"], arm, form)
                model = fit(*dev)
                stats = comparison(target, decoy, model)
                forms[form] = dict(fit=model, **stats)
            result[source][arm] = forms
    return result


def bootstrap(scores, summaries):
    stream = rng("inventory", "bootstrap")
    samples = {(source, arm, form): [] for source in BOOKS for arm in ARMS for form in FORMS[1:]}
    shifts = {form: [] for form in FORMS}
    cells = {source: {(arm, form): vectors(scores[source]["eval"], arm, form) for arm in ARMS for form in FORMS}
             for source in BOOKS}
    for _ in range(N_BOOT):
        means = {}
        for source in BOOKS:
            indices = [stream.randrange(N_WINDOWS) for _ in range(N_WINDOWS)]
            means[source] = {form: math.fsum(cells[source]["ordinary", form][0][i] for i in indices) / N_WINDOWS
                             for form in FORMS}
            for arm in ARMS:
                mins = {}
                for form in FORMS:
                    t, d = cells[source][arm, form]
                    mins[form] = minimum_cllr([t[i] for i in indices], [d[i] for i in indices])
                for form in FORMS[1:]:
                    samples[source, arm, form].append(mins["raw"] - mins[form])
        for form in FORMS:
            shifts[form].append(means["epic_fi"][form] - means["tales_fi"][form])

    out = {source: {arm: {} for arm in ARMS} for source in BOOKS}
    for (source, arm, form), draws in samples.items():
        forms = summaries[source][arm]
        point = forms["raw"]["minimum"] - forms[form]["minimum"]
        low, high, lower_adjusted = quantiles(draws, (0.025, 0.975, 0.05 / len(samples)))
        out[source][arm][form] = dict(point=point, interval95=[low, high], adjusted_lower=lower_adjusted,
                                     hit=min(point, lower_adjusted) >= 0.1)
    spread = {}
    for form in FORMS:
        m1, m2 = (mean(cells[source]["ordinary", form][0]) for source in ("epic_fi", "tales_fi"))
        spread[form] = dict(epic=m1, tales=m2, difference=m1 - m2, interval95=quantiles(shifts[form], (0.025, .975)))
    return out, spread


def main():
    start = utc()
    timer = time.perf_counter()
    primary = read_json(RESULTS / "primary.json")
    transfer = read_json(RESULTS / "transfer.json")
    scores = score_inventory(primary, transfer)
    summaries = summarize(scores)
    effects, shifts = bootstrap(scores, summaries)
    repeated = {arm: {form: all(effects[s][arm][form]["hit"] for s in ("epic_fi", "tales_fi"))
                      for form in FORMS[1:]} for arm in ARMS}
    result = dict(start=start, end=utc(), wall_seconds=time.perf_counter() - timer,
                  scores=scores, summary=summaries, effects=effects, shifts=shifts, repeated_finnish=repeated)
    write_json(RESULTS / "inventory.json", result)
    print(repeated)


if __name__ == "__main__":
    main()
