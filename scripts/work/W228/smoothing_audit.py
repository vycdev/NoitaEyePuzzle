"""Check the smoothing ablation with dense independent neighbor profiles."""

from collections import Counter, defaultdict
from fractions import Fraction
from math import comb
from pathlib import Path
import json
import time

from dose_audit import audit_residue, fit_counts
from replay import (
    BULK, RESULTS, ROOT, audit_anchors, audit_encryption, context_vectors, corpus,
    read, replay_accuracy, replay_clusters, replay_period, sha, utc,
)


def margins(views):
    return [
        [(tuple(sorted((glyph, sum(row)) for glyph, row in phase.items())),
          tuple(map(sum, zip(*phase.values())))) for phase in direction]
        for direction in views
    ]


def alternate_views(rows, mode):
    counts = {glyph: sum(row) for glyph, row in rows.items()}
    if not counts:
        return {}
    if mode == "fixed":
        average = sum((Fraction(n, 83 + n) for n in counts.values()), Fraction()) / len(counts)
        return {
            g: [float((1 - average) / 83 + average * Fraction(x, counts[g])) for x in row]
            for g, row in rows.items()
        }
    pooled = tuple(map(sum, zip(*rows.values())))
    denom = sum(pooled)
    return {
        label: [float((1 + Fraction(tally * n, denom)) / (83 + n)) for tally in pooled]
        for label, n in counts.items()
    }


def audit_partition(packet, model, fit, vectors):
    period = packet["period"]
    if model == "add_one":
        assert replay_period(packet, period) == fit
        return
    for phase in range(period):
        params = fit["phases"][phase]
        medoids = []
        roles = []
        for view in vectors:
            rows = alternate_views(view[phase], model)
            labels, centers = replay_clusters(rows, plus_one=False)
            roles.append(labels)
            medoids.append(centers)
        assert medoids == params["medoids"], (phase, model, medoids, params["medoids"])
        left, right = roles
        common = set(left) & set(right)
        match = sum(left[k] == right[k] for k in common)
        flip = int(match < len(common) - match)
        assert flip == params["align"]
        anchor = packet["anchors"][str(period)][phase]
        sign = int(anchor is not None and left[anchor] == 0)
        assert dict(params["incoming"]) == {g: role ^ sign for g, role in left.items()}
        assert dict(params["outgoing"]) == {g: role ^ sign ^ flip for g, role in right.items()}


def independently_overlap(raw, frequency):
    archive = []
    for fitted, ref in zip(raw["phases"], frequency["phases"]):
        for label in ("incoming", "outgoing"):
            estimates, reference = dict(fitted[label]), dict(ref[label])
            classes = [
                [g for g in fitted["eligible"] if reference[g] == role]
                for role in (0, 1)
            ]
            if not all(classes):
                continue
            correct = sum(
                Fraction(sum(estimates[g] == role for g in labels), len(labels))
                for role, labels in enumerate(classes)
            ) / 2
            archive.append(str(Fraction(1, 2) + abs(correct - Fraction(1, 2))))
    return archive


def run():
    began, clock = utc(), time.perf_counter()
    seal = read(RESULTS / "SMOOTHING_SEAL.json")
    grade = read(RESULTS / "SMOOTHING.json")
    hashes = {**seal["generation"], "predictions": seal["predictions"]}
    data = {}
    for part in ("inputs", "answers", "predictions"):
        path = BULK / f"smoothing_{part}.json"
        assert sha(path) == hashes[part]
        data[part] = read(path)
    for name, digest in seal["prediction_scripts"].items():
        assert sha(Path(__file__).parent / name) == digest
    names = read(BULK / "development_generation.json")["runes"] + read(BULK / "blind_generation.json")["runes"]
    corpus_by_lang = {
        label: corpus(ROOT / f"data/reference_texts/kalevala_{language}_pg{number}.txt", label, names)
        for label, language, number in (("EN", "english", 5186), ("FI", "finnish", 7000))
    }
    counters = Counter()
    matched = defaultdict(dict)
    for key, packet in data["inputs"].items():
        truth = data["answers"][key]
        prediction = data["predictions"][key]
        measured = grade["cases"][key]
        if packet is None:
            assert prediction is None and measured["issue"] == truth["issue"]
            counters["capped"] += 1
            continue
        period, lang, number, arm = (truth[item] for item in ("period", "language", "trio", "arm"))
        vectors = [context_vectors(packet["bodies"][:48], period, False),
                   context_vectors(packet["bodies"][48:96], period, True)]
        audit_anchors(packet, {**truth, "source": truth["retained_source"]})
        counters["cipher_letters"] += audit_encryption(
            packet, {**truth, "source": truth["source"][:99], "bodies": truth["bodies"][:99]},
            corpus_by_lang[lang],
        )
        for model, fit in prediction.items():
            fit_counts(packet, period, fit)
            result = replay_accuracy(packet, {**truth, "source": truth["retained_source"]}, fit)
            assert measured["profiles"][model]["score"] == fit["score"]
            assert measured["profiles"][model]["ba"] == (result["mean"] if result else None)
            counters["grade_replays"] += 1
            if number <= 2:
                audit_partition(packet, model, fit, vectors)
                counters["dense_partition_replays"] += 1
        assert measured["frequency_overlap"] == independently_overlap(prediction["add_one"], prediction["frequency"])
        matched[lang, period, number][arm] = (packet, truth, prediction, margins(vectors))
    deltas = defaultdict(dict)
    for (lang, period, number), group in matched.items():
        i_packet, intact, i_fit, i_margins = group["phase"]
        s_packet, scrambled, s_fit, s_margins = group["residue"]
        assert i_margins == s_margins and i_fit["frequency"] == s_fit["frequency"]
        audit_residue({"16": i_packet}, {"16": s_packet}, intact, scrambled, {"charts": scrambled["history_charts"]})
        deltas[lang][period, number] = {
            model: Fraction(s_fit[model]["score"]) - Fraction(i_fit[model]["score"])
            for model in i_fit
        }
        counters["frequency_identity_pairs"] += 1
    for lang, report in grade["paired"].items():
        for row in report["all_differences"]:
            result = deltas[lang][row["period"], row["trio"]]
            assert all(result[model] == Fraction(row[model]) for model in result)
    signs = {
        "reverse": [row["add_one"] for row in deltas["EN"].values()],
        "attenuation": [row["add_one"] - row["fixed"] for row in deltas["EN"].values()],
    }
    tails = {}
    for hypothesis, compared in signs.items():
        counts = [sum(x > 0 for x in compared), sum(x < 0 for x in compared), compared.count(0)]
        result = grade["tests_english"][hypothesis]
        assert counts == [result["wins"], result["losses"], result["ties"]]
        n = counts[0] + counts[1]
        tails[hypothesis] = sum((Fraction(comb(n, k), 2 ** n) for k in range(counts[0], n + 1)), Fraction())
        assert tails[hypothesis] == Fraction(result["tail"])
    running = Fraction()
    for i, hypothesis in enumerate(sorted(tails, key=tails.get)):
        running = max(running, min(Fraction(1), (2 - i) * tails[hypothesis]))
        assert running == Fraction(grade["tests_english"][hypothesis]["holm"])
    result = {"start_utc": began, "end_utc": utc(), "seconds": time.perf_counter() - clock,
              "counts": dict(counters), "independent_script_sha256": sha(Path(__file__))}
    with (RESULTS / "SMOOTHING_REPLAY.json").open("x") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(result, flush=True)


if __name__ == "__main__":
    run()
