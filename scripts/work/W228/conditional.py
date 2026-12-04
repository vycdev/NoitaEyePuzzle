"""Exact within-packet shuffled calibration of the three-period spectral menu."""

import argparse
from collections import Counter
from fractions import Fraction
from pathlib import Path
from statistics import median
import time

import dose
import experiment as base
import roles
import spectral_roles

ARMS = ("phase", "history", "residue")
REFERENCES = 39
CPU_CAP = 18 * 60
BULK = base.BULK
RESULTS = base.RESULTS


def protocol_hash():
    section = base.NOTE.read_text().split("### Follow-up F", 1)[1]
    return base.sha(section.split("\n## Results\n", 1)[0].split("\n### Follow-up", 1)[0].encode())


def stage(lang, part):
    return BULK / f"conditional_{lang}_{part}.json"


def seal_path(lang):
    return RESULTS / f"CONDITIONAL_{lang}_SEAL.json"


def generate(lang):
    begin, clock = base.utc(), time.perf_counter()
    base.BODY_CAP = dose.CAP
    path = base.LANGUAGES[lang][0]
    poem = base.parse_source(lang, path.read_bytes())
    rows = []
    for period in roles.PERIODS:
        for number in range(1, base.PACKETS_PER_PERIOD + 1):
            packets, truth = base.build_trio(
                poem, base.NAMES[16:], period, lang, number, "conditional-blind", blocks=16, arms=ARMS[:2],
            )
            if packets is not None:
                residue_packet, residue_truth = dose.residue_arm(
                    packets["phase"], truth["phase"], truth["history"], period, lang, number, "conditional-blind",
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
                packet, source = dose.dose_packet(16, packets[arm], full_truth, lang)
                rows.append((packet, {**info, **full_truth, "retained_source": source}))
    base.rng_for("conditional-blind", lang, "opaque-order").shuffle(rows)
    inputs, answers = {}, {}
    for i, (packet, truth) in enumerate(rows, 1):
        inputs[f"N{i:03}"], answers[f"N{i:03}"] = packet, truth
    receipt = {
        "start_utc": begin, "end_utc": base.utc(), "seconds": time.perf_counter() - clock,
        "protocol_sha256": protocol_hash(), "inputs": base.write(stage(lang, "inputs"), inputs),
        "answers": base.write(stage(lang, "answers"), answers), "initial_packets": len(inputs),
        "generation_caps": sum(value is None for value in inputs.values()),
    }
    base.write(stage(lang, "generation"), receipt)
    print(lang, "conditional packets generated", receipt, flush=True)


def shuffle_packet(packet, seed, deadline):
    rng = base.rng_for(*seed)
    cipher = []
    maximum = 0
    for body in packet["bodies"]:
        if time.process_time() >= deadline:
            return None, "CPU budget"
        residues = [body[start or 8:len(body) - 1:8] for start in range(8)]
        for attempt in range(1, dose.CAP + 1):
            result = body[:]
            for residue, values in enumerate(residues):
                result[residue or 8:len(body) - 1:8] = rng.sample(values, len(values))
            if base.no_doubles(result):
                break
        else:
            return None, "reference shuffle cap"
        maximum = max(maximum, attempt)
        for residue in range(8):
            assert Counter(body[residue::8]) == Counter(result[residue::8])
        assert body[0] == result[0] and body[-1] == result[-1]
        cipher.append(result)
    return {**packet, "bodies": cipher}, maximum


def menu_scores(fits):
    return {period: info["score"] for period, info in fits.items() if info.get("eligible", 0) >= 12}


def rank_rows(variants):
    common = list(variants[0])
    if not common:
        return {"medians": {}, "winners": [], "centered_maximum": None, "tail_count": None}
    columns = {p: [Fraction(row[p]) for row in variants] for p in common}
    centers = {p: median(values) for p, values in columns.items()}
    ranked = [{p: Fraction(row[p]) - centers[p] for p in common} for row in variants]
    maxima = [max(row.values()) for row in ranked]
    observed = maxima[0]
    return {
        "medians": {p: str(center) for p, center in centers.items()},
        "winners": [int(p) for p in common if ranked[0][p] == observed],
        "centered_maximum": str(observed),
        "tail_count": sum(value >= observed for value in maxima),
    }


def compare(packet, lang, key, deadline):
    observed = spectral_roles.infer(packet)
    if any("incomplete" in row for row in observed.values()):
        return {"issue": "spectral fit incomplete", "observed": observed}
    phase_sets = {
        p: tuple(tuple(info["eligible"]) for info in row["phases"]) for p, row in observed.items()
    }
    variants = [menu_scores(observed)]
    hashes, maximum_attempts = [], 0
    for replicate in range(1, REFERENCES + 1):
        shuffled, attempts = shuffle_packet(packet, ("conditional-blind", lang, key, "reference", replicate), deadline)
        if shuffled is None or time.process_time() >= deadline:
            return {"issue": attempts if shuffled is None else "CPU budget",
                    "references_done": replicate - 1, "observed": observed}
        fits = spectral_roles.infer(shuffled)
        if any("incomplete" in row for row in fits.values()):
            return {"issue": "reference fit incomplete", "references_done": replicate - 1, "observed": observed}
        assert phase_sets == {p: tuple(tuple(info["eligible"]) for info in row["phases"]) for p, row in fits.items()}
        variants.append(menu_scores(fits))
        hashes.append(base.sha(b"".join(map(bytes, shuffled["bodies"]))))
        maximum_attempts = max(maximum_attempts, attempts)
    return {"observed": observed, "variants": variants, "reference_hashes": hashes,
            "max_reference_attempts": maximum_attempts, **rank_rows(variants)}


def fit(lang):
    begin, clock, cpu = base.utc(), time.perf_counter(), time.process_time()
    deadline = cpu + CPU_CAP
    generation = base.load(stage(lang, "generation"))
    data = stage(lang, "inputs").read_bytes()
    assert generation["inputs"] == base.sha(data)
    packets = base.load(stage(lang, "inputs"))
    outputs = {}
    for i, (key, packet) in enumerate(packets.items(), 1):
        if packet is None:
            outputs[key] = {"issue": "generation cap"}
        elif time.process_time() >= deadline:
            outputs[key] = {"issue": "CPU budget before packet"}
        else:
            outputs[key] = compare(packet, lang, key, deadline)
        if i % 8 == 0:
            print(lang, i, "conditional packets", round(time.process_time() - cpu, 2), "CPU seconds", flush=True)
    predictors = ("conditional.py", "spectral_roles.py", "roles.py", "dose.py", "experiment.py")
    seal = {
        "start_utc": begin, "end_utc": base.utc(), "seconds": time.perf_counter() - clock,
        "cpu_used": time.process_time() - cpu, "cpu_cap": CPU_CAP, "generation": generation,
        "predictors": {name: base.sha((Path(__file__).parent / name).read_bytes()) for name in predictors},
        "predictions": base.write(stage(lang, "predictions"), outputs),
        "incomplete": dict(Counter(row["issue"] for row in outputs.values() if "issue" in row)),
    }
    base.write(seal_path(lang), seal)
    print(lang, "conditional sealed", seal["predictions"], seal["incomplete"], flush=True)


def reveal(lang):
    for language in base.LANGUAGES:
        assert base.load(seal_path(language))["generation"]["protocol_sha256"] == protocol_hash()
    seal = base.load(seal_path(lang))
    hashes = {**seal["generation"], "predictions": seal["predictions"]}
    data = []
    for part in ("inputs", "answers", "predictions"):
        path = stage(lang, part)
        assert base.sha(path.read_bytes()) == hashes[part]
        data.append(base.load(path))
    return data


def grade():
    begin, clock = base.utc(), time.perf_counter()
    cases, totals = {}, {}
    for lang in base.LANGUAGES:
        inputs, truth, outputs = reveal(lang)
        cases[lang] = {}
        for key, row in truth.items():
            packet = inputs[key]
            period = row["period"]
            estimate = outputs[key]
            observed = estimate.get("observed")
            at_true = observed.get(str(period)) if observed else None
            ba = (roles.accuracy(packet, row["retained_source"], at_true, period, base.vowel_ranks(lang))
                  if at_true and "phases" in at_true else None)
            qualifies = ba is not None and Fraction(ba["mean"]) >= Fraction(7, 10)
            summary = {"period": period, "trio": row["trio"], "arm": row["arm"],
                       "ba": ba["mean"] if ba else None, "ba70": qualifies}
            if "issue" in estimate:
                cases[lang][key] = {**summary, "issue": estimate["issue"]}
                continue
            winners = estimate["winners"]
            tail = estimate["tail_count"]
            flag = len(winners) == 1 and tail is not None and tail <= 2
            credit = row["arm"] == "phase" and winners == [period] and flag and qualifies
            cases[lang][key] = {**summary, "winners": winners, "tail_count": tail,
                                "observed": estimate["variants"][0], "medians": estimate["medians"],
                                "flags": flag, "credit": credit, "max_reference_attempts": estimate["max_reference_attempts"]}
        totals[lang] = {}
        for arm in ARMS:
            rows = [r for r in cases[lang].values() if r["arm"] == arm]
            totals[lang][arm] = {
                "n": len(rows), "completed": sum("issue" not in row for row in rows),
                "ba70": sum(row["ba70"] for row in rows),
                "unique_true": sum(row.get("winners") == [row["period"]] for row in rows),
                "flags": sum(row.get("flags", False) for row in rows),
                "credit": sum(row.get("credit", False) for row in rows),
            }
    receipt = {"start_utc": begin, "end_utc": base.utc(), "seconds": time.perf_counter() - clock,
               "summary": totals, "cases": cases}
    base.write(RESULTS / "CONDITIONAL.json", receipt)
    print("conditional estimates", totals, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("generate", "fit", "grade"))
    parser.add_argument("language", nargs="?", choices=("EN", "FI"))
    args = parser.parse_args()
    if args.step == "grade":
        grade()
    else:
        {"generate": generate, "fit": fit}[args.step](args.language)
