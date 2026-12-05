"""Compare exact clock collision forecasts under two training-only source laws."""

import hashlib
import json
import random
import time
from collections import Counter
from itertools import product
from math import fsum, prod

from dynamics import INVENTORY, PERIOD, clock_updates, collision_table
from followup import CALIBRATION, LENGTHS, SOURCES, normalized_reference, payload_doubles
from replay import Rotation
from trial import ALPHABET, NOTE, RESULTS, dated, write_json


SEED = 2026120334205
RANKS = tuple(range(30))


def normalize(values):
    total = sum(values)
    return tuple(value / total for value in values)


def propagate(vector, law, forbidden=None):
    return tuple(
        fsum(vector[p] * row[r] for p, row in enumerate(law) if forbidden is None or forbidden[p] != r)
        for r in range(len(law))
    )


def stationary(law, initial):
    for step in range(1, 10001):
        following = normalize(propagate(initial, law))
        if max(abs(a - b) for a, b in zip(initial, following)) <= 1e-14:
            return following, step
        initial = following
    raise RuntimeError("Stationary calculation exceeded the fixed iteration bound")


def train_and_sample(source, header, prior, master_rng):
    text, pin = normalized_reference(source, header)
    assert pin["input"] == prior["input"]
    width = sum(LENGTHS)
    candidates = sorted(set(range(len(text) // width)) - set(prior["tiles"]))
    draw_seed, shuffle_seed = (master_rng.getrandbits(64) for _ in range(2))
    chosen = random.Random(draw_seed).sample(candidates, 64)
    lookup = {letter: rank for rank, letter in enumerate(ALPHABET[:30])}
    hist, pairs = Counter(), Counter()
    training = sorted(set(candidates) - set(chosen))
    for tile in training:
        ranks = [lookup[letter] for letter in text[tile * width:(tile + 1) * width]]
        hist.update(ranks)
        pairs.update(zip(ranks, ranks[1:]))
    unigram = normalize([hist[p] + 0.5 for p in RANKS])
    bigram = tuple(normalize([pairs[p, r] + 0.5 for r in RANKS]) for p in RANKS)
    fixed, iterations = stationary(bigram, unigram)
    assert max(abs(a - b) for a, b in zip(fixed, propagate(fixed, bigram))) <= 1e-13

    intact, shuffled = [], []
    shuffle_rng = random.Random(shuffle_seed)
    for tile in chosen:
        body_set, shuffled_set = [], []
        cursor = tile * width
        for length in LENGTHS:
            body = text[cursor:cursor + length]
            cursor += length
            shuffled_body = list(body)
            shuffle_rng.shuffle(shuffled_body)
            assert Counter(shuffled_body) == Counter(body)
            body_set.append(body)
            shuffled_set.append("".join(shuffled_body))
        intact.append(body_set)
        shuffled.append(shuffled_set)
    return {
        "first_order": (bigram, fixed, intact),
        "independent_letters": ((unigram,) * 30, unigram, shuffled),
    }, dict(pin, sample_seed=draw_seed, shuffle_seed=shuffle_seed, tiles=chosen,
            training_tiles=len(training), training_chars=sum(hist.values()),
            training_pairs=sum(pairs.values()), stationary_iterations=iterations)


def masked_table(table, ranks):
    index = {rank: p for p, rank in enumerate(ranks)}
    return tuple(tuple(index.get(phase[p], -1) for p in ranks) for phase in table)


def forward(law, initial, blocked, lengths):
    observed, surviving = initial, initial
    expected = 0.0
    summary = {}
    for length in range(2, max(lengths) + 1):
        phase = blocked[(length - 2) % PERIOD]
        expected += fsum(observed[p] * law[p][r] for p, r in enumerate(phase) if r >= 0)
        observed = propagate(observed, law)
        surviving = propagate(surviving, law, phase)
        if length in lengths:
            summary[length] = (expected, fsum(surviving))
    return summary


def backward_zero(law, initial, blocked, length):
    tail = (1.0,) * len(law)
    for position in range(length - 2, -1, -1):
        phase = blocked[position % PERIOD]
        tail = tuple(
            fsum(weight * tail[r] for r, weight in enumerate(row) if r != phase[p])
            for p, row in enumerate(law)
        )
    return fsum(weight * mass for weight, mass in zip(initial, tail))


def natural_forecast(law, initial, blocked):
    forward_values = forward(law, initial, blocked, LENGTHS)
    phase_dose = [
        fsum(initial[p] * law[p][r] for p, r in enumerate(phase) if r >= 0)
        for phase in blocked
    ]
    for length, (expected, survival) in forward_values.items():
        stationary_expected = fsum(phase_dose[t % PERIOD] for t in range(length - 1))
        assert abs(stationary_expected - expected) < 1e-10
        assert abs(backward_zero(law, initial, blocked, length) - survival) < 1e-12
    return forward_values


def check_tiny(setting, table, collision):
    pair = collision["nonzero_increment_witness"]["pair"]
    alphabet = pair + next(letter for letter in ALPHABET if letter not in pair)
    ranks = tuple(ALPHABET.index(letter) for letter in alphabet)
    blocked = masked_table(table, ranks)
    law = ((0.5, 0.3, 0.2), (0.2, 0.3, 0.5), (0.25, 0.25, 0.5))
    initial = (0.3, 0.3, 0.4)
    reference = Rotation(setting, INVENTORY)
    probabilities = []
    for sequence in product(range(3), repeat=5):
        weight = initial[sequence[0]] * prod(law[p][r] for p, r in zip(sequence, sequence[1:]))
        glyphs = reference.encode("".join(alphabet[p] for p in sequence))[1:]
        probabilities.append((weight, len(payload_doubles(glyphs))))
    assert abs(fsum(p for p, _ in probabilities) - 1.0) < 1e-14
    truth_survival = fsum(p for p, hits in probabilities if hits == 0)
    truth_expected = fsum(p * hits for p, hits in probabilities)
    predicted_expected, predicted_survival = forward(law, initial, blocked, (5,))[5]
    assert 0 < truth_survival < 1
    assert abs(predicted_expected - truth_expected) < 1e-14
    assert abs(predicted_survival - truth_survival) < 1e-14
    assert abs(backward_zero(law, initial, blocked, 5) - truth_survival) < 1e-14
    return len(probabilities)


def observe_packets(setting, packets, table):
    reference = Rotation(setting, INVENTORY)
    doubles, zero_panels, zero_packets = 0, 0, 0
    for packet in packets:
        counts = []
        for plain in packet:
            ranks = [ALPHABET.index(letter) for letter in plain]
            predicted = tuple(t for t, (p, r) in enumerate(zip(ranks, ranks[1:]))
                              if table[t % PERIOD][p] == r)
            encoded = reference.encode(plain)
            assert encoded[0] != encoded[1]
            assert predicted == payload_doubles(encoded[1:])
            counts.append(len(predicted))
        doubles += sum(counts)
        zero_panels += counts.count(0)
        zero_packets += not any(counts)
    return {"doubles": doubles, "zero_panels": zero_panels, "zero_packets": zero_packets}


def compare(setting, table, blocked, source):
    law, initial, packets = source
    forecasts = natural_forecast(law, initial, blocked)
    expected = len(packets) * fsum(forecasts[length][0] for length in LENGTHS)
    zero_chance = fsum(forecasts[length][1] for length in LENGTHS) / len(LENGTHS)
    conjunction = prod(forecasts[length][1] for length in LENGTHS)
    observed = observe_packets(setting, packets, table)
    zero_rate = observed["zero_panels"] / (len(packets) * len(LENGTHS))
    qualifies = abs(expected - observed["doubles"]) <= 0.25 * observed["doubles"]
    qualifies &= abs(zero_chance - zero_rate) <= 0.10
    return {
        "observed": observed, "forecast_doubles": expected, "observed_zero_panel_fraction": zero_rate,
        "forecast_zero_panel_fraction": zero_chance, "independent_packet_zero_probability": conjunction,
        "per_length_expectation_and_zero_probability": forecasts, "calibration_pass": qualifies,
    }


def main():
    start = dated()
    begin = time.perf_counter()
    protocol = NOTE.read_text().split("### Follow-up 5", 1)[1]
    protocol = protocol.split("### Follow-up 6", 1)[0].split("\n## Results\n", 1)[0].strip()
    prior = json.loads((RESULTS / "followup.json").read_bytes())["sources"]
    rng = random.Random(SEED)
    sources, inputs = {}, {}
    for language, name, header in SOURCES:
        sources[language], inputs[language] = train_and_sample(name, header, prior[language], rng)
    menu = []
    pooled_by_sign = {}
    for setting in CALIBRATION:
        _, shifts = clock_updates(setting)
        table, audit = collision_table(setting, shifts)
        pooled = tuple(tuple(sum(phase[p] == r for phase in table) for r in RANKS) for p in RANKS)
        if setting.sign not in pooled_by_sign:
            pooled_by_sign[setting.sign] = pooled
        assert pooled == pooled_by_sign[setting.sign]
        rank_sums = Counter((setting.sign * (a + b)) % 83
                            for a in (12, 22, 24, 0) for b in (4, 18, 0))
        assert all(pooled[p][r] == rank_sums[(p - r) % 83] for p in RANKS for r in RANKS)
        tiny = check_tiny(setting, table, audit)
        blocked = masked_table(table, RANKS)
        cells = {
            language: {arm: compare(setting, table, blocked, source) for arm, source in laws.items()}
            for language, laws in sources.items()
        }
        menu.append({
            "clock": setting.clock, "sign": setting.sign, "literal_tiny_cases": tiny,
            "literal_transition_checks": audit["literal_collision_checks"], "forecasts": cells,
        })
        print(f"Checked finite-length forecasts for {setting.clock}, sign {setting.sign:+d}.", flush=True)
    write_json(RESULTS / "forecast.json", {
        "command": "python3 -B scripts/work/W342/forecast.py", "start_utc": start, "end_utc": dated(),
        "elapsed_seconds": time.perf_counter() - begin, "seed": SEED,
        "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
        "closed_form_collision_cells": 6 * len(RANKS)**2, "menu": menu, "sources": inputs,
    })


if __name__ == "__main__":
    main()
