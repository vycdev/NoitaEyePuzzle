"""Run the frozen W201 supplied-key trial and phase control experiment."""

import argparse
import hashlib
import json
import random
import subprocess
import sys
import time
from itertools import product

import model
import phase


SEED = 20261203201
REPLICATES = 3
SYNTHETIC_CHART = tuple(g for g in range(125) if g % 3 != 1)[:83]


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def draw_plan():
    rng = random.Random(SEED)
    keys = product(range(len(model.STEPS)), ("EN", "FI"), model.KEYWORDS, model.SIGNS, range(REPLICATES))
    cases = [(key, tuple(rng.getrandbits(64) for _ in range(5))) for key in keys]
    return cases, (rng.getrandbits(64), rng.getrandbits(64))


def protocol_hash():
    protocol = model.NOTE.read_text(encoding="utf-8").split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("## What was run\n", 1)[0].strip()
    return hashlib.sha256(protocol.encode("utf-8")).hexdigest()


def boundary_fixtures():
    text = model.ALPHABET * 10
    for steps in model.STEPS:
        width = len(steps) * model.MODULUS
        assert model.rotations(steps, 2 * width + 1) == tuple(model.stepped(steps, 2 * width + 1))
    for setting in model.MENU:
        primary = model.encode(text, setting)
        assert model.decode(primary, setting) == text
        assert model.replay_encode(text, setting, SYNTHETIC_CHART, (66,)) == (
            66, *(SYNTHETIC_CHART[c] for c in primary)
        )
    runes = (
        "OLD MEN WALKED INTO A STORM LIKE NONE THEY HAD SEEN AT SEA " * 3,
        "VANHA MIES ISTUI KIVEN PÄÄLLÄ JA KUUNTELI MEREN ÄÄNIÄ " * 3,
        "NO WINDOW FITS HERE",
    )
    checks = 0
    for setting in model.MENU:
        actual = model.legal_starts(runes, setting)
        for size in model.LENGTHS:
            expected = []
            for index, rune in enumerate(runes):
                for start in range(len(rune) - size + 1):
                    text = rune[start:start + size]
                    checks += 1
                    if model.non_double(model.replay_encode(text, setting, SYNTHETIC_CHART)):
                        expected.append((index, start))
            assert actual[size] == expected
    return checks


def plant_packet(legal, runes, setting, seed):
    rng = random.Random(seed)
    spans = []
    packet = []
    max_draw = 0
    for length in model.LENGTHS:
        if not legal[length]:
            raise RuntimeError(f"No valid source starts for {setting} at length {length}")
        for attempt in range(1, 4097):
            i, start = rng.choice(legal[length])
            end = start + length
            if all(j != i or hi <= start or end <= lo for j, lo, hi in spans):
                spans.append((i, start, end))
                max_draw = max(max_draw, attempt)
                break
        else:
            raise RuntimeError(f"No disjoint source start for {setting} within 4096 attempts")
        expected = runes[i][start:end]
        body = model.encode(expected, setting)
        assert len(body) == length and model.non_double(body)
        assert model.decode(body, setting) == expected
        assert model.replay_encode(expected, setting, SYNTHETIC_CHART) == tuple(SYNTHETIC_CHART[x] for x in body)
        assert model.decode(body, (1 - setting[0], setting[1], setting[2])) != expected
        packet.append(body)
    return tuple(packet), spans, max_draw


def calibrate():
    begin = time.perf_counter()
    started = utc()
    analysis = phase.Analysis()
    assert all(analysis.target_denominators[phase.TRAIN]) and all(analysis.target_denominators[phase.HOLDOUT])
    tiny_checks = boundary_fixtures()
    sources = {language: model.source(language) for language in model.EDITIONS}
    legality = {}
    cases, eye_seeds = draw_plan()
    reports = []
    for (schedule, language, keyword, sign, replicate), seeds in cases:
        setting = (schedule, keyword, sign)
        legal_key = (schedule, language, keyword, sign)
        if legal_key not in legality:
            legality[legal_key] = model.legal_starts(sources[language], setting)
        legal = legality[legal_key]
        plant, spans, attempts = plant_packet(legal, sources[language], setting, seeds[0])
        paired, shuffle_attempts = phase.suffix_permutation(plant, random.Random(seeds[1]))
        phase.audit_control(paired, plant)
        audit = keyword == model.KEYWORDS[0] and sign == model.SIGNS[0] and replicate == 0
        shuffle, permutation_stats = phase.null_reference(analysis, plant, seeds[2], "permutation", audit)
        circular, circular_stats = phase.null_reference(analysis, plant, seeds[3], "circular", audit)
        control_circular, control_stats = phase.null_reference(analysis, paired, seeds[4], "circular", audit)
        reports.append({
            "schedule": schedule,
            "language": language,
            "keyword": keyword,
            "sign": sign,
            "replicate": replicate,
            "seed_bundle": seeds,
            "spans_zero_based": spans,
            "source_draws_max": attempts,
            "paired_shuffle_draws_max": shuffle_attempts,
            "reference_stats": (permutation_stats, circular_stats, control_stats),
            "plant": phase.comparable(analysis, plant, {"permutation": shuffle, "circular": circular}, audit),
            "paired": phase.comparable(
                analysis, paired, {"permutation": shuffle, "circular": control_circular}, audit,
            ),
        })
        if len(reports) % 12 == 0:
            print(f"Calibration completed {len(reports)}/{len(cases)} packets", flush=True)
    qualifications = []
    for schedule in range(len(model.STEPS)):
        matched = [r for r in reports if r["schedule"] == schedule]
        alternate = [r for r in reports if r["schedule"] != schedule]
        true_flags = sum(r["plant"][schedule]["flag"] for r in matched)
        paired_flags = sum(r["paired"][schedule]["flag"] for r in matched)
        wrong_flags = sum(r["plant"][schedule]["flag"] for r in alternate)
        qualifications.append({
            "steps": model.STEPS[schedule],
            "true_flags": true_flags,
            "paired_flags": paired_flags,
            "wrong_flags": wrong_flags,
            "passed": true_flags >= 18 and paired_flags <= 2 and wrong_flags <= 2,
        })
    receipt = {
        "utc_start": started,
        "utc_end": utc(),
        "elapsed_seconds": time.perf_counter() - begin,
        "protocol_sha256": protocol_hash(),
        "seed": SEED,
        "eye_seeds": eye_seeds,
        "python": sys.version.split()[0],
        "source_pins": list(map(model.pin, model.EDITIONS.values())),
        "legal_source_counts": [
            {"setting": setting, "counts_in_natural_length_order": [len(windows[n]) for n in model.LENGTHS]}
            for setting, windows in legality.items()
        ],
        "boundary_fixture_roundtrips": len(model.MENU),
        "literal_legal_start_replays": tiny_checks,
        "plant_body_roundtrips": len(reports) * len(model.LENGTHS),
        "reference_packets": len(reports) * 3 * phase.REFERENCES,
        "qualifications": qualifications,
        "cases": reports,
    }
    print(json.dumps(model.write_json(model.RESULTS / "calibration.json", receipt), ensure_ascii=False))
    print(json.dumps(qualifications))


def eye():
    begin = time.perf_counter()
    started = utc()
    calibration = json.loads((model.RESULTS / "calibration.json").read_text(encoding="utf-8"))
    assert calibration["protocol_sha256"] == protocol_hash()
    packet, chart, raw = model.read_eye()
    texts = []
    for setting in model.MENU:
        outputs = []
        for name, body, raw_body in zip(model.NAMES, packet, raw):
            plaintext = model.decode(body, setting)
            assert model.encode(plaintext, setting) == body
            assert model.replay_encode(plaintext, setting, chart, raw_body[:1]) == raw_body
            outputs.append((name, plaintext))
        texts.append((setting, outputs))
    path = model.GENERATED / "eye_inverses.txt"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for (i, keyword, sign), outputs in texts:
            print(f"{model.STEPS[i]} | {keyword} | encryption sign {sign:+d}", file=handle)
            for name, output in outputs:
                # Delimiters preserve leading and trailing spaces for reading.
                print(f"{name} [{output}]", file=handle)
            print(file=handle)
    analysis = phase.Analysis()
    qualified = [q["passed"] for q in calibration["qualifications"]]
    references, reference_stats = {}, {}
    if any(qualified):
        for arm, seed in zip(("permutation", "circular"), calibration["eye_seeds"]):
            references[arm], reference_stats[arm] = phase.null_reference(analysis, packet, seed, arm, True)
    contrast = phase.comparable(analysis, packet, references, True)
    receipt = {
        "utc_start": started,
        "utc_end": utc(),
        "elapsed_seconds": time.perf_counter() - begin,
        "protocol_sha256": protocol_hash(),
        "input_pins": list(map(model.pin, (model.MESSAGES, model.CSV))),
        "physical_triangles": sum(map(len, raw)),
        "body_replays": sum(len(outputs) for _, outputs in texts),
        "eye_output": model.pin(path),
        "canonical_lengths": model.LENGTHS,
        "raw_frame": [row[0] for row in raw],
        "chart": chart,
        "alphabets": {key: model.keyed(key) for key in model.KEYWORDS},
        "reference_stats": reference_stats,
        "reference_sizes": {arm: len(values) for arm, values in references.items()},
        "reference_max_excess": {arm: float(max(values)) for arm, values in references.items()},
        "contrast": contrast,
        "qualified_flags": [qualified[s] and row["flag"] for s, row in enumerate(contrast)],
    }
    print(json.dumps(model.write_json(model.RESULTS / "eye.json", receipt), ensure_ascii=False))
    for schedule, row in zip(model.STEPS, contrast):
        print(schedule, row["holdout"]["target"], row["holdout"]["nominal"], row["tail_numerators"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("calibrate", "eye"))
    stage = parser.parse_args().stage
    if stage == "calibrate":
        calibrate()
    else:
        eye()
