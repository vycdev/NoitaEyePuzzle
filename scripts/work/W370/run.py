"""Qualify and run the fixed W370 menu on both derived Eye carriers and 39 nulls."""

import csv
import hashlib
import json
import random
import subprocess
import sys
from collections import Counter
from itertools import groupby
from pathlib import Path
from time import perf_counter

import independent
import model

ROOT = Path(__file__).resolve().parents[3]
sys.path.append(str(ROOT / "scripts"))
from corpus import NAMES, triangles
from latin_homophonic_search import constrained_shuffle
from work.W004.replay import read_trigram_digits

DERIVED = ROOT / "data/derived"
BULK = ROOT / "generated/work_W370"
RESULTS = ROOT / "results/work/W370"
NICKNAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
CANONICAL_LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
NULL_COUNT = 39
MASTER_SEED = 20261203370
SYNTHETIC_GLYPHS = tuple(glyph for glyph in range(125) if glyph % 3 != 1)[:83]
PROSE = {
    "EN": (
        "WHEN THE FOG LIFTED, WE COULD SEE THE LIGHTHOUSE AGAIN. THE WATCHMAN "
        "HAD LEFT HIS LANTERN ON THE LOW WALL SO WE COULD FIND THE STEPS "
        "WITHOUT CROSSING THE WET ROCKS. WE CARRIED HIS SUPPLIES UP TO THE DOOR."
    ),
    "FI": (
        "KUN SUMU HÄLVENI, NÄIMME TAAS MAJAKAN. VARTIJA OLI JÄTTÄNYT LYHDYN "
        "MATALALLE MUURILLE, JOTTA LÖYTÄISIMME PORTAAT KULKEMATTA MÄRILLÄ "
        "KALLIOILLA. KANNOIMME HÄNEN TARVIKKEENSA YLÖS OVELLE ASTI."
    ),
}


def now():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def dump(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def fingerprint(path):
    content = path.read_bytes()
    return {"path": str(path.relative_to(ROOT)), "bytes": len(content), "sha256": hashlib.sha256(content).hexdigest()}


def distinct_neighbors(row):
    return all(a != b for a, b in zip(row, row[1:]))


def stress_tail(prose, seed, arm):
    whole_length = len(prose) + 415
    expected = list(prose) + [""] * (whole_length - len(prose))
    for lane, leader in enumerate(seed[:5]):
        initial = independent.CHARACTERS.index(leader)
        prefix = prose[lane::5]
        ranks = [independent.CHARACTERS.index(c) for c in prefix]
        prefix_wire = independent.wire_indices(ranks, initial, arm)
        wire = prefix_wire + list(range(83))
        recovered = independent.decoded_ranks(wire, initial, arm)
        assert recovered[:len(prefix)] == ranks
        expected[lane::5] = [independent.CHARACTERS[p] for p in recovered]
    return "".join(expected)


def qualify():
    assert model.ALPHABET == independent.CHARACTERS
    assert len(set(model.ALPHABET)) == 83 and model.ALPHABET.isprintable()
    seed = model.SEEDS[0]
    hand = {"plaintext": (7, 14, 26), "frozen": (7, 12, 17), "ciphertext": (7, 20, 46)}
    for arm, expected in hand.items():
        raw = independent.encode("BCDEFGHIJKL", seed, arm, SYNTHETIC_GLYPHS)
        chart = model.chart_for(seed, SYNTHETIC_GLYPHS)
        assert tuple(chart.index(glyph) for glyph in raw[1::5]) == expected
        assert model.decode(raw, seed, arm, SYNTHETIC_GLYPHS) == "BCDEFGHIJKL"
    checks = []
    for seed, arm in model.MENU:
        for language, prose in PROSE.items():
            plain = stress_tail(prose, seed, arm)
            body = independent.encode(plain, seed, arm, SYNTHETIC_GLYPHS)
            assert model.decode(body, seed, arm, SYNTHETIC_GLYPHS) == plain
            assert independent.read(body, seed, arm, SYNTHETIC_GLYPHS) == plain
            reference = set(SYNTHETIC_GLYPHS)
            assert all(set(body[1 + lane::5]) == reference for lane in range(5))
            assert all(model.decode(body, seed, other, SYNTHETIC_GLYPHS) != plain
                       for other in model.ARMS if other != arm)
            checks.append({"seed": seed, "arm": arm, "language": language,
                           "authored_characters": len(prose), "stress_characters": 415})
    return checks


def audit_formatter():
    """Fixed-chart glyph interventions and a fixed-output response control."""
    offered = "KEEP A LIGHT ON."
    lengths = (11, 10, 17, 16)
    geometry = tuple(independent.triangle_coordinates(lengths))
    assert len(geometry) == len(offered) + 2
    report = {}
    for seed, arm in model.MENU:
        body = independent.encode(offered, seed, arm, SYNTHETIC_GLYPHS)
        support = independent.encode(stress_tail(PROSE["EN"], seed, arm), seed, arm, SYNTHETIC_GLYPHS)
        assert set(support) == set(SYNTHETIC_GLYPHS)
        assert model.decode(body, seed, arm, SYNTHETIC_GLYPHS) == offered
        chart = independent.table(seed, SYNTHETIC_GLYPHS)
        baseline = (120,) + body
        original_rows = independent.pack(baseline, geometry, lengths)
        changed_rows = independent.pack((121,) + body, geometry, lengths)
        assert sum(a != b for row_a, row_b in zip(original_rows, changed_rows)
                   for a, b in zip(row_a, row_b)) == 1
        for guess in ((chart[0],) + body[1:], ()):
            try:
                model.decode(guess, seed, arm, SYNTHETIC_GLYPHS)
            except ValueError:
                continue
            raise AssertionError("Invalid marker admitted")
        footprint_sizes = Counter()
        legal_no_double = 0
        for t, glyph in enumerate(body[1:]):
            for delta in range(1, 83):
                q = (chart.index(glyph) + delta) % 83
                mutated = body[:1 + t] + (chart[q],) + body[t + 2:]
                changed = model.decode(mutated, seed, arm, SYNTHETIC_GLYPHS)
                assert changed == independent.read(mutated, seed, arm, SYNTHETIC_GLYPHS)
                actual = {i: (model.RANK[b] - model.RANK[a]) % 83
                          for i, (a, b) in enumerate(zip(offered, changed)) if a != b}
                predicted = {t: delta}
                followers = range(t + 5, len(offered), 5)
                if arm == "plaintext":
                    followers = list(followers)[:1]
                if arm != "frozen":
                    predicted.update((i, -delta % 83) for i in followers)
                assert actual == predicted, (seed, arm, t, delta, actual, predicted)
                assert changed.isprintable()
                assert independent.encode(changed, seed, arm, SYNTHETIC_GLYPHS) == mutated
                footprint_sizes[len(actual)] += 1
                legal_no_double += distinct_neighbors(mutated)
        refiltered = tuple(t["value"] for t in triangles(changed_rows))
        assert refiltered == (121,) + body
        assert model.decode(refiltered[1:], seed, arm, SYNTHETIC_GLYPHS) == offered
        first = (chart.index(66) + 1) % 83
        admitted = (66,) + tuple(chart[(first + t) % 83] for t in range(len(offered)))
        assert distinct_neighbors(admitted)
        for delta in range(1, 83):
            mutated = (66, chart[(first + delta) % 83]) + admitted[2:]
            if distinct_neighbors(mutated):
                break
        fixed_response = independent.read(admitted, seed, arm, SYNTHETIC_GLYPHS)
        honest = model.decode(mutated, seed, arm, SYNTHETIC_GLYPHS)
        assert independent.encode(fixed_response, seed, arm, SYNTHETIC_GLYPHS) == admitted
        assert independent.encode(fixed_response, seed, arm, SYNTHETIC_GLYPHS) != mutated
        assert independent.encode(honest, seed, arm, SYNTHETIC_GLYPHS) == mutated
        admitted_rows = independent.pack((120,) + admitted, geometry, lengths)
        mutant_rows = independent.pack((120,) + mutated, geometry, lengths)
        assert tuple(t["value"] for t in triangles(mutant_rows)) == (120,) + mutated
        altered_pupils = sum(a != b for ra, rb in zip(admitted_rows, mutant_rows)
                             for a, b in zip(ra, rb))
        assert 1 <= altered_pupils <= 3
        bound_witness = {
            "payload_index": 0, "rank_delta": delta, "before": admitted[1], "after": mutated[1],
            "changed_sites": [i for i, (a, b) in enumerate(zip(fixed_response, honest)) if a != b],
            "changed_pupils": altered_pupils,
        }
        report[f"{seed}/{arm}"] = {"footprint_sizes": dict(sorted(footprint_sizes.items())),
                                   "no_double_perturbations": legal_no_double,
                                   "fixed_formatter_witness": bound_witness}
    return report


def read_eyes():
    csv_path = DERIVED / "trigrams.csv"
    csv_digits = read_trigram_digits(csv_path)
    assert set(csv_digits) == set(NAMES)
    with csv_path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            assert int(row["value"]) == csv_digits[row["message"]][int(row["index"])]
    physical = independent.read_physical(DERIVED / "messages.json", NAMES)
    assert all(tuple(csv_digits[name]) == panel[0] for name, panel in zip(NAMES, physical))
    frames = tuple(values[0] for values, _, _, _ in physical)
    bodies = tuple(tuple(csv_digits[name][1:]) for name in NAMES)
    assert tuple(map(len, bodies)) == CANONICAL_LENGTHS
    assert all(body[0] == 66 and distinct_neighbors(body) for body in bodies)
    glyphs = tuple(sorted({glyph for body in bodies for glyph in body}))
    assert len(glyphs) == 83
    return bodies, frames, glyphs, physical


def histogram_nulls(eyes):
    rng = random.Random(MASTER_SEED)
    seen = {eyes}
    for draw in range(1, NULL_COUNT + 1):
        proposals = []
        for _ in range(100):
            seed = rng.getrandbits(64)
            shuffled, attempts = constrained_shuffle([body[1:] for body in eyes], seed)
            packet = tuple((66,) + tuple(tail) for tail in shuffled)
            proposals.append({"seed": seed, "body_attempts": attempts})
            if packet not in seen and all(distinct_neighbors(body) for body in packet):
                break
        else:
            raise RuntimeError(f"Budget reached at histogram packet {draw}")
        assert all(Counter(a) == Counter(b) and a[0] == b[0] == 66 for a, b in zip(eyes, packet))
        seen.add(packet)
        yield packet, {"draw": draw, "proposals": proposals, "payload_cells_changed": sum(
            x != y for a, b in zip(eyes, packet) for x, y in zip(a, b)
        )}


def replay_menu(packet, glyphs, physical=None):
    outputs = {}
    for seed, arm in model.MENU:
        texts = []
        for panel, body in enumerate(packet):
            decoded = model.decode(body, seed, arm, glyphs)
            assert decoded == independent.read(body, seed, arm, glyphs)
            rebuilt = independent.encode(decoded, seed, arm, glyphs)
            assert rebuilt == body
            if physical is not None:
                values, coordinates, lengths, rows = physical[panel]
                assert independent.pack((values[0],) + rebuilt, coordinates, lengths) == rows
            assert decoded.isprintable()
            texts.append(decoded)
        outputs[f"{seed}/{arm}"] = tuple(texts)
    return outputs


def descriptors(texts):
    ordinary = [sum(c in model.ORDINARY for c in text) for text in texts]
    longest = max(
        (sum(1 for _ in chars) for text in texts for same, chars in groupby(text, model.ORDINARY.__contains__) if same),
        default=0,
    )
    return {"ordinary_cells": sum(ordinary), "ordinary_by_panel": ordinary, "longest_ordinary": longest}


def render(outputs, path):
    with path.open("w", encoding="utf-8") as file:
        for setting, text in outputs.items():
            file.write(f"[{setting}]\n")
            for name, body in zip(NICKNAMES, text):
                file.write(f"{name} ({len(body)}): |{body}|\n")
            file.write("\n")


def main():
    start_utc, start = now(), perf_counter()
    plants = qualify()
    formatter = audit_formatter()
    eyes, frames, glyphs, physical = read_eyes()
    actual = replay_menu(eyes, glyphs, physical)
    render(actual, RESULTS / "eye_candidates.txt")
    draws = []
    null_outputs = []
    for packet, summary in histogram_nulls(eyes):
        output = replay_menu(packet, glyphs)
        summary["descriptors"] = {key: descriptors(text) for key, text in output.items()}
        draws.append(summary)
        null_outputs.append(output)
    dump(BULK / "histogram_outputs.json", null_outputs)
    selected = {}
    selected_texts = {}
    for key in actual:
        def rank(draw):
            numbers = draw["descriptors"][key]
            return numbers["longest_ordinary"], numbers["ordinary_cells"], -draw["draw"]
        row = max(draws, key=rank)
        selected[key] = row["draw"]
        selected_texts[f"{key}; histogram draw {row['draw']}"] = null_outputs[row["draw"] - 1][key]
    render(selected_texts, BULK / "histogram_selected.txt")
    summary = {
        "start_utc": start_utc, "end_utc": now(), "wall_seconds": perf_counter() - start,
        "input_pins": [fingerprint(DERIVED / path) for path in ("trigrams.csv", "messages.json")],
        "master_seed": MASTER_SEED, "plants": plants, "formatter": formatter,
        "chart": glyphs, "frames": frames, "body_lengths": list(map(len, eyes)),
        "eye_distinct_packets": len(set(actual.values())),
        "eye_desc": {key: descriptors(text) for key, text in actual.items()},
        "eye_body_replays": len(actual) * len(eyes),
        "eye_pupil_replays": len(actual) * sum(3 * (len(body) + 1) for body in eyes),
        "histogram_body_replays": len(draws) * len(actual) * len(eyes),
        "histogram_selected": selected, "histogram_draws": draws,
        "output_pins": [fingerprint(path) for path in (
            RESULTS / "eye_candidates.txt", BULK / "histogram_outputs.json",
            BULK / "histogram_selected.txt",
        )],
    }
    dump(RESULTS / "trial.json", summary)
    print(json.dumps({key: value for key, value in summary.items()
                      if key not in {"plants", "formatter", "histogram_draws"}}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
