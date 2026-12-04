"""Transfer frozen development calibrations to additional final-third windows."""

import math
import time
from statistics import mean

from experiment import (ARMS, BOOKS, FINS, N_BOOT, N_WINDOWS, RESULTS, draw_windows,
                        edit_count, load_books, permute, read_json, rng, score_text,
                        train_models, utc, vectors, write_json)
from metrics import LOG2, comparison, fit, logits, order_preserved, quantiles, softplus


def view(target, decoy, model, method):
    t, d = logits(target, model, method), logits(decoy, model, method)
    losses = [(softplus(-a) + softplus(b)) / (2 * LOG2) for a, b in zip(t, d)]
    errors = [0.5 * ((a < 0) + (b >= 0)) for a, b in zip(t, d)]
    return dict(cllr=mean(losses), balanced_error=mean(errors),
                target_positive=sum(a >= 0 for a in t), decoy_positive=sum(b >= 0 for b in d),
                ordering=order_preserved(target + decoy, t + d)), losses, errors


def transfer_views(source, arm, target, negative, primary):
    local = primary["summary"][source][arm]["fit"]
    methods = {name: (local, name) for name in ("identity", "standardized", "logistic")}
    if source in FINS:
        other, = set(FINS) - {source}
        cross = primary["summary"][other][arm]["fit"]
        local_dev, other_dev = (vectors(primary["scores"][s]["cal"], arm) for s in (source, other))
        shifted = dict(cross, center=cross["center"] + mean(local_dev[0]) - mean(other_dev[0]))
        pooled = fit(*(a + b for a, b in zip(local_dev, other_dev)))
        methods.update(cross=(cross, "logistic"), shifted=(shifted, "logistic"), pooled=(pooled, "logistic"))
    data = {method: view(target, negative, model, units) for method, (model, units) in methods.items()}
    stats = {method: dict(fit=methods[method][0], **result) for method, (result, _, _) in data.items()}
    diffs = {"scale": [a - b for a, b in zip(data["standardized"][1], data["logistic"][1])]}
    if source in FINS:
        diffs["transport"] = [a - b for a, b in zip(data["cross"][2], data["logistic"][2])]
    return stats, diffs


def bootstrap(effects):
    boot = {(source, arm, name): [] for (source, arm), vals in effects.items() for name in vals}
    stream = rng("transfer", "bootstrap")
    for _ in range(N_BOOT):
        for source in BOOKS:
            picks = [stream.randrange(N_WINDOWS) for _ in range(N_WINDOWS)]
            for arm in ARMS:
                for name, effect in effects[source, arm].items():
                    boot[source, arm, name].append(math.fsum(effect[i] for i in picks) / N_WINDOWS)
    return boot


def main():
    started = utc()
    timer = time.perf_counter()
    primary = read_json(RESULTS / "primary.json")
    books = load_books()
    models = train_models(books)
    windows = draw_windows(books, "transfer", used=primary["scores"])
    scores = {}
    for source, splits in windows.items():
        model = models[BOOKS[source]]
        scored = []
        for index, position, text in splits["eval"]:
            controls = {arm: permute(text, arm, rng("transfer", source, "eval", index, arm)) for arm in ARMS}
            scored.append(dict(position=position, clean=score_text(model, text),
                               decoys={arm: score_text(model, val) for arm, val in controls.items()},
                               edits={arm: edit_count(text, val) for arm, val in controls.items()}))
        scores[source] = dict(cal=[], eval=scored)

    summary = {source: {} for source in BOOKS}
    effects = {}
    for source, splits in scores.items():
        for arm in ARMS:
            target, decoy = vectors(splits["eval"], arm)
            stats, diffs = transfer_views(source, arm, target, decoy, primary)
            summary[source][arm] = dict(views=stats, discrimination=comparison(target, decoy, stats["logistic"]["fit"]))
            effects[source, arm] = diffs
    experiment = bootstrap(effects)
    for (source, arm), vals in effects.items():
        summary[source][arm]["effects"] = {}
        for name, effects_by_pair in vals.items():
            lower, upper, adjusted = quantiles(experiment[source, arm, name], (0.025, 0.975, 0.005))
            point = mean(effects_by_pair)
            threshold = .1 if name == "scale" else .2
            hit = min(point, adjusted) >= threshold
            if name == "scale":
                hit = hit and summary[source][arm]["views"]["logistic"]["ordering"]
            summary[source][arm]["effects"][name] = dict(point=point, interval95=[lower, upper],
                                                         adjusted_lower=adjusted, hit=hit)
    result = dict(
        start=started, end=utc(), wall_seconds=time.perf_counter() - timer,
        scores=scores, summary=summary,
        repeated_finnish={name: {arm: all(summary[s][arm]["effects"][name]["hit"] for s in FINS)
                                 for arm in ARMS} for name in ("scale", "transport")},
        repeated_english_scale=all(summary["epic_en"][arm]["effects"]["scale"]["hit"] for arm in ARMS),
    )
    write_json(RESULTS / "transfer.json", result)
    print(result["repeated_finnish"], result["repeated_english_scale"])


if __name__ == "__main__":
    main()
