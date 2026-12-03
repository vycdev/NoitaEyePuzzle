"""Fit-free W118 trial, with a preflight that never opens the Eye inputs."""

import csv
import hashlib
import itertools
import json
import math
import random
import subprocess
import sys
from collections import Counter
from pathlib import Path
from time import perf_counter

import oracle

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
W060 = HERE.parent / "W060"
sys.path.insert(0, str(W060))
import gate as w060_gate
from solver import ALPHABET, LENGTHS

NOTE = ROOT / "notes/work/WORK_W118.md"
RESULT = ROOT / "results/work/W118"
BULK = ROOT / "generated/work_W118"
MESSAGES = ROOT / "data/derived/messages.json"
TRIGRAMS = ROOT / "data/derived/trigrams.csv"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
HEADS = {"K": "KANTELE", "H": "HAUIN SUUREN LEUKALUUSTA"}
SYMBOLS = (*ALPHABET, None)
SEED = 20261203118


def now():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def write_json(path, data):
    with path.open("w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
        handle.write("\n")


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pinned_inputs():
    paths = [HERE / "trial.py", HERE / "oracle.py", W060 / "solver.py", W060 / "gate.py",
             W060 / "replay.py", *w060_gate.EDITIONS.values()]
    fixed_text = NOTE.read_text(encoding="utf-8").split("## Test as fixed before running\n", 1)[1]
    fixed_text = fixed_text.split("## What was run\n", 1)[0].encode("utf-8")
    return {
        "protocol": hashlib.sha256(fixed_text).hexdigest(),
        "files": {str(path.relative_to(ROOT)): sha256(path) for path in paths},
    }


class Layout:
    def __init__(self, height, width, order):
        self.height = height
        self.width = width
        self.name = f"{height}x{width}-{order}"
        self.left, self.right = (
            tuple(dict.fromkeys((*HEADS[code].replace(" ", ""), *SYMBOLS)))
            for code in order
        )
        self.left_pos = {symbol: divmod(i, width) for i, symbol in enumerate(self.left)}
        self.right_pos = {symbol: divmod(i, width) for i, symbol in enumerate(self.right)}
        self.oracle_left, self.oracle_right = (
            oracle.chart(HEADS[code], ALPHABET, width) for code in order
        )
        self.forward, self.inverse = oracle.tables(self.oracle_left, self.oracle_right)

    def encode_pair(self, first, second):
        left_row, left_col = self.left_pos[first]
        right_row, right_col = self.right_pos[second]
        return (self.right[left_row * self.width + right_col],
                self.left[right_row * self.width + left_col])

    def decode_pair(self, first, second):
        right_row, right_col = self.right_pos[first]
        left_row, left_col = self.left_pos[second]
        return (self.left[right_row * self.width + left_col],
                self.right[left_row * self.width + right_col])

    def same_row(self, first, second):
        return self.right_pos[first][0] == self.left_pos[second][0]


def layouts():
    return [Layout(height, width, order) for height, width in ((7, 12), (12, 7))
            for order in ("KH", "HK")]


def apply(text, phase, transform):
    output = list(text)
    for stop in range(phase, len(text) - 1, 2):
        output[stop:stop + 2] = transform(text[stop], text[stop + 1])
    return output


def render(text):
    return "".join("⟂" if symbol is None else symbol for symbol in text)


def has_double(text):
    return any(first == second for first, second in zip(text, text[1:]))


def pair_checks(layout):
    counts = Counter()
    equal_examples = {}
    invalid_examples = {}
    for first, second in itertools.product(SYMBOLS, repeat=2):
        plaintext = (first, second)
        ciphertext = layout.encode_pair(*plaintext)
        assert ciphertext == layout.forward[plaintext]
        assert layout.decode_pair(*plaintext) == layout.inverse[plaintext]
        assert layout.decode_pair(*ciphertext) == plaintext
        same = layout.same_row(*ciphertext)
        if same:
            assert ciphertext == (second, first)
        counts["extended_pairs"] += 1
        counts["same_row_extended"] += same
        if None not in ciphertext and None not in plaintext:
            counts["legal_pairs"] += 1
            counts["same_row_legal"] += same
            if ciphertext[0] == ciphertext[1]:
                key = "same_row_equal" if same else "crossing_equal"
                counts[key] += 1
                equal_examples.setdefault(key, [render(plaintext), render(ciphertext)])
        elif None not in ciphertext:
            counts["forbidden_plaintext_pairs"] += 1
            invalid_examples.setdefault("invalid_plaintext", [render(ciphertext), render(plaintext)])
        elif None not in plaintext:
            counts["forbidden_ciphertext_pairs"] += 1
            invalid_examples.setdefault("invalid_ciphertext", [render(plaintext), render(ciphertext)])
    for symbol in ALPHABET:
        for phase in (0, 1):
            assert apply(symbol, phase, layout.encode_pair) == [symbol]
            assert oracle.apply(symbol, layout.inverse, phase) == [symbol]
    assert counts["legal_pairs"] + counts["forbidden_plaintext_pairs"] == 83**2
    assert counts["legal_pairs"] + counts["forbidden_ciphertext_pairs"] == 83**2
    assert counts["same_row_equal"] + counts["crossing_equal"] == 83
    return {
        "counts": dict(counts), "equal_examples": equal_examples, "invalid_examples": invalid_examples,
        "tables": [render(layout.left), render(layout.right)], "singleton_phase_checks": 166,
    }


def get_books():
    books = {language: w060_gate.halves(language) for language in ("EN", "FI")}
    scores = {}
    for language, (training, _) in books.items():
        counts = Counter(zip(training, training[1:]))
        divisor = len(training) - 1 + len(ALPHABET)**2
        scores[language] = {
            (first, second): math.log((counts[i, j] + 1) / divisor)
            for i, first in enumerate(ALPHABET) for j, second in enumerate(ALPHABET)
        }
    return books, scores


def score_pairs(pairs, scores):
    if not pairs:
        return {}
    result = {}
    for language, lookup in scores.items():
        direct = math.fsum(lookup[first, second] for first, second in pairs) / len(pairs)
        reversed_score = math.fsum(lookup[second, first] for first, second in pairs) / len(pairs)
        result[language] = [direct, reversed_score, reversed_score - direct]
    return result


def diagnostics(pairs, layout, scores):
    same = []
    crossing = []
    for pair in pairs:
        (same if layout.same_row(*pair) else crossing).append(pair)
    return {
        "pairs": len(pairs), "same": len(same),
        "all_scores": score_pairs(pairs, scores),
        "same_scores": score_pairs(same, scores),
        "crossing_scores": score_pairs(crossing, scores),
    }


def paired_text(text, phase):
    return list(zip(text[phase::2], text[phase + 1::2]))


def known_text_checks(books, all_layouts, scores):
    panels = []
    for language, (_, heldout) in books.items():
        starts = [len(heldout) * k // 19 for k in range(1, 19)]
        assert all(starts[k] + LENGTHS[k % 9] <= starts[k + 1] for k in range(17))
        assert starts[-1] + LENGTHS[-1] <= len(heldout)
        for packet in range(2):
            offsets = starts[9 * packet:9 * (packet + 1)]
            bodies = ["".join(ALPHABET[rank] for rank in heldout[start:start + length])
                      for length, start in zip(LENGTHS, offsets)]
            for layout, phase in itertools.product(all_layouts, (0, 1)):
                pairs_by_body = []
                equal_inside, equal_across = 0, 0
                for body in bodies:
                    emitted = apply(body, phase, layout.encode_pair)
                    assert None not in emitted
                    assert emitted == oracle.apply(body, layout.forward, phase)
                    plain = apply(emitted, phase, layout.decode_pair)
                    assert plain == list(body) == oracle.apply(emitted, layout.inverse, phase)
                    assert oracle.apply(plain, layout.forward, phase) == emitted
                    pairs_by_body.append(paired_text(emitted, phase))
                    equal_inside += sum(a == b for a, b in pairs_by_body[-1])
                    equal_across += sum(emitted[i] == emitted[i + 1]
                                        for i in range(len(emitted) - 1)
                                        if i < phase or (i - phase) % 2)
                panels.append({
                    "language": language, "packet": packet, "layout": layout.name, "phase": phase,
                    "body_starts": offsets, "raw_doubles_inside": equal_inside,
                    "raw_doubles_across": equal_across,
                    "diagnostics": diagnostics(list(itertools.chain.from_iterable(pairs_by_body)),
                                               layout, scores),
                })
    return panels


def physical_controls():
    from itertools import product

    controls = 0
    for values in product(range(5), repeat=3):
        up = [[values[0], values[1]], [values[2]]]
        full = [[values[0], values[1], values[0]], [values[2], values[1], values[2]]]
        for rows, expected in ((up, [25 * values[0] + 5 * values[1] + values[2]]),
                               (full, [25 * values[0] + 5 * values[1] + values[2],
                                       25 * values[2] + 5 * values[1] + values[0]])):
            slots = oracle.physical_slots(rows)
            assert oracle.read_physical(rows, slots) == expected
            assert oracle.write_physical(expected, rows, slots) == rows
            controls += 1
    return controls


def load_eyes():
    messages = json.loads(MESSAGES.read_text(encoding="utf-8"))["messages"]
    csv_rows = {name: [] for name in NAMES}
    with TRIGRAMS.open(encoding="utf-8", newline="") as stream:
        for fields in csv.DictReader(stream):
            csv_rows[fields["message"]].append(fields)
    values, physical = [], []
    for name in NAMES:
        panel = messages[name]
        rows = panel["rows"]
        slots = oracle.physical_slots(rows)
        physical_values = oracle.read_physical(rows, slots)
        csv_values = [int(fields["value"]) for fields in csv_rows[name]]
        assert [int(fields["index"]) for fields in csv_rows[name]] == list(range(len(slots)))
        assert physical_values == csv_values == panel["values"]
        assert len(slots) == len(panel["trigrams"]) == len(csv_values)
        for i, (row_pair, direction, cells) in enumerate(slots):
            fields = csv_rows[name][i]
            entry = panel["trigrams"][i]
            digits = [rows[row][column] for row, column in cells]
            assert row_pair == int(fields["row_pair"]) == entry["row_pair"]
            assert direction == fields["type"] == entry["type"]
            assert digits == list(map(int, fields["digits_base5"])) == entry["digits"]
            assert tuple(map(tuple, entry["coordinates"])) == cells
        assert "".join("".join(map(str, row)) + "5" for row in rows) == panel["rendered_stream"]
        values.append(csv_values)
        physical.append((rows, slots, csv_values[0]))
    glyphs = sorted({value for stream in values for value in stream[1:]})
    assert len(glyphs) == len(ALPHABET)
    alphabet = dict(zip(glyphs, ALPHABET))
    body = ["".join(alphabet[value] for value in stream[1:]) for stream in values]
    assert all(not has_double(text) for text in body)
    assert tuple(map(len, body)) == LENGTHS
    return body, glyphs, physical


def null_packets(body):
    rng = random.Random(SEED)
    seen = {tuple(body)}
    for packet_id in range(1, 13):
        packets, attempts = [], []
        for stream in body:
            for attempt in range(1, 4097):
                drawn = list(stream)
                rng.shuffle(drawn)
                if not has_double(drawn):
                    break
            else:
                raise RuntimeError("Null draw reached its attempt cap")
            text = "".join(drawn)
            assert Counter(stream) == Counter(text) and not has_double(text)
            packets.append(text)
            attempts.append(attempt)
        assert tuple(packets) not in seen
        seen.add(tuple(packets))
        yield f"N{packet_id:02}", packets, attempts


def evaluate(packet, layout, phase, scores, physical=None):
    bodies = []
    plaintext = []
    wire_pairs = []
    for name, body in zip(NAMES, packet):
        decoded = apply(body, phase, layout.decode_pair)
        assert decoded == oracle.apply(body, layout.inverse, phase)
        encoded = oracle.apply(decoded, layout.forward, phase)
        assert encoded == list(body) == apply(decoded, phase, layout.encode_pair)
        pairs = paired_text(body, phase)
        wire_pairs.extend(pairs)
        invalid = []
        for i, symbol in enumerate(decoded):
            if symbol is None:
                pair_start = phase + 2 * ((i - phase) // 2)
                invalid.append([i, pair_start, body[pair_start:pair_start + 2],
                                render(decoded[pair_start:pair_start + 2])])
        body_result = {
            "body": name, "sentinel_stops": invalid, "diagnostics": diagnostics(pairs, layout, scores),
        }
        if physical is not None:
            rows, slots, header, raw_for_symbol = physical[len(bodies)]
            encoded_values = [header, *(raw_for_symbol[symbol] for symbol in encoded)]
            independent_rows = oracle.write_physical(encoded_values, rows, slots)
            assert independent_rows == rows
            assert oracle.read_physical(independent_rows, slots) == encoded_values
            body_result["physical_cells"] = sum(map(len, rows))
        bodies.append(body_result)
        plaintext.append(render(decoded))
    return {
        "layout": layout.name, "phase": phase,
        "legal_bodies": sum(not body["sentinel_stops"] for body in bodies),
        "diagnostics": diagnostics(wire_pairs, layout, scores), "bodies": bodies,
    }, plaintext


def controls():
    start = perf_counter()
    timestamp = now()
    pins = pinned_inputs()
    all_layouts = layouts()
    books, scores = get_books()
    checks = {
        "start": timestamp, "pins": pins,
        "digraphs": {layout.name: pair_checks(layout) for layout in all_layouts},
        "known": known_text_checks(books, all_layouts, scores),
        "physical_controls": physical_controls(),
        "source_characters": {key: list(map(len, halves)) for key, halves in books.items()},
    }
    checks.update(end=now(), wall_seconds=perf_counter() - start)
    write_json(RESULT / "controls.json", checks)
    print("Preflight passed", checks["physical_controls"], len(checks["known"]),
          f'{checks["wall_seconds"]:.3f}s')


def eye_trial():
    start = perf_counter()
    timestamp = now()
    control = json.loads((RESULT / "controls.json").read_text(encoding="utf-8"))
    assert control["pins"] == pinned_inputs()
    all_layouts = layouts()
    _, scores = get_books()
    eye_bodies, glyphs, physical_rows = load_eyes()
    raw_for_symbol = dict(zip(ALPHABET, glyphs))
    eye_physical = [(*entry, raw_for_symbol) for entry in physical_rows]
    packets = [("Eye", eye_bodies, None), *null_packets(eye_bodies)]
    reports = {}
    eye_outputs = {}
    admitted_nulls = {}
    for packet_id, bodies, attempts in packets:
        settings = []
        for layout, phase in itertools.product(all_layouts, (0, 1)):
            result, output = evaluate(bodies, layout, phase, scores,
                                      eye_physical if packet_id == "Eye" else None)
            settings.append(result)
            setting = f"{layout.name}-p{phase}"
            if packet_id == "Eye":
                eye_outputs[setting] = output
            elif result["legal_bodies"] == len(NAMES):
                admitted_nulls.setdefault(packet_id, {})[setting] = output
        reports[packet_id] = {"retry_draw_counts": attempts, "settings": settings}
    write_json(BULK / "eye_projections.json", eye_outputs)
    write_json(BULK / "admitted_nulls.json", admitted_nulls)
    assert len(reports) == 13
    receipt = {
        "start": timestamp, "pins": control["pins"],
        "eye_inputs": {str(path.relative_to(ROOT)): sha256(path) for path in (MESSAGES, TRIGRAMS)},
        "rank_to_glyph": glyphs, "names": NAMES, "lengths": LENGTHS,
        "raw_header": [entry[2] for entry in eye_physical], "null_seed": SEED,
        "packets": reports, "end": now(), "wall_seconds": perf_counter() - start,
        "projections": {str(path.relative_to(ROOT)): sha256(path)
                        for path in (BULK / "eye_projections.json", BULK / "admitted_nulls.json")},
    }
    write_json(RESULT / "trial.json", receipt)
    print("Eye legal body counts", [s["legal_bodies"] for s in reports["Eye"]["settings"]])
    print("Admitted nulls", sum(map(len, admitted_nulls.values())))
    print(f'Eye trial completed in {receipt["wall_seconds"]:.3f}s')


if __name__ == "__main__":
    {"controls": controls, "eye": eye_trial}[sys.argv[1]]()
