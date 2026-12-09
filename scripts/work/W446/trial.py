"""W446 fixed 5-by-6 Magick routes, supplied-key controls and matched twins."""

import csv
import hashlib
import json
import math
import random
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts/work/W060"))
from work.W060 import gate as w060
from work.W060 import solver as w060_solver
sys.path.pop(0)

from corpus import NAMES
from work.W446 import coordinate_replay as replay


NOTE = ROOT / "notes/work/WORK_W446.md"
SOURCE = ROOT / "notes/gather/GATHER_2213.md"
CSV = ROOT / "data/derived/trigrams.csv"
JSON = ROOT / "data/derived/messages.json"
FREEZE_W060 = ROOT / "results/work/W060/freeze.json"
RESULTS = ROOT / "results/work/W446"
BULK = ROOT / "generated/work_W446/scratch"
LABELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (97, 101, 116, 100, 135, 122, 117, 118, 112)
FRAME_LEN = 2
PREFIX_END = 25  # Raw slice includes the raw frame and body indexes 0 through 23.
LANGUAGES = ("EN", "FI")
CONTROL_ARMS = ("histogram", "euler")
LAYOUTS = ("row_column", "column_row")
DRAWS = 39
SEED = 20261203446
MOD = 83
OUTER, INNER = "MGICK", "MAGICK"
NATURAL_ROWS, NATURAL_COLUMNS = tuple(range(5)), tuple(range(6))
ALPHABET = w060_solver.ALPHABET


@dataclass(frozen=True)
class Setting:
    name: str
    layout: str
    rows: tuple
    columns: tuple


@dataclass(frozen=True)
class Panel:
    values: tuple
    message: dict
    physical: object


def alphabetical(key):
    return tuple(sorted(range(len(key)), key=key.__getitem__))


def fixed_menu():
    rows, columns = alphabetical(OUTER), alphabetical(INNER)
    menu = []
    for layout in LAYOUTS:
        for direction, order in (("printed", 1), ("reversed", -1)):
            for keyed in ("both", "outer", "inner"):
                outer = rows[::order] if keyed != "inner" else NATURAL_ROWS
                inner = columns[::order] if keyed != "outer" else NATURAL_COLUMNS
                menu.append(Setting(f"{layout}_{direction}_{keyed}", layout, outer, inner))
    return tuple(menu)


MENU = fixed_menu()


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def digest(content):
    return hashlib.sha256(content).hexdigest()


def pin(path):
    data = path.read_bytes()
    return {"path": str(path.relative_to(ROOT)), "bytes": len(data), "sha256": digest(data)}


def write_json(path, record):
    path.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def followup_protocol(number):
    tail = NOTE.read_text().split(f"### Follow-up {number} ", 1)[1]
    return tail.split("\n### Follow-up ", 1)[0].split("\n## Results\n", 1)[0]


@lru_cache(maxsize=None)
def block_map(width, setting):
    """List the plaintext index of each wire slot, by walking the grid."""
    if setting.layout == "row_column":
        return tuple(6 * row + col for col in setting.columns for row in setting.rows
                     if 6 * row + col < width)
    filled = [[None] * 6 for _ in range(5)]
    source = 0
    for row in range(5):
        for col in setting.columns:
            if 6 * row + col < width:
                filled[row][col] = source
                source += 1
    return tuple(filled[row][col] for row in setting.rows for col in range(6)
                 if filled[row][col] is not None)


def decode(payload, setting, ranks):
    result = bytearray(len(payload))
    for first in range(0, len(payload), 30):
        block = payload[first:first + 30]
        for glyph, source in zip(block, block_map(len(block), setting)):
            result[first + source] = ranks[glyph]
    return bytes(result)


def encode(plaintext, setting, chart, frame):
    wire = list(frame)
    for first in range(0, len(plaintext), 30):
        block = plaintext[first:first + 30]
        wire.extend(chart[block[i]] for i in block_map(len(block), setting))
    return tuple(wire)


def text_for(ranks):
    return "".join(ALPHABET[rank] for rank in ranks)


def direct_table(training):
    grams = Counter(zip(training, training[1:], training[2:]))
    contexts = Counter(zip(training, training[1:-1]))

    @lru_cache(maxsize=None)
    def lookup(gram):
        return math.log((grams[gram] + 1) / (contexts[gram[:2]] + MOD))

    return lookup


def models():
    frozen = {entry["path"]: entry for entry in json.loads(FREEZE_W060.read_text())["inputs"]}
    tables, independent, heldout, pins = {}, {}, {}, {}
    for language in LANGUAGES:
        source = pin(w060.EDITIONS[language])
        assert source == frozen[source["path"]]
        training, heldout[language] = w060.halves(language)
        table = w060_solver.likelihood_table(training)
        independent[language] = direct_table(training)
        tables[language] = table
        if sys.byteorder != "little":
            table = table[:]
            table.byteswap()
        checksum = digest(table.tobytes())
        expected = frozen[f"generated/work_W060/{language}.f64"]["sha256"]
        pins[language] = {"source": source, "training_length": len(training),
                          "heldout_length": len(heldout[language]), "table_sha256": checksum,
                          "w060_table_sha256": expected, "table_matches_w060": checksum == expected}
    return tables, independent, heldout, pins


def score(rows, tables, independent):
    grams = [x * MOD**2 + y * MOD + z for row in rows
             for x, y, z in zip(row, row[1:], row[2:])]
    replayed = [(row[i], row[i + 1], row[i + 2]) for row in rows for i in range(len(row) - 2)]
    assert len(grams) == len(replayed)
    scores = {}
    for language in LANGUAGES:
        actual = math.fsum(map(tables[language].__getitem__, grams))
        assert actual == math.fsum(map(independent[language], replayed))
        scores[language] = actual
    return scores


def preflight(tables, independent, heldout, menu=MENU):
    source = next(line for line in SOURCE.read_text().splitlines() if line.startswith("| F2213-45 "))
    assert 'outer spells "MGICK" repeating, the inner "MAGICK" repeating' in source
    assert alphabetical(OUTER) == (3, 1, 2, 4, 0) and alphabetical(INNER) == (1, 4, 2, 3, 5, 0)
    assert ALPHABET == "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ !\"#$%&'()*+,-./0123456789:;<=>?@[\\]^_`abcdefghijklmno"

    hand = {
        ("row_column", 8): (7, 1, 4, 2, 3, 5, 6, 0),
        ("column_row", 8): (7, 6, 5, 0, 2, 3, 1, 4),
        ("row_column", 13): (7, 1, 10, 4, 8, 2, 9, 3, 11, 5, 6, 12, 0),
        ("column_row", 13): (11, 6, 8, 9, 7, 10, 12, 5, 0, 2, 3, 1, 4),
    }
    for layout in LAYOUTS:
        setting = next(setting for setting in MENU if setting.name == f"{layout}_printed_both")
        for width in (8, 13):
            assert block_map(width, setting) == hand[layout, width]
            assert replay.block_map(width, layout, setting.rows, setting.columns) == hand[layout, width]

    chart = tuple(sorted([66, *random.Random(44683).sample([v for v in range(125) if v != 66], 82)]))
    assert chart != tuple(range(83))
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    frame = (124, 66)
    width_checks = 0
    for setting in menu:
        for width in range(1, 31):
            probe = bytes(range(width))
            wire = replay.forward(probe, setting, chart, frame)
            assert block_map(width, setting) == replay.block_map(width, setting.layout, setting.rows, setting.columns)
            assert sorted(block_map(width, setting)) == list(range(width))
            assert wire == encode(probe, setting, chart, frame)
            assert decode(wire[FRAME_LEN:], setting, ranks) == probe
            width_checks += 1
        probe = bytes(range(MOD))
        wire = replay.forward(probe, setting, chart, frame)
        assert wire == encode(probe, setting, chart, frame)
        assert decode(wire[FRAME_LEN:], setting, ranks) == probe

    plant_results = []
    for language, seed in zip(LANGUAGES, (44601, 44602)):
        rng = random.Random(seed)
        source = heldout[language]
        used = []
        for draw in range(1, 3):
            windows = []
            for length in LENGTHS:
                for _ in range(256):
                    start = rng.randrange(len(source) - length + 1)
                    end = start + length
                    if all(end <= lo or start >= hi for lo, hi in used):
                        used.append((start, end))
                        windows.append((start, end))
                        break
                else:
                    raise RuntimeError("Synthetic window cap reached")
            plaintext = [source[lo:hi] for lo, hi in windows]
            truth = score(plaintext, tables, independent)
            for setting in menu:
                wire = [replay.forward(row, setting, chart, frame) for row in plaintext]
                assert wire == [encode(row, setting, chart, frame) for row in plaintext]
                assert [decode(row[FRAME_LEN:], setting, ranks) for row in wire] == plaintext
                offers = {}
                for candidate in menu:
                    decoded = [decode(row[FRAME_LEN:], candidate, ranks) for row in wire]
                    assert wire == [replay.forward(row, candidate, chart, frame) for row in decoded]
                    offers[candidate.name] = max(score(decoded, tables, independent).values())
                assert offers[setting.name] == max(truth.values())
                best = max(offers.values())
                plant_results.append({"language": language, "draw": draw, "seed": seed,
                                      "windows": windows, "setting": setting.name, "scores": truth,
                                      "best": [name for name, value in offers.items() if value == best],
                                      "wire_double_count": sum(a == b for row in wire
                                                               for a, b in zip(row[1:], row[2:]))})
    return {"width_checks": width_checks, "all_rank_checks": len(menu), "hand_vectors": len(hand),
            "plant_bodies": 9 * len(plant_results), "plant_results": plant_results}


def load_eyes():
    csv_panels = {name: [] for name in NAMES}
    with CSV.open(newline="", encoding="utf-8") as file:
        for item in csv.DictReader(file):
            csv_panels[item["message"]].append(item)
    messages = json.loads(JSON.read_text(encoding="utf-8"))["messages"]
    panels = []
    for name, length in zip(NAMES, LENGTHS):
        entries = csv_panels[name]
        assert len(entries) == length + FRAME_LEN
        message = messages[name]
        physical = replay.read_physical(message)
        assert tuple(int(item["index"]) for item in entries) == tuple(range(len(entries)))
        assert tuple((int(item["row_pair"]), item["type"]) for item in entries) == physical.csv_places
        digits = tuple(tuple(map(int, item["digits_base5"])) for item in entries)
        values = tuple(int(item["value"]) for item in entries)
        assert digits == physical.digits
        assert values == physical.values == tuple(int(item["digits_base5"], 5) for item in entries)
        assert physical.sites == tuple(tuple(map(tuple, trigram["coordinates"]))
                                       for trigram in message["trigrams"])
        assert physical.rows == replay.target_rows(values, message)
        assert values[1] == 66 and no_doubles(values[1:])
        panels.append(Panel(values, message, physical))
    chart = tuple(sorted({glyph for panel in panels for glyph in panel.values[1:]}))
    assert len(chart) == MOD
    return panels, chart


def no_doubles(body):
    return all(a != b for a, b in zip(body, body[1:]))


def bigrams(body):
    return Counter(zip(body, body[1:]))


def histogram_twin(values, rng):
    opening = values[:PREFIX_END]
    mutable = list(values[PREFIX_END:])
    for attempt in range(1, 10_001):
        rng.shuffle(mutable)
        twin = opening + tuple(mutable)
        if no_doubles(twin[1:]):
            return twin, attempt
    raise RuntimeError("Histogram control cap reached")


def audit_twin(base, twin, arm):
    assert len(twin) == len(base) and twin[:PREFIX_END] == base[:PREFIX_END]
    assert no_doubles(twin[1:]) and Counter(twin[1:]) == Counter(base[1:])
    if arm == "euler":
        assert twin[PREFIX_END] == base[PREFIX_END] and twin[-1] == base[-1]
        assert bigrams(twin[1:]) == bigrams(base[1:])


def sample_controls(eye):
    master = random.Random(SEED)
    for arm in CONTROL_ARMS:
        distinct = {eye}
        for draw in range(1, DRAWS + 1):
            seed = master.getrandbits(64)
            rng = random.Random(seed)
            packet, attempts, changed = [], [], []
            for values in eye:
                if arm == "histogram":
                    twin, tries = histogram_twin(values, rng)
                else:
                    twin = values[:PREFIX_END] + tuple(w060.euler_draw(values[PREFIX_END:], rng))
                    tries = 1
                audit_twin(values, twin, arm)
                attempts.append(tries)
                changed.append(sum(a != b for a, b in zip(values, twin)))
                packet.append(twin)
            packet = tuple(packet)
            assert packet not in distinct
            distinct.add(packet)
            yield arm, draw, packet, {"seed": seed, "attempts": attempts, "changed": changed,
                                      "wire_sha256": digest(b"".join(map(bytes, packet)))}


def evaluate(packet, panels, chart, menu, tables, independent):
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    expected_rows = [replay.target_rows(raw, panel.message) for raw, panel in zip(packet, panels)]
    result = {}
    for setting in menu:
        decoded = [decode(wire[FRAME_LEN:], setting, ranks) for wire in packet]
        texts = list(map(text_for, decoded))
        for text, raw, target, panel in zip(texts, packet, expected_rows, panels):
            forward = replay.forward(tuple(map(ALPHABET.index, text)), setting, chart, raw[:FRAME_LEN])
            assert forward == raw
            assert replay.physical_replay(forward, panel.physical) == target
        scores = score(decoded, tables, independent)
        result[setting.name] = {"scores": scores, "score": max(scores.values()), "texts": texts}
    return result


def run_menu(panels, chart, menu, tables, independent, controls, stem):
    eye = tuple(panel.values for panel in panels)
    selected, draws, draw_winners = {}, {}, {}
    layouts = dict.fromkeys(setting.layout for setting in menu)
    menu_order = {setting.name: i for i, setting in enumerate(menu)}
    groups = {"all": set(menu_order)}
    for layout in layouts:
        groups[layout] = {setting.name for setting in menu if setting.layout == layout}
    eye_output = evaluate(eye, panels, chart, menu, tables, independent)
    path = BULK / f"{stem}_controls.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as bulk:
        for arm, draw, packet, metadata in controls:
            output = evaluate(packet, panels, chart, menu, tables, independent)
            bulk.write(json.dumps({"arm": arm, "draw": draw, "output": output}, ensure_ascii=False) + "\n")
            draws.setdefault(arm, []).append({"draw": draw, **metadata,
                                              "scores": {name: row["score"] for name, row in output.items()}})
            selected.setdefault(arm, {})
            for group, declarations in groups.items():
                name = max((name for name in output if name in declarations), key=lambda x: output[x]["score"])
                record = {"draw": draw, "setting": name, **output[name]}
                if group == "all":
                    draw_winners.setdefault(arm, []).append({"draw": draw, "setting": name, "score": record["score"]})
                if group not in selected[arm] or record["score"] > selected[arm][group]["score"]:
                    selected[arm][group] = record
    for arm in selected:
        for group, winner in selected[arm].items():
            expected = min((-value, row["draw"], menu_order[name], name)
                           for row in draws[arm] for name, value in row["scores"].items() if name in groups[group])
            assert (winner["score"], winner["draw"], winner["setting"]) == (-expected[0], expected[1], expected[3])
    packets = 1 + sum(map(len, draws.values()))
    return {"eye": eye_output, "selected": selected, "draw_winners": draw_winners, "draws": draws,
            "bulk_controls": pin(path), "replayed_bodies": len(menu) * len(panels) * packets,
            "replayed_raw_glyphs": len(menu) * sum(len(panel.values) for panel in panels) * packets}


def main():
    started, start = utc(), perf_counter()
    protocol = NOTE.read_text().split("## Test as fixed before running\n", 1)[1].split("\n## What was run\n", 1)[0]
    tables, independent, heldout, pins = models()
    tests = preflight(tables, independent, heldout)
    panels, chart = load_eyes()
    eyes = tuple(panel.values for panel in panels)
    result = run_menu(panels, chart, MENU, tables, independent, sample_controls(eyes), "primary")
    write_json(RESULTS / "primary.json", {"start_utc": started, "end_utc": utc(),
               "wall_seconds": perf_counter() - start, "protocol_section_sha256": digest(protocol.encode()),
               "code": [pin(HERE / filename) for filename in ("trial.py", "coordinate_replay.py")],
               "carriers": [pin(CSV), pin(JSON)], "score_models": pins, "preflight": tests,
               "menu": [vars(setting) for setting in MENU], "labels": LABELS, "chart": chart,
               "frames": [panel.values[:FRAME_LEN] for panel in panels],
               "payload_lengths": LENGTHS, "trigrams_per_score": sum(LENGTHS) - 2 * len(LENGTHS), **result})


if __name__ == "__main__":
    main()
