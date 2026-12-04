"""Generate, fit, seal, and grade W228's explicitly separated synthetic cohorts."""

import argparse
from collections import Counter
from fractions import Fraction
from pathlib import Path
import json
import random
import sys
import time
import unicodedata

from roles import LABELS, PERIODS, accuracy, infer, maximum

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W062"))
from phase_lag import (  # noqa: E402
    LENGTHS, RUNES, SOURCE, Unavailable, autokey_encode, new_window, no_doubles,
    read_runes, sha, utc,
)
from finnish_transfer import FINNISH, HEADING  # noqa: E402

NOTE = ROOT / "notes/work/WORK_W228.md"
BULK = ROOT / "generated/work_W228"
RESULTS = ROOT / "results/work/W228"
SCRIPT = Path(__file__).resolve().parent
LANGUAGES = {
    "EN": (SOURCE, "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "AEIOU"),
    "FI": (FINNISH, "ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖ", "AEIOUYÄÖ"),
}
NAMES = [name for band in RUNES.values() for name in band]
ARMS = ("phase", "history", "order")
CONTROLS = ARMS[1:]
PACKETS_PER_PERIOD = 8
BODY_CAP = 512
SEED = "W228|20261204023900"


def protocol_hash():
    section = NOTE.read_text().split("## Test as fixed before running\n", 1)[1]
    return sha(section.split("\n## What was run\n", 1)[0].encode())


def write(path, fields):
    blob = (json.dumps(fields, separators=(",", ":"), ensure_ascii=False) + "\n").encode()
    with path.open("xb") as file:
        file.write(blob)
    return sha(blob)


def load(path):
    return json.loads(path.read_bytes())


def rng_for(*parts):
    return random.Random("|".join(map(str, (SEED, *parts))))


def parse_source(language, raw):
    if language == "EN":
        return read_runes(raw)
    alphabet = LANGUAGES[language][1]
    letter_ranks = {letter: i for i, letter in enumerate(alphabet)}
    text = unicodedata.normalize("NFC", raw.decode("utf-8-sig"))
    runes = []
    for line in text.splitlines():
        if line.startswith("*** END OF THE PROJECT GUTENBERG EBOOK"):
            break
        if HEADING.fullmatch(line):
            runes.append(bytearray())
        elif runes:
            runes[-1].extend(letter_ranks[c] for c in line.upper() if c in letter_ranks)
    assert len(runes) == len(NAMES)
    return dict(zip(NAMES, map(bytes, runes)))


def phase_encode(plain, charts):
    return bytes(charts[index % len(charts)][letter] for index, letter in enumerate(plain))


def book(rng, size):
    return [rng.sample(range(LABELS), LABELS) for _ in range(size)]


def vowel_ranks(language):
    _, alphabet, vowels = LANGUAGES[language]
    return {alphabet.index(vowel) for vowel in vowels}


def nominate(incoming_plain, incoming_cipher, period, vowels):
    counts = [Counter() for _ in range(period)]
    first = [{} for _ in range(period)]
    for plain, cipher in zip(incoming_plain, incoming_cipher):
        for index in range(1, len(plain)):
            letter = plain[index]
            if letter in vowels:
                phase = index % period
                counts[phase][letter] += 1
                first[phase].setdefault(letter, cipher[index])
    return [
        first[phase][min(counts[phase], key=lambda letter: (-counts[phase][letter], letter))]
        if counts[phase] else None
        for phase in range(period)
    ]


def packet_from_blocks(blocks, language):
    ordered = [row for view in range(3) for block in blocks for row in block[view * 3:view * 3 + 3]]
    source, cipher = zip(*((row["source"], row["cipher"]) for row in ordered))
    incoming_end = len(blocks) * 3
    return {
        "bodies": [list(body) for body in cipher], "split": [incoming_end, 2 * incoming_end],
        "anchors": {
            str(period): nominate(source[:incoming_end], cipher[:incoming_end], period, vowel_ranks(language))
            for period in PERIODS
        },
    }, {
        "source": [list(body) for body in source],
        "bodies": [{key: value for key, value in row.items() if key not in ("source", "cipher")}
                   for row in ordered],
    }


def build_trio(verses, names, period, language, number, namespace, blocks=1, arms=ARMS):
    def rng(purpose):
        return rng_for(namespace, language, period, number, purpose)

    phase_book = book(rng("phase-chart"), period)
    chart_book = {"phase": phase_book}
    if "history" in arms:
        chart_book["history"] = book(rng("history-chart"), LABELS)
    if "order" in arms:
        chart_book["order"] = phase_book
    windows_rng, history_rng, shuffle_rng = map(rng, ("windows", "history", "order"))
    accepted = []
    grouped = {arm: [[] for _ in range(blocks)] for arm in arms}
    for block in range(blocks):
        for body_index, length in enumerate(LENGTHS):
            used = set()
            common = {"block": block, "body": body_index}
            try:
                for proposal in range(1, BODY_CAP + 1):
                    window = new_window(verses, names, length, accepted, used, windows_rng)
                    used.add(window)
                    rune, lower, upper = window
                    plain = verses[rune][lower:upper]
                    phase_cipher = phase_encode(plain, phase_book)
                    if "history" in arms:
                        history = [history_rng.randrange(LABELS) for _ in range(period)]
                        history_cipher = bytes(autokey_encode(plain, chart_book["history"], history))
                        history_ok = no_doubles(history_cipher)
                    else:
                        history_ok = True
                    if no_doubles(phase_cipher) and history_ok:
                        break
                else:
                    raise Unavailable("joint no-double proposal cap")
                accepted.append(window)
                common.update({"window": window, "proposals": proposal})
                grouped["phase"][block].append({**common, "source": plain, "cipher": phase_cipher})
                if "history" in arms:
                    grouped["history"][block].append({
                        **common, "source": plain, "cipher": history_cipher, "history": history,
                    })
                if "order" in arms:
                    for tries in range(1, BODY_CAP + 1):
                        shuffled = bytes(shuffle_rng.sample(plain, len(plain)))
                        order_cipher = phase_encode(shuffled, phase_book)
                        if no_doubles(order_cipher):
                            grouped["order"][block].append({
                                **common, "source": shuffled, "cipher": order_cipher, "shuffles": tries,
                            })
                            break
                    else:
                        raise Unavailable("exact unigram shuffle proposal cap")
            except Unavailable as issue:
                return None, {"issue": str(issue), "where": common}
    packets, truth = {}, {}
    for arm, draws in grouped.items():
        packets[arm], truth[arm] = packet_from_blocks(draws, language)
        truth[arm]["charts"] = chart_book[arm]
    return packets, truth


def stage(name, suffix):
    return BULK / f"{name}_{suffix}.json"


def generate(name):
    if name == "blind":
        cutoff = load(RESULTS / "CUTOFF.json")
        assert cutoff["protocol_sha256"] == protocol_hash()
    started, clock = utc(), time.perf_counter()
    packets = []
    sources = {}
    names = NAMES[:16] if name == "development" else NAMES[16:]
    for language, (path, _, _) in LANGUAGES.items():
        raw = path.read_bytes()
        sources[language] = {
            "path": str(path.relative_to(ROOT)), "bytes": len(raw), "sha256": sha(raw),
        }
        poems = parse_source(language, raw)
        assert list(poems) == NAMES
        for period in PERIODS:
            for number in range(1, PACKETS_PER_PERIOD + 1):
                inputs, answers = build_trio(poems, names, period, language, number, name)
                for arm in ARMS:
                    truth = {"language": language, "period": period, "trio": number, "arm": arm}
                    packet = None
                    if inputs is None:
                        truth.update(answers)
                    else:
                        truth.update(answers[arm])
                        packet = inputs[arm]
                    packets.append((packet, truth))
    rng_for(name, "opaque-order").shuffle(packets)
    inputs, answers = {}, {}
    for i, (packet, truth) in enumerate(packets, 1):
        key = f"P{i:03}"
        inputs[key], answers[key] = packet, truth
    truth_hash = write(stage(name, "answers"), answers)
    packet_hash = write(stage(name, "inputs"), inputs)
    receipt = {
        "start_utc": started, "end_utc": utc(), "elapsed_seconds": time.perf_counter() - clock,
        "protocol_sha256": protocol_hash(), "source": sources, "runes": names, "lengths": LENGTHS,
        "trios": len(inputs) // len(ARMS), "packets": len(inputs),
        "caps": sum(value is None for value in inputs.values()),
        "input_sha256": packet_hash, "answer_sha256": truth_hash,
    }
    write(stage(name, "generation"), receipt)
    print(name, "generated", receipt, flush=True)


def fit(name):
    started, clock = utc(), time.perf_counter()
    receipt = load(stage(name, "generation"))
    data = stage(name, "inputs").read_bytes()
    assert receipt["input_sha256"] == sha(data)
    packets = json.loads(data)
    fitted = {key: infer(packet) if packet is not None else None for key, packet in packets.items()}
    prediction_sha = write(stage(name, "predictions"), fitted)
    seal = {
        "start_utc": started, "end_utc": utc(), "elapsed_seconds": time.perf_counter() - clock,
        "packets": len(packets), "protocol_sha256": protocol_hash(),
        "predictions_sha256": prediction_sha, "input_sha256": receipt["input_sha256"],
        "generator_answer_commitment": receipt["answer_sha256"],
        "experiment_sha256": sha(Path(__file__).read_bytes()), "roles_sha256": sha((SCRIPT / "roles.py").read_bytes()),
    }
    write(RESULTS / ("DEVELOPMENT_SEAL.json" if name == "development" else "BLIND_SEAL.json"), seal)
    print(name, "sealed", seal, flush=True)


def reveal(name):
    seal_path = RESULTS / ("DEVELOPMENT_SEAL.json" if name == "development" else "BLIND_SEAL.json")
    seal = load(seal_path)
    assert seal["protocol_sha256"] == protocol_hash()
    expected = {"answers": "generator_answer_commitment", "predictions": "predictions_sha256",
                "inputs": "input_sha256"}
    files = []
    for kind, field in expected.items():
        data = stage(name, kind).read_bytes()
        assert sha(data) == seal[field]
        files.append(json.loads(data))
    return files


def calibrate():
    answers, predictions, _ = reveal("development")
    groups = {f"{lang}_{arm}": [] for lang in LANGUAGES for arm in CONTROLS}
    missing_groups = dict.fromkeys(groups, 0)
    for key, truth in answers.items():
        if truth["arm"] not in CONTROLS:
            continue
        group = f'{truth["language"]}_{truth["arm"]}'
        maximum_score, _ = maximum(predictions[key] or {})
        missing_groups[group] += maximum_score is None
        groups[group].append(maximum_score if maximum_score is not None else Fraction(-1))
    quantiles = {}
    for group, values in groups.items():
        size = len(values)
        assert size == len(PERIODS) * PACKETS_PER_PERIOD
        quantiles[group] = sorted(values)[(95 * size + 99) // 100 - 1]
    receipt = {
        "frozen_utc": utc(), "protocol_sha256": protocol_hash(),
        "development_seal_sha256": sha((RESULTS / "DEVELOPMENT_SEAL.json").read_bytes()),
        "menu": PERIODS, "group_maxima": {key: list(map(str, values)) for key, values in groups.items()},
        "missing": missing_groups, "quantiles": {key: str(value) for key, value in quantiles.items()},
        "cutoff_strictly_greater_than": str(max(quantiles.values())),
    }
    write(RESULTS / "CUTOFF.json", receipt)
    print("numeric cutoff", receipt["cutoff_strictly_greater_than"], flush=True)


def grade():
    started, clock = utc(), time.perf_counter()
    cutoff = Fraction(load(RESULTS / "CUTOFF.json")["cutoff_strictly_greater_than"])
    answers, predictions, packets = reveal("blind")
    cases = {}
    for key, truth in answers.items():
        row = {field: truth[field] for field in ("language", "period", "trio", "arm")}
        fitted = predictions[key]
        if fitted is None:
            cases[key] = {**row, "issue": truth["issue"], "where": truth["where"]}
            continue
        score, winners = maximum(fitted)
        period = truth["period"]
        at_period = fitted[str(period)]
        unique = len(winners) == 1
        bins = fitted[str(winners[0])]["eligible"] if unique else 0
        flag = unique and bins >= 12 and score > cutoff
        ba = (accuracy(packets[key], truth["source"], at_period, period, vowel_ranks(truth["language"]))
              if "phases" in at_period else None)
        credit = (truth["arm"] == "phase" and winners == [period]
                  and at_period["eligible"] >= 12 and ba is not None and Fraction(ba["mean"]) >= Fraction(7, 10))
        cases[key] = {
            **row, "scores": {p: {k: v for k, v in fit.items() if k != "phases"} for p, fit in fitted.items()},
            "winners": winners, "flag": flag, "credit": credit, "accuracy_at_true_period": ba,
            "max_source_proposals": max(body["proposals"] for body in truth["bodies"]),
            "max_shuffle_proposals": max((body.get("shuffles", 0) for body in truth["bodies"]), default=0),
        }
    summary = {}
    for language in LANGUAGES:
        summary[language] = {}
        for arm in ARMS:
            rows = [row for row in cases.values() if row["language"] == language and row["arm"] == arm]
            summary[language][arm] = {
                "total": len(rows), "caps": sum("issue" in row for row in rows),
                "fit_caps": sum(any("incomplete" in p for p in row.get("scores", {}).values()) for row in rows),
                "flags": sum(row.get("flag", False) for row in rows),
                "credits": sum(row.get("credit", False) for row in rows),
                "credited_flags": sum(row.get("credit", False) and row.get("flag", False) for row in rows),
                "unique_true": sum(row.get("winners") == [row["period"]] for row in rows),
            }
    write(RESULTS / "BLIND.json", {
        "start_utc": started, "end_utc": utc(), "elapsed_seconds": time.perf_counter() - clock,
        "cutoff": str(cutoff), "summary": summary, "cases": cases,
    })
    print("blind grading", summary, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("generate", "fit", "calibrate", "grade"))
    parser.add_argument("cohort", nargs="?", choices=("development", "blind"))
    options = parser.parse_args()
    if options.action in ("generate", "fit"):
        if options.cohort is None:
            parser.error("generate and fit require a cohort")
        {"generate": generate, "fit": fit}[options.action](options.cohort)
    else:
        if options.cohort is not None:
            parser.error("calibrate and grade take no cohort")
        {"calibrate": calibrate, "grade": grade}[options.action]()


if __name__ == "__main__":
    main()
