"""Reconstruct the base receipt, including every shuffle stream and rank."""

from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path
import random
import re
import time

from phase_lag import NOTE, RESULTS, SOURCE, replay_menu, utc

MODULUS = 8
INPUT = RESULTS / "BASE.json"


def digest(data):
    return sha256(data).hexdigest()


def read_verse(data):
    runes = {}
    current = None
    take_title = False
    for line in data.decode("utf-8-sig").splitlines():
        if line == "EPILOGUE":
            break
        heading = re.fullmatch(r"RUNE ([IVXL]+)\.[ \t]*", line)
        if heading:
            current = heading[1]
            runes[current] = bytearray()
            take_title = True
        elif current and line.strip():
            if take_title:
                take_title = False
            else:
                runes[current].extend(ord(c.upper()) - 65 for c in line if c.isascii() and c.isalpha())
    return runes


def chart_rng(purpose, period, number):
    return random.Random(f"W062|20261203094245|{purpose}|{period}|{number}")


def forward(pair, arm, runes):
    record = pair[arm]
    period, number = pair["period"], pair["number"]
    rng = chart_rng(arm, period, number)
    charts = [bytes(rng.sample(range(83), 83)) for _ in range(83 if arm == "feedback" else period)]
    assert digest(b"".join(charts)) == record["chart_sha256"]
    result = []
    cleartext = []
    for body in record["bodies"]:
        assert body["status"] == "complete"
        rune, lo, hi = body["window"]
        text = runes[rune][lo:hi]
        assert digest(text) == body["source_sha256"]
        encoded = bytearray()
        for pos, letter in enumerate(text):
            if arm == "phase":
                state = pos % period
            elif pos < period:
                state = body["history"][pos]
            else:
                state = encoded[pos - period]
            encoded.append(charts[state][letter])
        assert all(encoded[t] != encoded[t - 1] for t in range(1, len(encoded)))
        assert digest(encoded) == body["ciphertext_sha256"]
        result.append(bytes(encoded))
        cleartext.append(bytes(text))
    return result, cleartext


def rng_shuffle(body, rng):
    phase_lists = [list(body[r::MODULUS]) for r in range(MODULUS)]
    for proposal in range(1, 10_001):
        for lane in phase_lists:
            rng.shuffle(lane)
        candidate = bytes(phase_lists[t % MODULUS][t // MODULUS] for t in range(len(body)))
        if not any(candidate[t] == candidate[t - 1] for t in range(1, len(body))):
            for r in range(MODULUS):
                assert sorted(candidate[r::MODULUS]) == sorted(body[r::MODULUS])
            return candidate, proposal
    raise AssertionError("Replayed null exceeded its cap")


def score(counts):
    j, a, b, pairs = counts
    return Fraction(j * pairs - b * a, a * pairs)


def null_replay(pair, arm, packet):
    receipt = pair[arm]["comparison"]
    rng = chart_rng(f"{arm}-shuffle", pair["period"], pair["number"])
    sums = []
    distinct = set()
    stream = sha256()
    null_scores = []
    for _ in range(199):
        surrogate, attempts = zip(*(rng_shuffle(body, rng) for body in packet))
        raw = b"".join(surrogate)
        stream.update(raw)
        distinct.add(raw)
        sums.extend(attempts)
        null_scores.append(max(map(score, replay_menu(surrogate, MODULUS).values())))
    values = {int(lag): score(counts) for lag, counts in receipt["counts"].items()}
    assert max(values.values()) == values[receipt["top_lags"][0]]
    assert sorted(receipt["top_lags"]) == sorted(lag for lag, s in values.items()
                                                 if s == max(values.values()))
    threshold = values[pair["period"]] if arm == "feedback" else max(values.values())
    assert Fraction(receipt["tail_threshold"]) == threshold
    tail = sum(x >= threshold for x in null_scores)
    assert tail == receipt["null_ge"] and (tail + 1) / 200 == receipt["p_menu"]
    assert null_scores == list(map(Fraction, receipt["null_maxima"]))
    assert len(distinct) == receipt["distinct_nulls"] and len(distinct) >= 100
    assert stream.hexdigest() == receipt["null_stream_sha256"]
    assert sum(sums) == receipt["shuffle_attempts_sum"] and max(sums) == receipt["shuffle_attempts_max"]
    return len(null_scores), sum(sums), max(sums)


def tiny_sampler():
    body = (0, 1, 0, 2, 1, 2, 0, 2, 1)
    accepted = Counter()
    proposals = 0
    for buckets in product(*(permutations(body[residue::3]) for residue in range(3))):
        raw = tuple(buckets[t % 3][t // 3] for t in range(len(body)))
        proposals += 1
        if all(raw[t] != raw[t - 1] for t in range(1, len(raw))):
            accepted[raw] += 1
    assert proposals == 216 and len(accepted) > 1 and set(accepted.values()) == {4}
    return {"index_permutation_proposals": proposals, "distinct_accepted": len(accepted),
            "multiplicity_per_accepted_outcome": 4}


def main():
    start = utc()
    clock = time.perf_counter()
    input_bytes = INPUT.read_bytes()
    source = SOURCE.read_bytes()
    receipt = json.loads(input_bytes)
    protocol = NOTE.read_text().split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("\n## What was run\n", 1)[0]
    assert receipt["protocol_sha256"] == digest(protocol.encode())
    assert receipt["source_sha256"] == digest(source)
    assert receipt["script_sha256"] == digest(Path(__file__).with_name("phase_lag.py").read_bytes())
    runes = read_verse(source)
    assert len(runes) == 50
    verified = Counter()
    for pair in receipt["pairs"]:
        windows = []
        for a, b in zip(pair["feedback"]["bodies"], pair["phase"]["bodies"]):
            batch = [a["window"], b["window"]]
            for rune, lo, hi in batch:
                assert all(other != rune or end <= lo or hi <= begin
                           for other, begin, end in windows)
            windows.extend(batch)
        for arm in ("feedback", "phase"):
            packet, cleartext = forward(pair, arm, runes)
            comparison = pair[arm]["comparison"]
            verified["observed_bodies"] += len(packet)
            verified["observed_glyphs"] += sum(map(len, packet))
            actual = replay_menu(packet, MODULUS)
            assert actual == {int(d): tuple(c) for d, c in comparison["counts"].items()}
            if arm == "phase":
                assert actual == replay_menu(cleartext, MODULUS)
                verified["phase_source_equal_lag_scores"] += len(actual)
            size, attempts, worst = null_replay(pair, arm, packet)
            verified["null_packets"] += size
            verified["null_lag_scores"] += size * len(actual)
            verified["null_attempts"] += attempts
            verified["max_null_attempts"] = max(verified["max_null_attempts"], worst)
        print("replayed", pair["period"], pair["number"], flush=True)
    data = {"start_utc": start, "end_utc": utc(),
            "elapsed_seconds": time.perf_counter() - clock,
            "base_sha256": digest(input_bytes),
            "script_sha256": digest(Path(__file__).read_bytes()),
            **verified, "tiny_multiset": tiny_sampler()}
    (RESULTS / "BASE_AUDIT.json").write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps(data), flush=True)


if __name__ == "__main__":
    main()
