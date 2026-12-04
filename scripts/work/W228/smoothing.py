"""Matched ablation of row-dependent smoothing at the supplied phase."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from math import comb, fsum, log2, sqrt
from pathlib import Path
from statistics import median
import time

import dose
import experiment as base
import roles

MODES = ("add_one", "fixed", "frequency")
ARMS = ("phase", "residue")
BULK = base.BULK
RESULTS = base.RESULTS


def protocol_hash():
    section = base.NOTE.read_text().split("### Follow-up E", 1)[1]
    return base.sha(section.split("\n## Results\n", 1)[0].split("\n### Follow-up", 1)[0].encode())


def stage(part):
    return BULK / f"smoothing_{part}.json"


def generate():
    begin, clock = base.utc(), time.perf_counter()
    base.BODY_CAP = dose.CAP
    rows = []
    for lang, (path, _, _) in base.LANGUAGES.items():
        verse = base.parse_source(lang, path.read_bytes())
        for period in roles.PERIODS:
            for number in range(1, base.PACKETS_PER_PERIOD + 1):
                packets, truth = base.build_trio(
                    verse, base.NAMES[16:], period, lang, number, "smoothing-blind", blocks=16, arms=("phase", "history"),
                )
                if packets is not None:
                    residue_packet, residue_truth = dose.residue_arm(
                        packets["phase"], truth["phase"], truth["history"], period, lang, number, "smoothing-blind",
                    )
                    if residue_packet is None:
                        packets, truth = None, residue_truth
                    else:
                        packets["residue"], truth["residue"] = residue_packet, residue_truth
                for arm in ARMS:
                    label = {"language": lang, "period": period, "trio": number, "arm": arm}
                    if packets is None:
                        rows.append((None, {**label, **truth}))
                        continue
                    full_truth = truth[arm]
                    settings, source = dose.dose_packet(16, packets[arm], full_truth, lang)
                    settings["period"] = period
                    rows.append((settings, {**label, **full_truth, "retained_source": source,
                                            "history_charts": truth["history"]["charts"]}))
        print(lang, "smoothing generation complete", flush=True)
    base.rng_for("smoothing-blind", "opaque-order").shuffle(rows)
    inputs, answers = {}, {}
    for i, (packet, truth) in enumerate(rows, 1):
        inputs[f"A{i:03}"], answers[f"A{i:03}"] = packet, truth
    receipt = {
        "start_utc": begin, "end_utc": base.utc(), "seconds": time.perf_counter() - clock,
        "protocol_sha256": protocol_hash(), "inputs": base.write(stage("inputs"), inputs),
        "answers": base.write(stage("answers"), answers), "packets": len(inputs),
        "caps": sum(value is None for value in inputs.values()),
    }
    base.write(stage("generation"), receipt)
    print(receipt, flush=True)


def mixing_profiles(rows, mode):
    sizes = {glyph: sum(row.values()) for glyph, row in rows.items()}
    if not sizes:
        return {}
    if mode == "fixed":
        weight = fsum(n / (n + 83) for n in sizes.values()) / len(sizes)
        return {
            glyph: ((1 - weight) / 83, {i: weight * count / sizes[glyph] for i, count in row.items()})
            for glyph, row in rows.items()
        }
    pooled = Counter()
    for row in rows.values():
        pooled.update(row)
    mass = sum(pooled.values())
    return {
        glyph: (1 / (n + 83), {i: n / (n + 83) * count / mass for i, count in pooled.items()})
        for glyph, n in sizes.items()
    }


def component(a, b):
    if a == b:
        return 0
    return (a * log2(2 * a / (a + b)) + b * log2(2 * b / (a + b))) / 2


def profile_distances(profiles):
    matrix = {g: {g: 0.0} for g in profiles}
    for left, right in combinations(sorted(profiles), 2):
        a_floor, a = profiles[left]
        b_floor, b = profiles[right]
        observed = a.keys() | b.keys()
        distance = fsum(component(a.get(g, 0) + a_floor, b.get(g, 0) + b_floor) for g in observed)
        no_support = (83 - len(observed)) * component(a_floor, b_floor)
        matrix[left][right] = matrix[right][left] = sqrt(max(0.0, distance + no_support))
    return matrix


def fit_packet(packet):
    period = packet["period"]
    a, b = packet["split"]
    bodies = packet["bodies"]
    past, future = roles.count_contexts(bodies[:a], period, -1), roles.count_contexts(bodies[a:b], period, 1)
    heldout = [{glyph for body in bodies[b:] for glyph in body[phase::period]} for phase in range(period)]
    anchors = packet["anchors"][str(period)]
    models = {mode: {"eligible": 0, "agreements": 0, "majority": 0, "phases": []} for mode in MODES}
    for phase in range(period):
        left, right = past[phase], future[phase]
        shared = sorted(left.keys() & right.keys())
        eligible = [
            glyph for glyph in shared if glyph in heldout[phase]
            and min(sum(view[glyph].values()) for view in (left, right)) >= 3
        ]
        for mode, output in models.items():
            raw_models = [
                roles.medoid_roles(roles.distances(view) if mode == "add_one" else profile_distances(mixing_profiles(view, mode)))
                for view in (left, right)
            ]
            ((in_labels, first), (out_labels, second)) = raw_models
            align = 2 * sum(in_labels[g] != out_labels[g] for g in shared) > len(shared)
            anchor = anchors[phase]
            sign = 0 if anchor is None else 1 - in_labels[anchor]
            in_labels = {g: cls ^ sign for g, cls in in_labels.items()}
            out_labels = {g: cls ^ sign ^ align for g, cls in out_labels.items()}
            votes = []
            for labels in (in_labels, out_labels):
                counts = Counter(labels[g] for g in eligible)
                votes.append(max(counts.values(), default=0))
            output["eligible"] += len(eligible)
            output["agreements"] += sum(in_labels[g] == out_labels[g] for g in eligible)
            output["majority"] += max(votes)
            output["phases"].append({"eligible": eligible, "align": int(align), "signed": anchor is not None,
                                     "medoids": [list(first), list(second)],
                                     "incoming": [[g, c] for g, c in sorted(in_labels.items())],
                                     "outgoing": [[g, c] for g, c in sorted(out_labels.items())]})
    for output in models.values():
        size = output["eligible"]
        output["score"] = str(Fraction(output["agreements"] - output["majority"], size)) if size else None
    return models


def fit():
    begin, clock = base.utc(), time.perf_counter()
    generation = base.load(stage("generation"))
    data = stage("inputs").read_bytes()
    assert generation["inputs"] == base.sha(data)
    packets = base.load(stage("inputs"))
    outputs = {}
    for index, (key, packet) in enumerate(packets.items(), 1):
        outputs[key] = fit_packet(packet) if packet is not None else None
        if index % 24 == 0:
            print("smoothing", index, "packets fitted", round(time.perf_counter() - clock, 2), flush=True)
    receipt = {"start_utc": begin, "end_utc": base.utc(), "seconds": time.perf_counter() - clock,
               "generation": generation, "prediction_scripts": {
                   name: base.sha((Path(__file__).parent / name).read_bytes())
                   for name in ("smoothing.py", "roles.py", "dose.py", "experiment.py")
               }, "predictions": base.write(stage("predictions"), outputs)}
    base.write(RESULTS / "SMOOTHING_SEAL.json", receipt)
    print("smoothing fits sealed", receipt["predictions"], flush=True)


def reveal():
    seal = base.load(RESULTS / "SMOOTHING_SEAL.json")
    assert seal["generation"]["protocol_sha256"] == protocol_hash()
    hashes = {**seal["generation"], "predictions": seal["predictions"]}
    result = []
    for part in ("inputs", "answers", "predictions"):
        data = stage(part).read_bytes()
        assert base.sha(data) == hashes[part]
        result.append(base.load(stage(part)))
    return result


def frequency_overlap(raw, frequency):
    overlap = []
    for ordinary, frequency_only in zip(raw["phases"], frequency["phases"]):
        assert ordinary["eligible"] == frequency_only["eligible"]
        for view in ("incoming", "outgoing"):
            fitted, reference = (dict(row[view]) for row in (ordinary, frequency_only))
            totals = Counter(reference[g] for g in ordinary["eligible"])
            if len(totals) != 2:
                continue
            hits = Counter(reference[g] for g in ordinary["eligible"] if fitted[g] == reference[g])
            direct = (Fraction(hits[0], totals[0]) + Fraction(hits[1], totals[1])) / 2
            overlap.append(max(direct, 1 - direct))
    return overlap


def sign_test(differences):
    wins, losses = sum(d > 0 for d in differences), sum(d < 0 for d in differences)
    size = wins + losses
    return {"wins": wins, "losses": losses, "ties": differences.count(0),
            "tail": Fraction(sum(comb(size, i) for i in range(wins, size + 1)), 2 ** size)}


def grade():
    begin, clock = base.utc(), time.perf_counter()
    inputs, answers, outputs = reveal()
    cases, pairs = {}, defaultdict(dict)
    for key, row in answers.items():
        info = {name: row[name] for name in ("language", "period", "trio", "arm")}
        fits = outputs[key]
        if fits is None:
            cases[key] = {**info, "issue": row["issue"], "where": row["where"]}
            continue
        period, language = row["period"], row["language"]
        packet, vowels = inputs[key], base.vowel_ranks(language)
        fit_as_scores = {}
        for mode, fit in fits.items():
            accuracy = roles.accuracy(packet, row["retained_source"], fit, period, vowels)
            fit_as_scores[mode] = {"score": fit["score"], "ba": accuracy["mean"] if accuracy else None,
                                   "eligible": fit["eligible"]}
        overlap = frequency_overlap(fits["add_one"], fits["frequency"])
        cases[key] = {**info, "profiles": fit_as_scores, "frequency_overlap": list(map(str, overlap))}
        pairs[language, period, row["trio"]][row["arm"]] = (fits, cases[key])
    effects = defaultdict(list)
    for (language, period, number), pair in pairs.items():
        (a, intact), (b, shuffled) = pair["phase"], pair["residue"]
        assert a["frequency"] == b["frequency"]
        row = {mode: Fraction(shuffled["profiles"][mode]["score"]) - Fraction(intact["profiles"][mode]["score"])
               for mode in MODES}
        effects[language].append({"period": period, "trio": number, **row})
    hypotheses = {"reverse": sign_test([row["add_one"] for row in effects["EN"]]),
                  "attenuation": sign_test([row["add_one"] - row["fixed"] for row in effects["EN"]])}
    running = Fraction()
    for i, (_, result) in enumerate(sorted(hypotheses.items(), key=lambda row: row[1]["tail"])):
        running = max(running, min(Fraction(1), (len(hypotheses) - i) * result["tail"]))
        result["holm"] = str(running)
        result["tail"] = str(result["tail"])
    summaries = {
        lang: {
            "complete_pairs": len(rows),
            "median_reverse_gap": {mode: str(median([row[mode] for row in rows])) for mode in MODES},
            "frequency_identity": sum(row["frequency"] == 0 for row in rows),
            "all_differences": [{key: str(value) if isinstance(value, Fraction) else value for key, value in row.items()}
                                for row in rows],
        }
        for lang, rows in effects.items()
    }
    receipt = {"start_utc": begin, "end_utc": base.utc(), "seconds": time.perf_counter() - clock,
               "tests_english": hypotheses, "paired": summaries, "cases": cases}
    base.write(RESULTS / "SMOOTHING.json", receipt)
    print("smoothing paired:", {key: (row["complete_pairs"], row["median_reverse_gap"])
                                for key, row in summaries.items()}, hypotheses, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("generate", "fit", "grade"))
    options = parser.parse_args()
    {"generate": generate, "fit": fit, "grade": grade}[options.step]()
