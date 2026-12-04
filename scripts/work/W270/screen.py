"""Run the frozen W270 literal schedules, plants and matched packets."""

import csv
import hashlib
import json
import random
import sys
import time
from collections import Counter
from dataclasses import dataclass
from itertools import product
from pathlib import Path

import replay


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, load, triangles
from latin_homophonic_search import constrained_shuffle


MESSAGES = ROOT / "data/derived/messages.json"
CSV = ROOT / "data/derived/trigrams.csv"
RESULT = ROOT / "results/work/W270"
GENERATED = ROOT / "generated/work_W270/scratch"
HEAD = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
ALPHABET = (HEAD + "".join(chr(i) for i in range(32, 127) if chr(i) not in HEAD))[:83]
RANK = {c: i for i, c in enumerate(ALPHABET)}
WEST = ("BLOOD", "WHITE", "YOLK")
EAST = ("BLOOD", "YOLK", "WHITE")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
PREFIX = 24
SEED = 20261203270
NULL_COUNT = 39


@dataclass(frozen=True)
class Setting:
    id: str
    west: tuple
    east: tuple
    sign: int
    feedback: bool
    concatenated: bool

    def order(self, name):
        return self.west if name.startswith("west") else self.east


def build_menu():
    assignments = (
        ("lore", WEST, EAST, False),
        ("exchanged", EAST, WEST, False),
        ("shared-WY", WEST, WEST, False),
        ("shared-YW", EAST, EAST, False),
        ("concat-WY", WEST, WEST, True),
        ("concat-YW", EAST, EAST, True),
    )
    for label, west, east, concatenated in assignments:
        steps = (False,) if concatenated else (False, True)
        for sign, feedback in product((1, -1), steps):
            setting_id = f"{label}/{sign:+d}/{'feedback' if feedback else 'unit'}"
            yield Setting(setting_id, west, east, sign, feedback, concatenated)


MENU = tuple(build_menu())


@dataclass(frozen=True)
class Panel:
    name: str
    frame: int
    body: tuple
    row_lengths: tuple
    reference_geometry: tuple
    geometry: tuple
    pupils: tuple


def decode(body, glyph_rank, order, setting):
    words = ("".join(order),) if setting.concatenated else order
    ranks = [[RANK[c] for c in word] for word in words]
    cursors = [0] * len(words)
    plaintext = []
    for t, glyph in enumerate(body):
        lane = t % len(words)
        key = ranks[lane][cursors[lane]]
        p = (glyph_rank[glyph] - setting.sign * key) % 83
        plaintext.append(ALPHABET[p])
        step = 1 + (p % 5 if setting.feedback else 0)
        cursors[lane] = (cursors[lane] + step) % len(words[lane])
    return "".join(plaintext)


def metadata(records):
    return tuple((item["row_pair"], item["type"], tuple(map(tuple, item["coordinates"])))
                 for item in records)


def read_packets():
    by_name = {name: [] for name in NAMES}
    with CSV.open(encoding="utf-8", newline="") as handle:
        for record in csv.DictReader(handle):
            triples = by_name[record["message"]]
            digits = record["digits_base5"]
            assert len(digits) == 3 and set(digits) <= set("01234")
            assert int(record["index"]) == len(triples)
            assert int(record["value"]) == int(digits, 5)
            triples.append(record)

    messages = load()
    panels = []
    for index, name in enumerate(NAMES):
        msg = messages[name]
        rows = msg["rows"]
        row_lengths = tuple(map(len, rows))
        geometry = replay.layout(row_lengths)
        pupils = tuple(map(tuple, rows))
        frame, *body = msg["values"]
        values = (frame, *body)
        assert msg["engine_id"] == index
        assert msg["side"] == name[:-1] and msg["ordinal"] == int(name[-1])
        assert msg["rendered_stream"] == "".join("".join(map(str, row)) + "5" for row in rows)
        assert msg["glyphs"] == [
            {"row": r, "col": c, "x2": 2 * c + r % 2, "orientation": digit}
            for r, line in enumerate(rows) for c, digit in enumerate(line)
        ]
        assert msg["trigrams"] == triangles(rows)
        reference_geometry = metadata(msg["trigrams"])
        assert geometry == reference_geometry
        assert replay.scatter(values, row_lengths, geometry) == pupils
        csv_geometry = tuple((int(cell["row_pair"]), cell["type"]) for cell in by_name[name])
        assert csv_geometry == tuple((pair, kind) for pair, kind, _ in geometry)
        assert values == tuple(int(cell["digits_base5"], 5) for cell in by_name[name])
        assert values == tuple(item["value"] for item in msg["trigrams"])
        assert body[0] == 66 and all(a != b for a, b in zip(body, body[1:]))
        panels.append(Panel(name, frame, tuple(body), row_lengths, reference_geometry, geometry, pupils))
    assert tuple(len(panel.body) for panel in panels) == LENGTHS
    return tuple(panels)


def reference_pupils(values, row_lengths, reference_geometry):
    """Use canonical triad coordinates and place values for target rows."""
    rows = [[-1] * length for length in row_lengths]
    for value, (_, _, coords) in zip(values, reference_geometry):
        digits = (value // 25, value // 5 % 5, value % 5)
        for (r, c), digit in zip(coords, digits):
            rows[r][c] = digit
    assert all(-1 not in row for row in rows)
    return tuple(map(tuple, rows))


def run_body(panel, chart, glyph_rank, setting):
    order = setting.order(panel.name)
    plain = decode(panel.body, glyph_rank, order, setting)
    encoded, wrap_visits = replay.forward(plain, order, setting.sign, setting.feedback,
                                          chart, setting.concatenated)
    assert encoded == panel.body, (setting.id, panel.name)
    assert replay.scatter((panel.frame, *encoded), panel.row_lengths, panel.geometry) == panel.pupils
    return plain, wrap_visits


def synthetic_row_lengths(raw_length):
    full_pairs, tail = divmod(raw_length, 16)
    widths = (24, 24) * full_pairs
    if tail:
        blocks, up_only = divmod(tail, 2)
        widths += (3 * blocks + 2 * up_only, 3 * blocks + up_only)
    return widths


def plant_packet(arm):
    english = ("THE KEEPER WENT DOWN TO THE WATER AND FOUND THE BOAT TIED TO THE OLD PIER. "
               "SHE WAITED THERE UNTIL THE LAST LIGHT WENT OUT IN THE HOUSE BY THE BRIDGE. ")
    finnish = ("AAMULLA VENE ODOTTI LAITURIN VIERESSÄ. LAPSET KANTOIVAT EVÄÄT RANTAAN "
               "JA KATSOIVAT, KUINKA AURINKO NOUSI JÄRVEN TAKAA. SITTEN HE LÄHTIVÄT MATKAAN. ")
    for i, length in enumerate(LENGTHS):
        if arm == "prose":
            plain = ((english if i % 2 == 0 else finnish) * 2)[:length]
        elif arm == "all-ranks":
            plain = "".join(ALPHABET[(t + i * 11) % 83] for t in range(length))
        else:
            # First all steps are one, then each lane sees non-unit and multiwrap steps.
            plain = "".join(ALPHABET[(5 * (t + i) % 80) if t < 63 else (t + 3 * i) % 83]
                            for t in range(length))
        yield i, plain


def qualify():
    assert ALPHABET == replay.ALPHABET and len(RANK) == 83
    chart = tuple(g for g in range(125) if g % 3 != 1)
    glyph_rank = {g: i for i, g in enumerate(chart)}
    hand_plain = "AZ ÖBDEAo"
    hand = {"lore/+1/unit": (1, 47, 53, 39, 8, 17, 18, 8, 10),
            "lore/+1/feedback": (1, 47, 53, 39, 8, 17, 5, 19, 13)}
    for setting in MENU:
        if setting.id in hand:
            glyphs = tuple(chart[i] for i in hand[setting.id])
            assert decode(glyphs, glyph_rank, WEST, setting) == hand_plain
            assert replay.forward(hand_plain, WEST, 1, setting.feedback, chart)[0] == glyphs
    counts = Counter()
    for arm in ("prose", "all-ranks", "feedback-stress"):
        for i, plain in plant_packet(arm):
            name, frame = NAMES[i], 110 + i
            row_lengths = synthetic_row_lengths(len(plain) + 1)
            blank = [[0] * n for n in row_lengths]
            reference = metadata(triangles(blank))
            geometry = replay.layout(row_lengths)
            assert reference == geometry
            for setting in MENU:
                order = setting.order(name)
                body, _ = replay.forward(plain, order, setting.sign, setting.feedback,
                                         chart, setting.concatenated)
                expected_pupils = reference_pupils((frame, *body), row_lengths, reference)
                assert tuple(t["value"] for t in triangles(list(map(list, expected_pupils)))) == (frame, *body)
                panel = Panel(name, frame, body, row_lengths, reference, geometry, expected_pupils)
                decoded, visits = run_body(panel, chart, glyph_rank, setting)
                assert decoded == plain
                counts[arm] += 1
                if arm == "feedback-stress":
                    words = ("".join(order),) if setting.concatenated else order
                    assert visits == [set(range(len(word))) for word in words]
                    counts["wrapped_registers"] += len(words)
    return dict(counts)


def null_packets(eye, prefix=PREFIX, seed=SEED):
    rng = random.Random(seed)
    tails = [p.body[prefix:] for p in eye]
    for index in range(1, NULL_COUNT + 1):
        draw_log = []
        for _ in range(100):
            seed = rng.getrandbits(64)
            shuffled, attempts = constrained_shuffle(tails, seed)
            draw_log.append([seed, attempts])
            if all(p.body[prefix - 1] != tail[0] for p, tail in zip(eye, shuffled)):
                break
        else:
            raise RuntimeError(f"{prefix}-cell-prefix null {index} exceeded the packet cap")
        panels = []
        changes = 0
        for panel, tail in zip(eye, shuffled):
            body = panel.body[:prefix] + tuple(tail)
            assert Counter(body) == Counter(panel.body)
            assert all(a != b for a, b in zip(body, body[1:]))
            changes += sum(a != b for a, b in zip(body, panel.body))
            expected = reference_pupils((panel.frame, *body), panel.row_lengths, panel.reference_geometry)
            panels.append(Panel(panel.name, panel.frame, body, panel.row_lengths,
                                panel.reference_geometry, panel.geometry, expected))
        yield tuple(panels), {"id": index, "attempts": draw_log, "changed_cells": changes}


def run_packet(panels, chart):
    glyph_rank = {g: i for i, g in enumerate(chart)}
    return {setting.id: [run_body(p, chart, glyph_rank, setting)[0] for p in panels] for setting in MENU}


def basic_count(texts):
    return sum(c in HEAD for body in texts for c in body)


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def digest(path):
    return {"bytes": path.stat().st_size, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def main():
    start = time.monotonic()
    controls = qualify()
    if sys.argv[1:] == ["--qualify"]:
        print(controls)
        return
    assert not sys.argv[1:]
    eye = read_packets()
    chart = tuple(sorted({g for p in eye for g in p.body}))
    assert len(chart) == len(ALPHABET)
    eye_outputs = run_packet(eye, chart)
    null_outputs, draws = [], []
    for packet, draw in null_packets(eye):
        null_outputs.append(run_packet(packet, chart))
        draws.append(draw)

    settings = []
    selected_outputs = []
    for setting in MENU:
        key = setting.id
        counts = [basic_count(result[key]) for result in null_outputs]
        best = max(range(NULL_COUNT), key=counts.__getitem__)
        settings.append({**vars(setting), "eye_basic_count": basic_count(eye_outputs[key]),
                         "null_basic_counts": counts, "selected_null": best + 1})
        selected_outputs.append({"setting": key, "eye": dict(zip(NAMES, eye_outputs[key])),
                                 "selected_null": best + 1,
                                 "null": dict(zip(NAMES, null_outputs[best][key]))})

    GENERATED.mkdir(parents=True, exist_ok=True)
    RESULT.mkdir(parents=True, exist_ok=True)
    all_outputs = GENERATED / "all_outputs.json"
    write_json(all_outputs, {"panel_order": NAMES, "eye": eye_outputs, "nulls": null_outputs})
    selected = RESULT / "selected_outputs.json"
    write_json(selected, selected_outputs)
    panels_per_packet = len(eye)
    body_cells = sum(LENGTHS)
    packet_settings = (1 + NULL_COUNT) * len(MENU)
    write_json(RESULT / "screen.json", {
        "source_inputs": {str(p.relative_to(ROOT)): digest(p) for p in (MESSAGES, CSV)},
        "artifacts": {str(p.relative_to(ROOT)): digest(p) for p in (all_outputs, selected)},
        "alphabet": ALPHABET, "chart": chart, "frames": dict(zip(NAMES, (p.frame for p in eye))),
        "body_lengths": dict(zip(NAMES, LENGTHS)), "controls": controls, "prefix": PREFIX,
        "null_seed": SEED, "null_draws": draws, "settings": settings,
        "replay": {"eye_and_null_bodies": packet_settings * panels_per_packet,
                   "body_cells": packet_settings * body_cells,
                   "physical_pupils_including_frame": 3 * packet_settings * (body_cells + panels_per_packet)},
        "wall_seconds": time.monotonic() - start,
    })
    print(f"Replayed {packet_settings * panels_per_packet} Eye and null bodies, plus {sum(controls[k] for k in ('prose', 'all-ranks', 'feedback-stress'))} plants.")


if __name__ == "__main__":
    main()
