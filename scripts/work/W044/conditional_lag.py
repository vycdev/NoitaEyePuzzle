"""W044's planted conditional-collision screen and gated, score-only Eye check."""

import argparse
from collections import Counter
import csv
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import random
import re
import subprocess
import sys
import time


ROOT = Path(__file__).resolve().parents[3]
NOTE = ROOT / "notes/work/WORK_W044.md"
SOURCE = ROOT / "data/reference_texts/kalevala_english_pg5186.txt"
RESULTS = ROOT / "results/work/W044"
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
LAGS = range(2, 11)
SIGNS = range(83)
SHUFFLES = 199
BODY_CAP = 256
SHUFFLE_CAP = 10_000
RUNES = {
    2: ("I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI").split(),
    4: ("XVII XVIII XIX XX XXI XXII XXIII XXIV XXV XXVI XXVII XXVIII XXIX XXX XXXI XXXII").split(),
    8: ("XXXIII XXXIV XXXV XXXVI XXXVII XXXVIII XXXIX XL XLI XLII XLIII XLIV XLV XLVI XLVII XLVIII XLIX L").split(),
}


class Unavailable(Exception):
    pass


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def protocol_hashes():
    protocol = NOTE.read_text().split("## Test as fixed before running\n")[1].split("\n## What was run\n")[0]
    return {"protocol_sha256": sha(protocol.encode()), "script_sha256": sha(Path(__file__).read_bytes())}


def rng_for(*parts):
    return random.Random("|".join(map(str, ("W044", 20261203091230, *parts))))


def read_runes(source):
    poem = source.decode("utf-8-sig").split("\nEPILOGUE", 1)[0].split("\r\nEPILOGUE", 1)[0]
    sections = re.split(r"(?m)^RUNE ([IVXL]+)\.[ \t]*\r?$", poem)
    assert sections[1::2] == sum(RUNES.values(), [])
    poems = {}
    for name, section in zip(sections[1::2], sections[2::2]):
        title, _, verse = section.lstrip().partition("\n")
        assert title.strip() and verse.strip()
        letters = re.sub("[^A-Za-z]", "", verse).upper()
        poems[name] = bytes(ord(letter) - ord("A") for letter in letters)
    return poems


def choose_windows(poems, names, rng):
    sources = []
    windows = []
    for n in LENGTHS:
        counts = [len(poems[name]) - n + 1 for name in names]
        assert min(counts) > 0
        while True:
            start = rng.randrange(sum(counts))
            for name, count in zip(names, counts):
                if start < count:
                    break
                start -= count
            if all(name != rune or start + n <= lo or hi <= start for rune, lo, hi in windows):
                break
        windows.append((name, start, start + n))
        sources.append(poems[name][start:start + n])
    return sources, windows


def no_doubles(seq):
    return all(a != b for a, b in zip(seq, seq[1:]))


def draw_histories(lag, rng):
    for _ in range(BODY_CAP):
        yield tuple(rng.randrange(len(SIGNS)) for _ in range(lag))


def draw_shifts(n, rng):
    yield 0
    yield from rng.sample(range(1, n), min(n - 1, BODY_CAP - 1))


def autokey_encode(source, charts, history):
    out = list(history)
    for t, letter in enumerate(source):
        out.append(charts[out[t]][letter])
    return out[len(history):]


def build_packet(sources, lag, arm, rng):
    feedback = arm == "autokey"
    charts = [rng.sample(SIGNS, len(SIGNS)) for _ in range(len(SIGNS) if feedback else lag)]
    assert all(sorted(chart) == list(SIGNS) for chart in charts)
    encoded = []
    bodies = []
    for body, source in enumerate(sources, start=1):
        draws = draw_histories(lag, rng) if feedback else draw_shifts(len(source), rng)
        for attempts, setting in enumerate(draws, start=1):
            plaintext = source if feedback else source[setting:] + source[:setting]
            if feedback:
                out = autokey_encode(plaintext, charts, setting)
                conditioners = [*setting, *out][:len(out)]
            else:
                conditioners = [t % lag for t in range(len(plaintext))]
                out = [charts[c][letter] for c, letter in zip(conditioners, plaintext)]
            if no_doubles(out):
                decoded = bytes(charts[c].index(glyph) for c, glyph in zip(conditioners, out))
                reencoded = [charts[c][letter] for c, letter in zip(conditioners, decoded)]
                assert decoded == plaintext and reencoded == out
                encoded.append(out)
                coordinate = "virtual_history" if feedback else "cyclic_shift"
                bodies.append({"body": body, "attempts": attempts, coordinate: setting, "sha256": sha(bytes(out))})
                break
        else:
            bodies.append({"body": body, "attempts": attempts, "status": "UNCLEAR"})
    return encoded, {"key_sha256": sha(b"".join(map(bytes, charts))), "bodies": bodies}


def dot(left, right):
    return sum(count * right.get(label, 0) for label, count in left.items())


def scores(packet, verify=False):
    output = {}
    for lag in LAGS:
        train, test = [
            [(prior, current) for seq in group for prior, current in zip(seq, seq[lag:])]
            for group in (packet[:6], packet[6:])
        ]
        joint = dot(Counter(train), Counter(test))
        conditional = dot(Counter(a for a, _ in train), Counter(a for a, _ in test))
        same = dot(Counter(b for _, b in train), Counter(b for _, b in test))
        total = len(train) * len(test)
        if verify:
            replay_joint = replay_conditional = replay_same = replay_total = 0
            for prior, current in train:
                for other_prior, other_current in test:
                    replay_total += 1
                    replay_same += current == other_current
                    if prior == other_prior:
                        replay_conditional += 1
                        replay_joint += current == other_current
            assert (joint, conditional, same, total) == (replay_joint, replay_conditional, replay_same, replay_total)
        if conditional == 0:
            raise Unavailable(f"Zero conditional denominator at lag {lag}")
        output[lag] = (joint, conditional, same, total)
    return output


def excess(counts):
    joint, conditional, same, total = counts
    return Fraction(joint, conditional) - Fraction(same, total)


def shuffle_body(seq, rng):
    out = seq.copy()
    for attempts in range(1, SHUFFLE_CAP + 1):
        rng.shuffle(out)
        if no_doubles(out):
            assert Counter(out) == Counter(seq)
            return out, attempts
    raise Unavailable(f"Body histogram shuffle capped after {SHUFFLE_CAP} attempts")


def compare(packet, rng, planted_lag=None):
    observed = scores(packet, verify=True)
    values = {lag: excess(counts) for lag, counts in observed.items()}
    maximum = max(values.values())
    top = [lag for lag, value in values.items() if value == maximum]
    threshold = values[planted_lag] if planted_lag is not None else maximum
    null_maxima = []
    shuffle_attempts = []
    for _ in range(SHUFFLES):
        shuffled, attempts = zip(*(shuffle_body(seq, rng) for seq in packet))
        shuffle_attempts.extend(attempts)
        null_maxima.append(max(map(excess, scores(shuffled).values())))
    tail_count = sum(value >= threshold for value in null_maxima)
    return {
        "observed": observed, "top_lags": top, "tail_lag": planted_lag,
        "null_ge": tail_count, "p_menu": (1 + tail_count) / (1 + SHUFFLES),
        "null_maxima": [str(value) for value in null_maxima],
        "shuffle_body_attempts": {"sum": sum(shuffle_attempts), "max": max(shuffle_attempts)},
    }


def try_compare(packet, rng, planted_lag=None):
    if len(packet) != len(LENGTHS):
        return {"status": "UNCLEAR", "reason": "At least one encoder body capped"}
    try:
        return {"status": "complete", **compare(packet, rng, planted_lag)}
    except Unavailable as issue:
        return {"status": "UNCLEAR", "reason": str(issue)}


def qualification(packets):
    qualifiers = flags = missing = 0
    for packet in packets:
        plant = packet["autokey"]["comparison"]
        phase = packet["phase"]["comparison"]
        qualifiers += plant.get("top_lags") == [packet["lag"]] and plant["p_menu"] <= .05
        if phase["status"] == "complete":
            flags += phase["p_menu"] <= .05
        else:
            missing += 1
    return {"plant_passes": qualifiers, "phase_flags": flags, "phase_missing": missing,
            "qualified": qualifiers >= 9 and flags + missing <= 1}


def write_receipt(name, receipt):
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / name).write_text(json.dumps(receipt, indent=2) + "\n")


def synthetic():
    start = utc()
    clock = time.perf_counter()
    hashes = protocol_hashes()
    source = SOURCE.read_bytes()
    poems = read_runes(source)
    packets = []
    for lag, runes in RUNES.items():
        for number in range(1, 5):
            sources, windows = choose_windows(poems, runes, rng_for(lag, number, "source"))
            packet = {"lag": lag, "number": number, "windows": windows,
                      "source_sha256": [sha(body) for body in sources]}
            for arm in ("autokey", "phase"):
                encoded, receipt = build_packet(sources, lag, arm, rng_for(lag, number, arm))
                receipt["comparison"] = try_compare(
                    encoded, rng_for(lag, number, arm, "shuffle"), lag if arm == "autokey" else None
                )
                packet[arm] = receipt
            packets.append(packet)
    outcome = qualification(packets)
    write_receipt("SYNTHETIC.json", {
        "start_utc": start, "end_utc": utc(), "elapsed_seconds": time.perf_counter() - clock,
        "python": sys.version.split()[0], "source_sha256": sha(source), **hashes,
        "runic_letter_counts": {name: len(verse) for name, verse in poems.items()},
        "lengths": LENGTHS, "lag_menu": list(LAGS), "shuffles_per_complete_packet": SHUFFLES,
        "score_counts_order": ["joint_matches", "same_conditioner_pairs", "same_output_pairs", "all_pairs"],
        "packets": packets, "qualification": outcome,
    })
    print(json.dumps(outcome))


def read_eye_packet():
    sys.path.insert(0, str(ROOT / "scripts"))
    from corpus import NAMES, load

    messages = load()
    csv_path = ROOT / "data/derived/trigrams.csv"
    rows = {name: [] for name in NAMES}
    with csv_path.open(newline="") as handle:
        for row in csv.DictReader(handle):
            body = rows[row["message"]]
            assert int(row["index"]) == len(body)
            body.append(int(row["value"]))
    assert all(rows[name] == messages[name]["values"] and rows[name][0] == 66 for name in NAMES)
    packet = [rows[name][1:] for name in NAMES]
    assert tuple(map(len, packet)) == LENGTHS
    assert all(no_doubles(seq) and all(glyph in SIGNS for glyph in seq) for seq in packet)
    return packet


def eyes():
    synthetic_receipt = json.loads((RESULTS / "SYNTHETIC.json").read_text())
    hashes = protocol_hashes()
    if (any(synthetic_receipt.get(name) != digest for name, digest in hashes.items())
            or not qualification(synthetic_receipt["packets"])["qualified"]):
        raise SystemExit("Synthetic qualification absent for this protocol and script. Eye files unopened.")
    start = utc()
    clock = time.perf_counter()
    packet = read_eye_packet()
    outcome = try_compare(packet, rng_for("eyes", "shuffle"))
    write_receipt("EYES.json", {
        "start_utc": start, "end_utc": utc(), "elapsed_seconds": time.perf_counter() - clock,
        **hashes, "body_sha256": [sha(bytes(seq)) for seq in packet], "comparison": outcome,
    })
    print(json.dumps({key: value for key, value in outcome.items() if key != "null_maxima"}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("synthetic", "eyes"))
    args = parser.parse_args()
    {"synthetic": synthetic, "eyes": eyes}[args.stage]()
