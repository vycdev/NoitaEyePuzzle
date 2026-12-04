"""Controlled vowel adjacency and perfect-role harmonic diagnostics for W228."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from math import comb
from pathlib import Path
import time

import dose
import experiment as base
import roles
import spectral_roles

SWITCH_RATES = tuple(map(Fraction, ("12/25", "16/25", "4/5")))
N = 12
MODELS = {"medoids": roles.infer, "spectral": spectral_roles.infer}
ARMS = ("ordered", "residue")
BULK = base.BULK
RESULTS = base.RESULTS


def protocol_hash():
    section = base.NOTE.read_text().split("### Follow-up C", 1)[1]
    return base.sha(section.split("\n## Results\n", 1)[0].split("\n### Follow-up", 1)[0].encode())


def stage(part):
    return BULK / f"markov_{part}.json"


def coin(rng, probability):
    return rng.randrange(probability.denominator) < probability.numerator


def new_source(length, alphabets, rate, rng):
    vowels = coin(rng, Fraction(2, 5))
    switches = (5 * rate / 6, 5 * rate / 4)
    output = [rng.choice(alphabets[vowels])]
    for _ in range(length - 1):
        vowels ^= coin(rng, switches[vowels])
        output.append(rng.choice(alphabets[vowels]))
    return bytes(output)


def conditional_shuffle(plain, charts, rng):
    indices = [list(range(start or 8, len(plain) - 1, 8)) for start in range(8)]
    values_by_group = [list(map(plain.__getitem__, group)) for group in indices]
    for attempt in range(1, dose.CAP + 1):
        scrambled = bytearray(plain)
        for group, values in zip(indices, values_by_group):
            for position, letter in zip(group, rng.sample(values, len(values))):
                scrambled[position] = letter
        cipher = base.phase_encode(scrambled, charts)
        if base.no_doubles(cipher):
            return bytes(scrambled), cipher, attempt
    return None, None, dose.CAP


def sample(language, period, number, rate):
    def rng(purpose, with_rate=True):
        return base.rng_for("markov", language, period, number, str(rate), purpose) if with_rate else (
            base.rng_for("markov", language, period, number, purpose)
        )

    chart = base.book(rng("chart", with_rate=False), period)
    classes = [[], []]
    vowels = base.vowel_ranks(language)
    for letter in range(len(base.LANGUAGES[language][1])):
        classes[letter in vowels].append(letter)
    source_rng, shift_rng = rng("source"), rng("residue")
    grouped = {arm: [] for arm in ARMS}
    for body, length in enumerate(base.LENGTHS):
        for proposal in range(1, dose.CAP + 1):
            plain = new_source(length, classes, rate, source_rng)
            ciphertext = base.phase_encode(plain, chart)
            if base.no_doubles(ciphertext):
                break
        else:
            return {arm: (None, {"issue": "source cap", "at_body": body}) for arm in ARMS}
        scrambled, alternative, retry = conditional_shuffle(plain, chart, shift_rng)
        if scrambled is None:
            return {arm: (None, {"issue": "residue cap", "at_body": body}) for arm in ARMS}
        grouped["ordered"].append({"source": plain, "cipher": ciphertext, "proposals": proposal})
        grouped["residue"].append({"source": scrambled, "cipher": alternative, "proposals": retry})
    result = {}
    for arm, bodies in grouped.items():
        packet, truth = base.packet_from_blocks([bodies], language)
        result[arm] = packet, {**truth, "charts": chart}
    return result


def generate():
    start, clock = base.utc(), time.perf_counter()
    rows = []
    for language in base.LANGUAGES:
        for period in roles.PERIODS:
            for number in range(1, N + 1):
                for rate in SWITCH_RATES:
                    generated = sample(language, period, number, rate)
                    for arm, (packet, truth) in generated.items():
                        rows.append((packet, {**truth, "language": language, "period": period,
                                              "trio": number, "rate": str(rate), "arm": arm}))
        print(language, "Markov generation complete", flush=True)
    base.rng_for("markov", "opaque-order").shuffle(rows)
    inputs, answers = {}, {}
    for index, (packet, answer) in enumerate(rows, 1):
        inputs[f"M{index:03}"], answers[f"M{index:03}"] = packet, answer
    receipt = {"start_utc": start, "end_utc": base.utc(), "seconds": time.perf_counter() - clock,
               "protocol_sha256": protocol_hash(), "inputs": base.write(stage("inputs"), inputs),
               "answers": base.write(stage("answers"), answers), "packets": len(inputs),
               "caps": sum(value is None for value in inputs.values())}
    base.write(stage("generation"), receipt)
    print(receipt, flush=True)


def fit():
    start, clock = base.utc(), time.perf_counter()
    generation = base.load(stage("generation"))
    data = stage("inputs").read_bytes()
    assert base.sha(data) == generation["inputs"]
    packets = base.load(stage("inputs"))
    outputs = {}
    for i, (key, packet) in enumerate(packets.items(), 1):
        outputs[key] = None if packet is None else {name: solver(packet) for name, solver in MODELS.items()}
        if i % 108 == 0:
            print("Markov", i, "packets fitted", round(time.perf_counter() - clock, 2), flush=True)
    hashes = {name: base.sha((Path(__file__).parent / name).read_bytes())
              for name in ("markov.py", "spectral_roles.py", "roles.py")}
    receipt = {"start_utc": start, "end_utc": base.utc(), "seconds": time.perf_counter() - clock,
               "generation": generation, "prediction_scripts": hashes,
               "predictions": base.write(stage("predictions"), outputs)}
    base.write(RESULTS / "MARKOV_SEAL.json", receipt)
    print("Markov fits sealed", receipt["predictions"], flush=True)


def reveal():
    seal = base.load(RESULTS / "MARKOV_SEAL.json")
    assert seal["generation"]["protocol_sha256"] == protocol_hash()
    hashes = {**seal["generation"], "predictions": seal["predictions"]}
    result = []
    for part in ("inputs", "answers", "predictions"):
        data = stage(part).read_bytes()
        assert base.sha(data) == hashes[part]
        result.append(base.load(stage(part)))
    return result


def oracle(truth, predicted):
    base_period = truth["period"]
    vowels = base.vowel_ranks(truth["language"])
    inverse = [{glyph: source for source, glyph in enumerate(chart)} for chart in truth["charts"]]
    result = {}
    for period in roles.PERIODS:
        if period % base_period:
            continue
        fit = predicted["medoids"][str(period)]
        if "phases" not in fit:
            result[str(period)] = None
            continue
        tally = [
            (len(row["eligible"]), sum(inverse[p % base_period][g] in vowels for g in row["eligible"]))
            for p, row in enumerate(fit["phases"])
        ]
        denominator = sum(n for n, _ in tally)
        result[str(period)] = str(Fraction(sum(min(v, n - v) for n, v in tally), denominator)) if denominator else None
    return result


def sign_counts(matched):
    preliminary = {}
    for cell, groups in matched.items():
        differences = [
            pair["ordered"] - pair["residue"] for pair in groups.values()
            if len(pair) == 2 and None not in pair.values()
        ]
        wins, losses = sum(d > 0 for d in differences), sum(d < 0 for d in differences)
        n = wins + losses
        preliminary[cell] = (wins, losses, differences.count(0),
                             Fraction(sum(comb(n, k) for k in range(wins, n + 1)), 2 ** n))
    result, score = {}, Fraction()
    for i, (cell, (wins, losses, ties, tail)) in enumerate(sorted(preliminary.items(), key=lambda row: row[1][3])):
        score = max(score, min(Fraction(1), (len(preliminary) - i) * tail))
        result[cell] = {"wins": wins, "losses": losses, "ties": ties, "tail": str(tail), "holm": str(score)}
    return result


def grade():
    begin, clock = base.utc(), time.perf_counter()
    inputs, answers, outputs = reveal()
    residents = defaultdict(list)
    matched = defaultdict(lambda: defaultdict(dict))
    cases = {}
    for key, answer in answers.items():
        locale, period, arm, rate, number = (answer[item] for item in ("language", "period", "arm", "rate", "trio"))
        row = {field: answer[field] for field in ("language", "period", "arm", "rate", "trio")}
        predicted = outputs[key]
        if predicted is None:
            cases[key] = {**row, "issue": answer["issue"], "at_body": answer["at_body"]}
            continue
        packet = inputs[key]
        vowel_ranks = base.vowel_ranks(locale)
        roles_crossing = sum((x in vowel_ranks) != (y in vowel_ranks)
                             for body in answer["source"] for x, y in zip(body, body[1:]))
        fitted = {}
        for model, result in predicted.items():
            score, winners = roles.maximum(result)
            fit_at_truth = result[str(period)]
            ba = roles.accuracy(packet, answer["source"], fit_at_truth, period, vowel_ranks)
            eligible = fit_at_truth["eligible"]
            at_truth = fit_at_truth["score"]
            qualifies = ba is not None and Fraction(ba["mean"]) >= Fraction(7, 10) and eligible >= 12
            fitted[model] = {
                "winners": winners, "maximum": str(score) if score is not None else None,
                "true_score": at_truth, "true_bins": eligible, "ba": ba["mean"] if ba else None, "ba70": qualifies,
            }
            cell = f"{model}_{locale}_{period}_{rate}_{arm}"
            residents[cell].append(fitted[model])
            if rate == "4/5":
                matched[f"{model}_{locale}_{period}"][number][arm] = Fraction(at_truth) if at_truth is not None else None
        cases[key] = {**row, "actual_role_crossings": roles_crossing, "models": fitted, "perfect_role": oracle(answer, predicted)}
    totals = {
        group: {"complete": len(rows), "ba70": sum(row["ba70"] for row in rows),
                "mean_ba": str(sum((Fraction(row["ba"]) for row in rows if row["ba"] is not None), Fraction()) /
                               max(1, sum(row["ba"] is not None for row in rows)))}
        for group, rows in residents.items()
    }
    harmonic = {}
    for case in cases.values():
        if "perfect_role" not in case or case["arm"] != "ordered":
            continue
        for period, score in case["perfect_role"].items():
            if int(period) <= case["period"]:
                continue
            original = case["perfect_role"][str(case["period"])]
            if score is None or original is None:
                continue
            delta = Fraction(score) - Fraction(original)
            region = f'{case["language"]}_{case["period"]}_vs_{period}'
            tally = harmonic.setdefault(region, Counter({"higher": 0, "tie": 0, "lower": 0}))
            tally["higher" if delta > 0 else "tie" if delta == 0 else "lower"] += 1
    receipt = {"start_utc": begin, "end_utc": base.utc(), "seconds": time.perf_counter() - clock,
               "groups": totals, "matched_strong_sign_tests": sign_counts(matched), "harmonics": harmonic,
               "cases": cases}
    base.write(RESULTS / "MARKOV.json", receipt)
    print("Markov sign tests", receipt["matched_strong_sign_tests"], flush=True)
    print("perfect-role finite harmonic counts", harmonic, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("generate", "fit", "grade"))
    options = parser.parse_args()
    {"generate": generate, "fit": fit, "grade": grade}[options.step]()
