"""Blind comparison of spectral and medoid phase-role estimates on new packets."""

import argparse
from collections import Counter
from fractions import Fraction
from pathlib import Path
import time

import dose
import experiment as base
import roles
import spectral_roles

DOSES = ("1", "16")
ARMS = ("phase", "history", "residue")
MODELS = {"medoids": roles.infer, "spectral": spectral_roles.infer}
BULK = base.BULK
RESULTS = base.RESULTS


def protocol_hash():
    section = base.NOTE.read_text().split("### Follow-up B", 1)[1]
    return base.sha(section.split("\n## Results\n", 1)[0].split("\n### Follow-up", 1)[0].encode())


def stage(split, part):
    return BULK / f"spectrum_{split}_{part}.json"


def generate(split):
    if split == "blind":
        assert base.load(RESULTS / "SPECTRAL_CUTOFF.json")["protocol_sha256"] == protocol_hash()
    began, clock = base.utc(), time.perf_counter()
    base.BODY_CAP = dose.CAP
    names = base.NAMES[:16] if split == "development" else base.NAMES[16:]
    namespace = f"spectrum-{split}"
    rows = []
    for language, (path, _, _) in base.LANGUAGES.items():
        verse = base.parse_source(language, path.read_bytes())
        for period in roles.PERIODS:
            for number in range(1, base.PACKETS_PER_PERIOD + 1):
                packets, truth = base.build_trio(
                    verse, names, period, language, number, namespace, blocks=16, arms=ARMS[:2],
                )
                if packets is not None:
                    residue_packet, residue_truth = dose.residue_arm(
                        packets["phase"], truth["phase"], truth["history"], period, language, number, namespace,
                    )
                    if residue_packet is None:
                        packets, truth = None, residue_truth
                    else:
                        packets["residue"], truth["residue"] = residue_packet, residue_truth
                for arm in ARMS:
                    label = {"language": language, "period": period, "trio": number, "arm": arm}
                    if packets is None:
                        rows.append((None, {**label, **truth}))
                        continue
                    full_truth = truth[arm]
                    settings = {
                        size: dose.dose_packet(int(size), packets[arm], full_truth, language)[0]
                        for size in DOSES
                    }
                    rows.append((settings, {**label, **full_truth}))
        print(split, language, "spectrum generation complete", flush=True)
    base.rng_for(namespace, "opaque-order").shuffle(rows)
    inputs, answers = {}, {}
    for i, (packet, truth) in enumerate(rows, 1):
        inputs[f"S{i:03}"], answers[f"S{i:03}"] = packet, truth
    receipt = {
        "start_utc": began, "end_utc": base.utc(), "seconds": time.perf_counter() - clock,
        "protocol_sha256": protocol_hash(), "doses": DOSES, "runes": names, "cap": dose.CAP,
        "inputs": base.write(stage(split, "inputs"), inputs), "answers": base.write(stage(split, "answers"), answers),
        "packets": len(inputs), "capped_packets": sum(v is None for v in inputs.values()),
    }
    base.write(stage(split, "generation"), receipt)
    print(split, receipt, flush=True)


def seal_path(split):
    return RESULTS / f"SPECTRAL_{split.upper()}_SEAL.json"


def fit(split):
    began, clock = base.utc(), time.perf_counter()
    generation = base.load(stage(split, "generation"))
    data = stage(split, "inputs").read_bytes()
    assert generation["inputs"] == base.sha(data)
    packets = base.load(stage(split, "inputs"))
    outputs = {}
    for i, (key, settings) in enumerate(packets.items(), 1):
        outputs[key] = None if settings is None else {
            model: {size: estimator(packet) for size, packet in settings.items()}
            for model, estimator in MODELS.items()
        }
        if i % 36 == 0:
            print(split, i, "spectrum packets fitted", round(time.perf_counter() - clock, 2), flush=True)
    sources = ("experiment.py", "roles.py", "dose.py", "spectral_roles.py", "spectrum.py")
    seal = {
        "start_utc": began, "end_utc": base.utc(), "seconds": time.perf_counter() - clock,
        "protocol_sha256": protocol_hash(), "generation": generation,
        "predictors": {name: base.sha((Path(__file__).parent / name).read_bytes()) for name in sources},
        "predictions": base.write(stage(split, "predictions"), outputs),
    }
    base.write(seal_path(split), seal)
    print(split, "spectrum fits sealed", seal["predictions"], flush=True)


def reveal(split):
    seal = base.load(seal_path(split))
    assert seal["protocol_sha256"] == protocol_hash()
    expected = {**seal["generation"], "predictions": seal["predictions"]}
    data = []
    for part in ("inputs", "answers", "predictions"):
        path = stage(split, part)
        assert base.sha(path.read_bytes()) == expected[part]
        data.append(base.load(path))
    return data


def calibrate():
    _, truth, predictions = reveal("development")
    cutoffs = {}
    for model in MODELS:
        cutoffs[model] = {}
        for size in DOSES:
            groups = {f"{lang}_{arm}": [] for lang in base.LANGUAGES for arm in ARMS[1:]}
            for key, row in truth.items():
                if row["arm"] == "phase":
                    continue
                estimate = predictions[key]
                score, _ = roles.maximum(estimate[model][size] if estimate else {})
                groups[f'{row["language"]}_{row["arm"]}'].append(str(score) if score is not None else "-1")
            quantiles = {label: sorted(map(Fraction, values))[-2] for label, values in groups.items()}
            cutoffs[model][size] = {"groups": groups, "q95": {g: str(q) for g, q in quantiles.items()},
                                     "strict_cutoff": str(max(quantiles.values()))}
    base.write(RESULTS / "SPECTRAL_CUTOFF.json", {"protocol_sha256": protocol_hash(),
                                                 "frozen_at": base.utc(), "cutoffs": cutoffs})
    print({model: {dose: val["strict_cutoff"] for dose, val in row.items()} for model, row in cutoffs.items()},
          flush=True)


def grade():
    began, clock = base.utc(), time.perf_counter()
    inputs, truth, predictions = reveal("blind")
    frozen = base.load(RESULTS / "SPECTRAL_CUTOFF.json")["cutoffs"]
    cases, totals, paired = {}, {}, {}
    for model in MODELS:
        cases[model], totals[model] = {}, {}
        for size in DOSES:
            cases[model][size], totals[model][size] = {}, {}
            cutoff = Fraction(frozen[model][size]["strict_cutoff"])
            for key, row in truth.items():
                language, period, number, arm = (row[code] for code in ("language", "period", "trio", "arm"))
                details = {"language": language, "period": period, "trio": number, "arm": arm}
                if predictions[key] is None:
                    cases[model][size][key] = {**details, "issue": row["issue"], "where": row["where"]}
                    continue
                packet = inputs[key][size]
                fitted = predictions[key][model][size]
                high, winners = roles.maximum(fitted)
                fit_at_truth = fitted[str(period)]
                flag = len(winners) == 1 and fitted[str(winners[0])]["eligible"] >= 12 and high > cutoff
                source = [None] * packet["split"][1] + row["source"][96:99]
                u = base.vowel_ranks(language)
                ba = roles.accuracy(packet, source, fit_at_truth, period, u) if "phases" in fit_at_truth else None
                accurate = ba is not None and Fraction(ba["mean"]) >= Fraction(7, 10)
                credit = arm == "phase" and winners == [period] and fit_at_truth["eligible"] >= 12 and accurate
                cases[model][size][key] = {**details, "winners": winners, "flag": flag, "credit": credit,
                                          "scores": {p: {k: v for k, v in fit.items() if k != "phases"}
                                                     for p, fit in fitted.items()},
                                          "ba": ba["mean"] if ba else None, "ba70": accurate}
            for lang in base.LANGUAGES:
                totals[model][size][lang] = {}
                for arm in ARMS:
                    rows = [r for r in cases[model][size].values() if (r["language"], r["arm"]) == (lang, arm)]
                    totals[model][size][lang][arm] = {
                        "n": len(rows), "caps": sum("issue" in r for r in rows),
                        "fit_caps": sum(any("incomplete" in p for p in r.get("scores", {}).values()) for r in rows),
                        "credit": sum(r.get("credit", False) for r in rows),
                        "flags": sum(r.get("flag", False) for r in rows),
                        "credit_and_flag": sum(r.get("credit", False) and r.get("flag", False) for r in rows),
                        "unique_true": sum(r.get("winners") == [r["period"]] for r in rows),
                        "ba70": sum(r.get("ba70", False) for r in rows),
                    }
    for size in DOSES:
        paired[size] = {}
        for lang in base.LANGUAGES:
            for arm in ARMS:
                field = "credit" if arm == "phase" else "flag"
                table = Counter(
                    str(int(cases["medoids"][size][key][field])) + str(int(cases["spectral"][size][key][field]))
                    for key, row in truth.items()
                    if (row["language"], row["arm"]) == (lang, arm) and "issue" not in row
                )
                paired[size][f"{lang}_{arm}"] = dict(table)
    output = {"start_utc": began, "end_utc": base.utc(), "seconds": time.perf_counter() - clock,
              "summary": totals, "pairs_medoid_then_spectral": paired, "cases": cases}
    base.write(RESULTS / "SPECTRAL_BLIND.json", output)
    print("spectrum results", totals, paired, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("generate", "fit", "calibrate", "grade"))
    parser.add_argument("split", nargs="?", choices=("development", "blind"))
    options = parser.parse_args()
    action = {"generate": generate, "fit": fit, "calibrate": calibrate, "grade": grade}[options.step]
    if options.step in ("generate", "fit"):
        action(options.split)
    else:
        action()


if __name__ == "__main__":
    main()
