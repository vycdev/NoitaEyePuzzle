"""Close the certified single-letter support intervals and check all-rank plants."""

import json
from random import Random
from time import perf_counter, process_time

import physical
from frontier_witness import grow_union_support, independently_verify
from run import (
    ALPHABET, DRIVERS, RESULT, euler_draw, json_bytes, known_packets, load_corpus, map_packet,
    now, settings,
)
from union_support import measure, most_frequent


def threshold(packet, driver, coarse, seconds):
    focus = most_frequent(driver)
    minimum = max(int(cap) + 1 for cap, decision in coarse["results_by_cap"].items()
                  if decision["both"] == "impossible")
    witness, _ = grow_union_support(packet, driver, focus, cap=83, width=128)
    assert witness is not None
    independently_verify(witness, packet, driver, focus)
    maximum = len(witness)
    assert minimum <= maximum
    initial = [minimum, maximum]
    trials = []
    for cap in range(minimum, maximum):
        outcome = measure(packet, driver, (cap,), seconds)["results_by_cap"][cap]
        if outcome["both"] == "impossible":
            minimum = cap + 1
            trials.append({"cap": cap, **outcome})
            continue
        if outcome["both"] == "compatible":
            maximum = cap
        else:
            witness, _ = grow_union_support(packet, driver, focus, cap, width=128)
            if witness is not None:
                independently_verify(witness, packet, driver, focus)
                maximum = len(witness)
                assert maximum >= minimum
                outcome["independently_verified_witness_size"] = maximum
        trials.append({"cap": cap, **outcome})
        break
    return {"letter": focus, "initial_interval": initial,
            "verified_minimum_interval": [minimum, maximum], "trials": trials}


def full_rank_controls(menu):
    _, texts = known_packets(menu)
    controls = []
    for index, natural in enumerate(texts):
        setting = menu[index % len(menu)]
        seed = 127100 + index
        rng = Random(seed)
        alphabet = list(ALPHABET)
        rng.shuffle(alphabet)
        focus = most_frequent(setting.driver)
        eligible = [
            (i, t) for i, body in enumerate(natural) for t in range(len(body))
            if setting.driver[t % len(setting.driver)] == focus
        ]
        assert len(eligible) >= 83
        plaintext = list(map(list, natural))
        for (i, t), char in zip(eligible[:83], alphabet):
            plaintext[i][t] = char
        texts_with_carrier = ["".join(body) for body in plaintext]
        ranks = tuple(bytes(ALPHABET.index(char) for char in body) for body in texts_with_carrier)
        original = physical.encode(texts_with_carrier, ALPHABET, setting.driver, setting.chart)
        assert len({symbol for body in ranks for symbol in body}) == 83
        assert len({symbol for body in original for symbol in body}) == 83
        assert map_packet(original, setting) == ranks
        assert map_packet(ranks, setting) == original

        slipped_driver = setting.driver[1:] + setting.driver[:1]
        slipped = physical.encode(texts_with_carrier, ALPHABET, slipped_driver, setting.chart)
        differences = sum(x != y for a, b in zip(original, slipped) for x, y in zip(a, b))
        assert differences > 0
        controls.append({
            "seed": seed, "setting": setting.name, "full_cell_count": sum(map(len, ranks)),
            "all_83_ranks_in_both_source_and_ciphertext": True, "one_cell_clock_slip_mismatches": differences,
        })
    return controls


def main():
    start, wall, cpu = now(), perf_counter(), process_time()
    previous = json.loads((RESULT / "union_support.json").read_text())
    menu = tuple(settings())
    controls = full_rank_controls(menu)
    _, cipher = load_corpus()
    result = {
        "start_utc": start, "known_full_range_controls": controls,
        "eye": {driver: threshold(cipher, driver, previous["eye"][driver], 90) for driver in DRIVERS},
    }
    nulls = []
    for record in previous["exact_bigram_nulls"]:
        seed = record["seed"]
        rng = Random(seed)
        draw = tuple(bytes(euler_draw(body, rng)) for body in cipher)
        assert all(physical.same_trail(a, b) for a, b in zip(cipher, draw))
        nulls.append({
            "seed": seed,
            "bounds": {driver: threshold(draw, driver, record["drivers"][driver], 30) for driver in DRIVERS},
        })
    result["exact_bigram_nulls"] = nulls
    result["end_utc"] = now()
    result["wall_seconds"] = perf_counter() - wall
    result["cpu_seconds"] = process_time() - cpu
    (RESULT / "repertoire_threshold.json").write_bytes(json_bytes(result))


if __name__ == "__main__":
    main()
