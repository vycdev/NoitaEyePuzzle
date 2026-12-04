"""W228's nested training-volume study and residue-preserving control."""

import argparse
from collections import Counter
from fractions import Fraction
from math import comb
from pathlib import Path
import time

import experiment as base
from roles import PERIODS, accuracy, infer, maximum

DOSES = (1, 4, 16)
ARMS = (*base.ARMS, "residue")
CAP = 4096
BULK = base.BULK
RESULTS = base.RESULTS


def followup_hash():
    body = base.NOTE.read_text().split("### Follow-up A", 1)[1]
    return base.sha(body.split("\n## Results\n", 1)[0].split("\n### Follow-up", 1)[0].encode())


def paths(split, part):
    return BULK / f"dose_{split}_{part}.json"


def residue_arm(phase, phase_truth, history_truth, period, lang, number, split):
    rng = base.rng_for(f"dose-{split}", lang, period, number, "residue")
    virtual = base.rng_for(f"dose-{split}", lang, period, number, "residue-history")
    cipher, source, metadata = [], [], []
    charts = phase_truth["charts"]
    history_charts = history_truth["charts"]
    for row, plain in zip(phase_truth["bodies"], phase_truth["source"]):
        positions = [list(range(start or 8, len(plain) - 1, 8)) for start in range(8)]
        original_columns = [[plain[position] for position in group] for group in positions]
        for tries in range(1, CAP + 1):
            permutation = bytearray(plain)
            for group, values in zip(positions, original_columns):
                for position, letter in zip(group, rng.sample(values, len(values))):
                    permutation[position] = letter
            history = [virtual.randrange(base.LABELS) for _ in range(period)]
            coded = base.phase_encode(permutation, charts)
            if (base.no_doubles(coded) and
                    base.no_doubles(base.autokey_encode(permutation, history_charts, history))):
                cipher.append(list(coded))
                source.append(list(permutation))
                metadata.append({**row, "shuffles": tries, "history": history})
                break
        else:
            return None, {"issue": "residue control proposal cap", "where": row}
    return {"bodies": cipher, "split": phase["split"]}, {
        "source": source, "bodies": metadata, "charts": charts,
    }


def dose_packet(dose, packet, truth, language):
    end_in, end_out = packet["split"]
    offsets = (*range(3 * dose), *range(end_in, end_in + 3 * dose), *range(end_out, end_out + 3))
    what = {
        "bodies": [packet["bodies"][idx] for idx in offsets],
        "split": [3 * dose, 6 * dose],
    }
    source = [truth["source"][idx] for idx in offsets]
    what["anchors"] = {
        str(period): base.nominate(source[:3 * dose], what["bodies"][:3 * dose],
                                    period, base.vowel_ranks(language))
        for period in PERIODS
    }
    return what, source


def generate(split):
    if split == "blind":
        assert base.load(RESULTS / "DOSE_CUTOFF.json")["protocol_sha256"] == followup_hash()
    began, clock = base.utc(), time.perf_counter()
    base.BODY_CAP = CAP
    names = base.NAMES[:16] if split == "development" else base.NAMES[16:]
    rows = []
    for lang, (path, _, _) in base.LANGUAGES.items():
        verses = base.parse_source(lang, path.read_bytes())
        for period in PERIODS:
            for number in range(1, base.PACKETS_PER_PERIOD + 1):
                packets, truth = base.build_trio(
                    verses, names, period, lang, number, f"dose-{split}", blocks=max(DOSES),
                )
                if packets is not None:
                    residue_packet, residue_truth = residue_arm(
                        packets["phase"], truth["phase"], truth["history"], period, lang, number, split,
                    )
                    if residue_packet is None:
                        packets, truth = None, residue_truth
                    else:
                        packets["residue"], truth["residue"] = residue_packet, residue_truth
                for arm in ARMS:
                    info = {"language": lang, "period": period, "trio": number, "arm": arm}
                    if packets is None:
                        rows.append((None, {**info, **truth}))
                        continue
                    full_truth = truth[arm]
                    settings = {}
                    for dose in DOSES:
                        packet_at_dose, _ = dose_packet(dose, packets[arm], full_truth, lang)
                        settings[str(dose)] = packet_at_dose
                    rows.append((settings, {**info, **full_truth}))
        print(split, lang, "generation complete", flush=True)
    base.rng_for(f"dose-{split}", "opaque-order").shuffle(rows)
    inputs, answers = {}, {}
    for i, (packet, truth) in enumerate(rows, 1):
        inputs[f"D{i:03}"], answers[f"D{i:03}"] = packet, truth
    receipt = {
        "start_utc": began, "end_utc": base.utc(), "seconds": time.perf_counter() - clock,
        "protocol_sha256": followup_hash(), "bodies_each_block": base.LENGTHS, "doses": DOSES,
        "runes": names, "cap": CAP, "inputs": base.write(paths(split, "inputs"), inputs),
        "answers": base.write(paths(split, "answers"), answers),
        "packets": len(inputs), "capped_packets": sum(packet is None for packet in inputs.values()),
    }
    base.write(paths(split, "generation"), receipt)
    print(split, receipt, flush=True)


def fit(split):
    begin, clock = base.utc(), time.perf_counter()
    generation = base.load(paths(split, "generation"))
    data = paths(split, "inputs").read_bytes()
    assert base.sha(data) == generation["inputs"]
    packets = base.load(paths(split, "inputs"))
    outputs = {}
    for i, (key, settings) in enumerate(packets.items(), 1):
        outputs[key] = {dose: infer(packet) for dose, packet in settings.items()} if settings else None
        if i % 48 == 0:
            print(split, i, "dose packets fitted", round(time.perf_counter() - clock, 2), flush=True)
    seal = {
        "start_utc": begin, "end_utc": base.utc(), "seconds": time.perf_counter() - clock,
        "protocol_sha256": followup_hash(), "generation": generation,
        "predictions": base.write(paths(split, "predictions"), outputs),
        "followup_script_sha256": base.sha(Path(__file__).read_bytes()),
        "roles_sha256": base.sha((base.SCRIPT / "roles.py").read_bytes()),
    }
    base.write(RESULTS / f"DOSE_{split.upper()}_SEAL.json", seal)
    print(split, "dose fit sealed", seal["predictions"], flush=True)


def reveal(split):
    seal = base.load(RESULTS / f"DOSE_{split.upper()}_SEAL.json")
    assert seal["protocol_sha256"] == followup_hash()
    hashes = {**seal["generation"], "predictions": seal["predictions"]}
    data = []
    for part in ("inputs", "answers", "predictions"):
        path = paths(split, part)
        assert base.sha(path.read_bytes()) == hashes[part]
        data.append(base.load(path))
    return data


def calibrate():
    _, answers, predictions = reveal("development")
    cutoffs = {}
    for dose in map(str, DOSES):
        groups = {f"{lang}_{arm}": [] for lang in base.LANGUAGES for arm in ARMS if arm != "phase"}
        for key, truth in answers.items():
            if truth["arm"] == "phase":
                continue
            prediction = predictions[key]
            score, _ = maximum(prediction[dose] if prediction else {})
            groups[f'{truth["language"]}_{truth["arm"]}'].append(str(score) if score is not None else "-1")
        quantiles = {group: sorted(map(Fraction, values))[-2] for group, values in groups.items()}
        cutoffs[dose] = {
            "group_maxima": groups, "group_q95": {g: str(q) for g, q in quantiles.items()},
            "strict_cutoff": str(max(quantiles.values())),
        }
    receipt = {"frozen_at": base.utc(), "protocol_sha256": followup_hash(), "cutoffs": cutoffs}
    base.write(RESULTS / "DOSE_CUTOFF.json", receipt)
    print("dose cutoffs", {dose: item["strict_cutoff"] for dose, item in cutoffs.items()}, flush=True)


def oracle_accuracy(packet, source, fit, period, vowel_ranks):
    """Upper bound when each existing phase partition may be flipped independently."""
    votes = [Counter() for _ in range(period)]
    end = packet["split"][1]
    for plain, cipher in zip(source[end:], packet["bodies"][end:]):
        for i, (letter, glyph) in enumerate(zip(plain, cipher)):
            votes[i % period][glyph, int(letter in vowel_ranks)] += 1
    phase_truth = []
    role_totals = [Fraction(), Fraction()]
    for phase, info in enumerate(fit["phases"]):
        weights = {}
        for glyph in info["eligible"]:
            c0, c1 = (votes[phase][glyph, item] for item in (0, 1))
            weights[glyph] = (Fraction(c0, c0 + c1), Fraction(c1, c0 + c1))
            for role in (0, 1):
                role_totals[role] += weights[glyph][role]
        phase_truth.append(weights)
    if not all(role_totals):
        return None
    successful = Fraction()
    for weights, info in zip(phase_truth, fit["phases"]):
        for view in ("incoming", "outgoing"):
            options = [Fraction(), Fraction()]
            for glyph, predicted in info[view]:
                if glyph in weights:
                    for flip in (0, 1):
                        role = predicted ^ flip
                        options[flip] += weights[glyph][role] / role_totals[role]
            successful += max(options)
    return successful / 4


def sign_comparison(rows):
    groups = {}
    for dose in map(str, DOSES):
        for lang in base.LANGUAGES:
            trials = {}
            for row in rows[dose].values():
                if row["language"] == lang and row["arm"] in ("phase", "residue") and "scores" in row:
                    matched = trials.setdefault((row["period"], row["trio"]), {})
                    value = row["scores"][str(row["period"])]["score"]
                    matched[row["arm"]] = Fraction(value) if value is not None else None
            delta = [pair["phase"] - pair["residue"] for pair in trials.values()
                     if len(pair) == 2 and None not in pair.values()]
            positive = sum(diff > 0 for diff in delta)
            negative = sum(diff < 0 for diff in delta)
            changed = positive + negative
            tail = Fraction(sum(comb(changed, k) for k in range(positive, changed + 1)), 2 ** changed)
            groups[dose, lang] = {"positive": positive, "negative": negative,
                                  "equal": len(delta) - changed, "tail": tail}
    ordered = sorted(groups, key=lambda group: groups[group]["tail"])
    running = Fraction()
    for i, group in enumerate(ordered):
        row = groups[group]
        running = max(running, min(Fraction(1), (len(ordered) - i) * row["tail"]))
        row["holm"] = str(running)
        row["tail"] = str(row["tail"])
    return {f"{dose}_{lang}": values for (dose, lang), values in groups.items()}


def grade():
    begin, clock = base.utc(), time.perf_counter()
    inputs, answers, predictions = reveal("blind")
    frozen = base.load(RESULTS / "DOSE_CUTOFF.json")["cutoffs"]
    cases, totals = {}, {}
    for dose in map(str, DOSES):
        cases[dose] = {}
        cutoff = Fraction(frozen[dose]["strict_cutoff"])
        for key, truth in answers.items():
            info = {name: truth[name] for name in ("language", "period", "trio", "arm")}
            if predictions[key] is None:
                cases[dose][key] = {**info, "issue": truth["issue"], "where": truth["where"]}
                continue
            period = truth["period"]
            fitted = predictions[key][dose]
            packet = inputs[key][dose]
            score, winners = maximum(fitted)
            at_true = fitted[str(period)]
            flag = len(winners) == 1 and fitted[str(winners[0])]["eligible"] >= 12 and score > cutoff
            heldout_count = packet["split"][1]
            truth_end = 3 * max(DOSES) * 2
            source = [None] * heldout_count + truth["source"][truth_end:truth_end + 3]
            vowels = base.vowel_ranks(truth["language"])
            ba = accuracy(packet, source, at_true, period, vowels) if "phases" in at_true else None
            oracle = (oracle_accuracy(packet, source, at_true, period, vowels)
                      if truth["arm"] == "phase" and "phases" in at_true else None)
            credit = (truth["arm"] == "phase" and winners == [period]
                      and at_true["eligible"] >= 12 and ba is not None and Fraction(ba["mean"]) >= Fraction(7, 10))
            cases[dose][key] = {**info, "winners": winners, "flag": flag, "credit": credit,
                                "scores": {p: {k: v for k, v in fit.items() if k != "phases"}
                                           for p, fit in fitted.items()},
                                "ba": ba["mean"] if ba else None, "oracle_ba": str(oracle) if oracle else None}
        totals[dose] = {}
        for lang in base.LANGUAGES:
            totals[dose][lang] = {}
            for arm in ARMS:
                rows = [row for row in cases[dose].values() if row["language"] == lang and row["arm"] == arm]
                totals[dose][lang][arm] = {
                    "n": len(rows), "caps": sum("issue" in row for row in rows),
                    "fit_caps": sum(any("incomplete" in p for p in row.get("scores", {}).values()) for row in rows),
                    "flags": sum(row.get("flag", False) for row in rows),
                    "credits": sum(row.get("credit", False) for row in rows),
                    "oracle_ge_70": sum(row.get("oracle_ba") is not None and
                                        Fraction(row["oracle_ba"]) >= Fraction(7, 10) for row in rows),
                    "signed_ge_70": sum(row.get("ba") is not None and Fraction(row["ba"]) >= Fraction(7, 10)
                                        for row in rows),
                    "unique_true": sum(row.get("winners") == [row["period"]] for row in rows),
                    "credit_and_flag": sum(row.get("credit", False) and row.get("flag", False) for row in rows),
                }
    receipt = {"start_utc": begin, "end_utc": base.utc(), "seconds": time.perf_counter() - clock,
               "summary": totals, "matched_residue_signs": sign_comparison(cases), "cases": cases}
    size = len(str(receipt).encode())
    assert size < 1024 ** 2
    base.write(RESULTS / "DOSE_BLIND.json", receipt)
    print("dose results", totals, receipt["matched_residue_signs"], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("generate", "fit", "calibrate", "grade"))
    parser.add_argument("split", nargs="?", choices=("development", "blind"))
    args = parser.parse_args()
    function = {"generate": generate, "fit": fit, "calibrate": calibrate, "grade": grade}[args.action]
    if args.action in ("generate", "fit"):
        function(args.split)
    else:
        function()


if __name__ == "__main__":
    main()
