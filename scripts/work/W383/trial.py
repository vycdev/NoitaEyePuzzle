"""Run the frozen W383 literal settings and paired controls."""

from collections import Counter
from hashlib import sha256
import json
import math
import random
import re
from time import perf_counter
import unicodedata

from model import (
    ALPHABET, ARMS, CSV_PATH, JSON_PATH, MODULUS, NAMES, OUT, PANEL_NAMES,
    PREFIXES, RESULTS, ROOT, chart_orders, from_rows, inverse, likelihood_table, read_eye,
)
from physical_replay import read_wires, replace_values, synthetic_wire, turn_forward, verify


EDITIONS = {
    "EN": ROOT / "data/reference_texts/kalevala_english_pg5186.txt",
    "FI": ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt",
}
PLANTS = {
    "EN": (
        "AFTER THE RAIN THE KEEPER OPENED THE GATE. TWO SISTERS CROSSED THE BRIDGE "
        "AND CARRIED THEIR LANTERN INTO THE QUIET ORCHARD.",
        (17, 24, 21, 34),
    ),
    "FI": (
        "SATEEN JÄLKEEN VARTIJA AVASI PORTIN. KAKSI SISARTA KULKI SILLAN YLI JA "
        "KANTOI LYHDYN HILJAISEEN TARHAAN ENNEN AAMUNKOITTOA.",
        (18, 27, 19, 30),
    ),
}
ALPHABET_INDEX = {char: i for i, char in enumerate(ALPHABET)}
ORDINARY = frozenset(ALPHABET[:30])


def write_json(path, record):
    with path.open("w", encoding="utf-8") as stream:
        json.dump(record, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def pin(path):
    raw = path.read_bytes()
    return {"path": str(path.relative_to(ROOT)), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def normalize(lines):
    text = unicodedata.normalize("NFC", " ".join(lines)).upper()
    text = re.sub("[^" + re.escape(ALPHABET) + "]+", " ", text)
    return re.sub(" +", " ", text).strip()


def edition_halves(language):
    lines = EDITIONS[language].read_text(encoding="utf-8-sig").splitlines()
    if language == "EN":
        pattern = re.compile(r"RUNE [IVXL]+\.")
        first = lines.index("RUNE I.")
        end = lines.index("EPILOGUE")
        skip = 2
        middle = "RUNE XXVI."
    else:
        pattern = re.compile(r"\s*[^\W\d_]+ runo", re.UNICODE)
        first = lines.index("  Ensimmäinen runo")
        end = next(i for i, line in enumerate(lines) if line.startswith("*** END OF"))
        skip = 1
        middle = "Kuudeskolmatta runo"
    starts = [i for i in range(first, end) if pattern.fullmatch(lines[i])]
    if len(starts) != 50 or starts[0] != first or lines[starts[25]].strip() != middle:
        raise ValueError(f"{language}: unknown rune partition")
    halves = ([], [])
    for r, (lo, hi) in enumerate(zip(starts, starts[1:] + [end])):
        halves[r // 25].extend(lines[lo + skip:hi])
    return tuple(normalize(lines) for lines in halves)


def fit_diagnostics():
    training = {language: edition_halves(language)[0] for language in EDITIONS}
    tables = {lang: likelihood_table([ALPHABET_INDEX[c] for c in text])
              for lang, text in training.items()}
    return tables, {lang: len(text) for lang, text in training.items()}


def score(texts, tables):
    triples = []
    for text in texts.values():
        ranks = [ALPHABET_INDEX[c] for c in text]
        triples.extend((a * MODULUS + b) * MODULUS + c
                       for a, b, c in zip(ranks, ranks[1:], ranks[2:]))
    return {lang: math.fsum(table[i] for i in triples) / len(triples) for lang, table in tables.items()}


def compare_geometry(panel, wire):
    if panel.rows != wire.rows or panel.midpoint_sums != wire.midpoint_sums:
        raise AssertionError("JSON and CSV row geometry differs")
    left = [(cell.pair, cell.side, cell.value) for cell in panel.cells]
    right = [(slot.cell.pair, slot.side, slot.cell.value) for slot in wire.slots]
    if left != right:
        raise AssertionError("JSON and CSV side or value differs")


def plant_checks():
    bank = list(range(MODULUS))
    ranks = {rank: rank for rank in bank}
    receipts = []
    for arm in ARMS:
        orders = chart_orders(PREFIXES, arm.swapped)
        for language, (plant, initial) in PLANTS.items():
            lengths = initial + (len(plant) + 2 - sum(initial),)
            template = synthetic_wire(lengths)
            values, rows = turn_forward(template, plant, orders, bank, ALPHABET, arm.self_update)
            panel = from_rows(rows)
            wire = replace_values(template, values)
            compare_geometry(panel, wire)
            recovered = inverse(panel, ranks, orders, arm.self_update)
            if recovered != plant:
                raise AssertionError("Synthetic forward plant did not recover")
            verify(wire, recovered, orders, bank, ALPHABET, arm.self_update)
            wrong_settings = [other.name for other in ARMS if other != arm and inverse(
                panel, ranks, chart_orders(PREFIXES, other.swapped), other.self_update) == plant]
            if wrong_settings:
                raise AssertionError(f"Plant fails to discriminate from {wrong_settings}")

            pair = next(i for i, size in enumerate(lengths) if i > 0 and size >= 5 and size % 2)
            left = [i for i, cell in enumerate(panel.cells) if cell.pair == pair and cell.side == 0]
            right = [i for i, cell in enumerate(panel.cells) if cell.pair == pair and cell.side == 1]
            if len(left) < 2 or not right:
                raise AssertionError("Short perturbation fixture")
            source = left[0]
            p = ALPHABET_INDEX[plant[source - 2]]
            altered = values.copy()
            altered[source] = ALPHABET_INDEX[orders[0][(p + 1) % MODULUS]]
            pulse = replace_values(wire, altered)
            pulsed_panel = from_rows(pulse.rows)
            pulsed = inverse(pulsed_panel, ranks, orders, arm.self_update)
            changes = [i for i, (a, b) in enumerate(zip(plant, pulsed), 2) if a != b]
            expected = left[:2] if arm.self_update else [source] + right
            expected_steps = [1] + [-1] * (len(expected) - 1)
            actual_steps = [(ALPHABET_INDEX[pulsed[i - 2]] - ALPHABET_INDEX[plant[i - 2]]) % MODULUS
                            for i in changes]
            if changes != expected or actual_steps != [step % MODULUS for step in expected_steps]:
                raise AssertionError("Fixed-chart one-cell perturbation affects unexpected cells")
            verify(pulse, pulsed, orders, bank, ALPHABET, arm.self_update)

            frame = replace_values(wire, [106] + values[1:])
            if inverse(from_rows(frame.rows), ranks, orders, arm.self_update) != plant:
                raise AssertionError("External frame unexpectedly affects disk state")
            verify(frame, plant, orders, bank, ALPHABET, arm.self_update)
            bad = replace_values(wire, [values[0], 65] + values[2:])
            try:
                from_rows(bad.rows)
            except ValueError as exc:
                if str(exc) != "Missing canonical leading 66":
                    raise
            else:
                raise AssertionError("Changed leading 66 passed admission")
            receipts.append({
                "arm": arm.name, "language": language, "plaintext": recovered, "row_pairs": lengths,
                "midpoint_sums": wire.midpoint_sums, "frame_and_indicator": values[:2],
                "pulse_pair": pair, "pulse_left": left, "pulse_right": right,
                "pulse_raw_value_before_after": [values[source], altered[source]],
                "pulse_plaintext_changes": changes, "pulse_rank_steps": expected_steps,
            })
    return receipts


def read_carriers():
    panels, bank = read_eye()
    native = read_wires(CSV_PATH, NAMES)
    wires = {name: native[wire_name] for name, wire_name in zip(PANEL_NAMES, NAMES)}
    for name in PANEL_NAMES:
        compare_geometry(panels[name], wires[name])
    return panels, wires, bank


def key_controls():
    rng = random.Random(20261205383)
    seen = {PREFIXES}
    while len(seen) < 100:
        candidate = tuple("".join(rng.sample(prefix, len(prefix))) for prefix in PREFIXES)
        if candidate not in seen:
            seen.add(candidate)
            yield candidate


def label_controls(bank):
    rng = random.Random(20261205384)
    source = [number for number in bank if number != 66]
    for _ in range(99):
        labels = dict(zip(source, rng.sample(source, len(source))))
        labels[66] = 66
        yield labels


def altered_wires(wires, labels):
    alternatives = {}
    for name, wire in wires.items():
        initial = [slot.cell.value for slot in wire.slots]
        changed = initial[:1] + [labels[number] for number in initial[1:]]
        if initial[:2] != changed[:2] or len(set(initial[1:])) != len(set(changed[1:])):
            raise AssertionError("Malformed label null")
        if [a == b for a, b in zip(initial[1:], initial[2:])] != [
            a == b for a, b in zip(changed[1:], changed[2:])
        ]:
            raise AssertionError("Label null changed within-body adjacency")
        alternatives[name] = replace_values(wire, changed)
        if alternatives[name].midpoint_sums != wire.midpoint_sums:
            raise AssertionError("Label null changed geometry")
    return alternatives


def evaluate(panels, wires, bank, prefixes, tables, relabel=None):
    ranks = {number: i for i, number in enumerate(bank)}
    output = {}
    measurements = {}
    for arm in ARMS:
        orders = chart_orders(prefixes, arm.swapped)
        texts = {name: inverse(panel, ranks, orders, arm.self_update, relabel)
                 for name, panel in panels.items()}
        for name, text in texts.items():
            verify(wires[name], text, orders, bank, ALPHABET, arm.self_update)
        output[arm.name] = texts
        measurements[arm.name] = {
            "scores": score(texts, tables),
            "ordinary": {name: sum(char in ORDINARY for char in text) for name, text in texts.items()},
        }
    return output, measurements


def winner(measurements):
    return max(((value, arm, lang) for arm, metrics in measurements.items()
                for lang, value in metrics["scores"].items()), key=lambda record: record[0])


def run_controls(panels, wires, bank, tables, mode):
    packets = []
    rows = []
    observed_packets = set()
    if mode == "key_order":
        draws = ((prefixes, None) for prefixes in key_controls())
    else:
        draws = ((PREFIXES, labels) for labels in label_controls(bank))
    for draw, (prefixes, labels) in enumerate(draws, 1):
        controls = altered_wires(wires, labels) if labels is not None else wires
        outputs, metrics = evaluate(panels, controls, bank, prefixes, tables, labels)
        best, arm, language = winner(metrics)
        rows.append({"draw": draw, "maximum": best, "arm": arm, "language": language})
        packets.append({"draw": draw, "prefixes": prefixes, "labels": labels, "plaintext": outputs})
        observed_packets.update(tuple(texts.values()) for texts in outputs.values())
    if len(rows) != 99:
        raise AssertionError("Incomplete control menu")
    return rows, packets, len(observed_packets)


def compact_geometry(panels, wires):
    data = {}
    for name, panel in panels.items():
        physical = Counter(cell.pair for cell in panel.cells)
        left = Counter(cell.pair for cell in panel.cells[2:] if cell.side == 0)
        right = Counter(cell.pair for cell in panel.cells[2:] if cell.side == 1)
        data[name] = {
            "wire": len(panel.cells), "payload": len(panel.cells) - 2,
            "external": [cell.value for cell in panel.cells[:2]],
            "row_pairs": [{
                "row_pair": pair, "row_lengths": list(map(len, panel.rows[2 * pair:2 * pair + 2])),
                "midpoint_sum_x2": panel.midpoint_sums[pair],
                "cells": physical[pair], "payload_left": left[pair], "payload_right": right[pair],
            } for pair in range(len(wires[name].midpoint_sums))],
        }
    return data


def main():
    start = perf_counter()
    OUT.mkdir(parents=True, exist_ok=True)
    RESULTS.mkdir(parents=True, exist_ok=True)
    plants = plant_checks()
    tables, training_count = fit_diagnostics()
    panels, wires, bank = read_carriers()
    eye_text, measurements = evaluate(panels, wires, bank, PREFIXES, tables)
    best = winner(measurements)
    comparison = {}
    review_controls = {}
    for mode in ("key_order", "labels"):
        rows, packets, distinct = run_controls(panels, wires, bank, tables, mode)
        path = OUT / f"{mode}_controls.json"
        write_json(path, packets)
        top = max(rows, key=lambda row: row["maximum"])
        review_controls[mode] = packets[top["draw"] - 1]["plaintext"][top["arm"]]
        exceed = sum(row["maximum"] >= best[0] for row in rows)
        comparison[mode] = {
            "maxima": rows, "distinct_text_packets": distinct,
            "at_least_observed": exceed, "inclusive_p": (1 + exceed) / 100,
            "winning_draw": top, "bulk": pin(path),
        }
    path = OUT / "review.json"
    write_json(path, {"literal_packets": eye_text, "diagnostic_null_winners": review_controls})
    write_json(RESULTS / "trial.json", {
        "inputs": [pin(file) for file in (JSON_PATH, CSV_PATH, *EDITIONS.values())],
        "alphabet": ALPHABET, "bank": bank, "prefixes": PREFIXES,
        "literal_charts": chart_orders(PREFIXES), "training_counts": training_count,
        "scored_trigrams": sum(len(panel.cells) - 4 for panel in panels.values()),
        "geometry": compact_geometry(panels, wires), "plants": plants,
        "literal_measurements": measurements, "literal_maximum": best, "comparison": comparison,
        "literal_packets": eye_text, "review": pin(path), "wall_seconds": perf_counter() - start,
    })
    print(json.dumps({"maximum": best,
                      "null_p": {mode: record["inclusive_p"] for mode, record in comparison.items()}}))


if __name__ == "__main__":
    main()
