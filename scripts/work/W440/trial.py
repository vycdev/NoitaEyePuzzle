"""Screen the frozen Sampo counting-out routes without fitting a key."""

import csv
import hashlib
import json
import math
import random
import re
import subprocess
import sys
import time
import unicodedata
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from itertools import groupby
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts/work/W060"))
from work.W060 import gate as w060
from work.W060 import solver as score_model
sys.path.pop(0)

from corpus import NAMES
from lag4_isomorph_precision import EulerSampler
from work.W055.sampo_trial import ALPHABET, TITLES
from work.W440 import literal


RESULTS = ROOT / "results/work/W440"
BULK = ROOT / "generated/work_W440"
SOURCE = ROOT / "notes/gather/GATHER_2213.md"
CSV = ROOT / "data/derived/trigrams.csv"
JSON = ROOT / "data/derived/messages.json"
W060_FREEZE = ROOT / "results/work/W060/freeze.json"
LENGTHS = (97, 101, 116, 100, 135, 122, 117, 118, 112)
LABELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
PREFIX = 24
SEED = 20261209440
REPLICATES = 39
HISTOGRAM_CAP = 10_000
MOD = 83
COUNTS = tuple(sum("A" <= character <= "Z" for character in unicodedata.normalize("NFC", title).upper())
               for title in TITLES)
FRAME = 2
ARMS = ("histogram", "euler")
ALPHABET_RANKS = {character: rank for rank, character in enumerate(ALPHABET)}


@dataclass(frozen=True)
class Setting:
    name: str
    direction: int
    carry: bool
    counts: tuple
    inverse: bool = False
    phase: int = 0


PRIMARY = (
    Setting("forward_row", 1, False, COUNTS),
    Setting("forward_panel", 1, True, COUNTS),
    Setting("backward_row", -1, False, COUNTS),
    Setting("backward_panel", -1, True, COUNTS),
)
BASELINES = (
    Setting("identity", 1, False, (1,)),
    Setting("unit_forward", 1, False, (1,)),
    Setting("unit_backward", -1, False, (1,)),
)
MENU = PRIMARY + BASELINES


@dataclass(frozen=True)
class Panel:
    values: tuple
    widths: tuple
    message: dict
    physical: object


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def digest(content):
    return hashlib.sha256(content).hexdigest()


def write_json(path, value):
    content = (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    path.write_bytes(content)
    return {"bytes": len(content), "sha256": digest(content)}


@lru_cache(maxsize=None)
def indexed_order(width, counts, direction, phase):
    live = list(range(width))
    cursor = 0
    emitted = []
    for step in range(width):
        count = counts[(phase + step) % len(counts)]
        cursor = (cursor + direction * (count - 1)) % len(live)
        emitted.append(live.pop(cursor))
        if direction == -1:
            cursor -= 1
    return tuple(emitted)


def route_blocks(widths, setting):
    offset = 0
    for width in widths:
        phase = setting.phase + (offset if setting.carry else 0)
        order = indexed_order(width, setting.counts, setting.direction, phase % len(setting.counts))
        yield offset, order
        offset += width


def decode(raw, widths, setting, rank_by_glyph):
    payload = raw[FRAME:]
    plaintext_ranks = bytearray(len(payload))
    for start, order in route_blocks(widths, setting):
        for wire, source in enumerate(order):
            if setting.inverse:
                wire, source = source, wire
            plaintext_ranks[start + source] = rank_by_glyph[payload[start + wire]]
    return bytes(plaintext_ranks)


def encode(text, widths, setting, chart, frame):
    result = list(frame) + [None] * len(text)
    for start, order in route_blocks(widths, setting):
        for wire, source in enumerate(order):
            if setting.inverse:
                wire, source = source, wire
            result[FRAME + start + wire] = chart[ALPHABET_RANKS[text[start + source]]]
    return tuple(result)


def text_for(ranks):
    return "".join(ALPHABET[rank] for rank in ranks)


def literal_encode(text, widths, setting, chart, frame):
    return literal.forward(text, widths, setting.counts, setting.direction, setting.carry,
                           chart, frame, setting.inverse, setting.phase)


def no_doubles(values):
    return all(left != right for left, right in zip(values, values[1:]))


def bigrams(values):
    return Counter(zip(values, values[1:]))


def establish_score_models():
    frozen = {entry["path"]: entry for entry in json.loads(W060_FREEZE.read_text())["inputs"]}
    tables, heldout, auditors, pins = {}, {}, {}, {}
    for language, path in w060.EDITIONS.items():
        source_hash = digest(path.read_bytes())
        assert source_hash == frozen[str(path.relative_to(ROOT))]["sha256"]
        training, heldout[language] = w060.halves(language)
        table = score_model.likelihood_table(training)
        if sys.byteorder != "little":
            little_endian = table[:]
            little_endian.byteswap()
        else:
            little_endian = table
        table_hash = digest(little_endian.tobytes())
        expected = frozen[f"generated/work_W060/{language}.f64"]["sha256"]
        pins[language] = {
            "source_sha256": source_hash,
            "table_sha256": table_hash,
            "frozen_table_sha256": expected,
            "matches_frozen_table_bytes": table_hash == expected,
            "training_length": len(training),
            "heldout_length": len(heldout[language]),
        }
        tables[language] = table
        auditors[language] = direct_lookup(training)
    return tables, auditors, heldout, pins


def direct_lookup(training):
    counts = Counter(zip(training, training[1:], training[2:]))
    contexts = Counter((x, y) for x, y, _ in zip(training, training[1:], training[2:]))

    @lru_cache(maxsize=None)
    def lookup(triple):
        return math.log((counts[triple] + 1) / (contexts[triple[:2]] + MOD))

    return lookup


def scores(rows, tables, auditors):
    indexed = [x * MOD**2 + y * MOD + z for row in rows
               for x, y, z in zip(row, row[1:], row[2:])]
    independent = [(row[i], row[i + 1], row[i + 2]) for row in rows for i in range(len(row) - 2)]
    result = {}
    for language in tables:
        result[language] = math.fsum(map(tables[language].__getitem__, indexed))
        assert result[language] == math.fsum(map(auditors[language], independent))
    return result


def confirm_titles():
    source = next(line for line in SOURCE.read_text(encoding="utf-8").splitlines()
                  if line.startswith("| F2213-55 |"))
    title_list = source.split("in order: ", 1)[1].split(', with "Amulet', 1)[0]
    title_list = re.sub(r"\s*\([^)]*\)|\*\*", "", title_list)
    assert tuple(title_list.split(", ")) == TITLES
    assert ALPHABET == literal.ALPHABET == score_model.ALPHABET and len(set(ALPHABET)) == MOD


def validate_routes(heldout, settings=PRIMARY):
    width_checks = 0
    for counts in (COUNTS, (1,)):
        for width in range(1, 41):
            for phase in range(len(COUNTS)):
                for direction in (1, -1):
                    route = indexed_order(width, counts, direction, phase)
                    assert route == literal.circular_order(width, counts, direction, phase)
                    assert set(route) == set(range(width))
                    width_checks += 1
    plants = []
    chart = tuple(sorted([66, *random.Random(44083).sample([v for v in range(125) if v != 66], 82)]))
    rank_by_glyph = {glyph: rank for rank, glyph in enumerate(chart)}
    for setting in settings:
        for packet in range(8):
            for panel, length in enumerate(LENGTHS):
                language = ("EN", "FI")[(packet + panel) % 2]
                start = 1101 + 211 * (len(LENGTHS) * packet + panel)
                expected = heldout[language][start:start + length]
                assert len(expected) == length
                first = 34 + (packet + panel) % 5
                tail = 1 + (len(LENGTHS) * packet + panel) % 19
                widths = (first, 37, length - first - 37 - tail, tail)
                assert min(widths) > 0
                text = text_for(expected)
                frame = (124, 66)
                wire = literal_encode(text, widths, setting, chart, frame)
                assert wire == encode(text, widths, setting, chart, frame)
                assert expected == decode(wire, widths, setting, rank_by_glyph)
                plants.append((setting.name, packet + 1, LABELS[panel], language, start, widths))
    return {"route_order_checks": width_checks, "plant_panel_checks": len(plants), "plants": plants}


def load_eyes():
    fields = {name: [] for name in NAMES}
    with CSV.open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            fields[row["message"]].append(row)
    messages = json.loads(JSON.read_text(encoding="utf-8"))["messages"]
    panels = []
    for name, length in zip(NAMES, LENGTHS):
        rows = fields[name]
        message = messages[name]
        physical = literal.read_physical(message)
        assert tuple(int(row["index"]) for row in rows) == tuple(range(length + FRAME))
        places = tuple((int(row["row_pair"]), row["type"]) for row in rows)
        assert places == physical.csv_places
        triples = tuple(tuple(map(int, row["digits_base5"])) for row in rows)
        assert triples == physical.digits
        values = tuple(int(row["value"]) for row in rows)
        assert values == physical.values == tuple(int(row["digits_base5"], 5) for row in rows)
        assert physical.sites == tuple(tuple(map(tuple, trigram["coordinates"]))
                                       for trigram in message["trigrams"])
        assert literal.target_rows(values, message) == physical.rows
        assert values[1] == 66 and no_doubles(values[1:])
        widths = tuple(sum(1 for _ in sites) for _, sites in groupby(places[FRAME:], key=lambda site: site[0]))
        assert sum(widths) == length
        panels.append(Panel(values, widths, message, physical))
    chart = tuple(sorted({glyph for panel in panels for glyph in panel.values[1:]}))
    assert len(chart) == MOD
    return tuple(panels), chart


def histogram(values, rng):
    fixed = values[:PREFIX + 1]
    tail = list(values[PREFIX + 1:])
    for attempt in range(1, HISTOGRAM_CAP + 1):
        rng.shuffle(tail)
        twin = fixed + tuple(tail)
        if no_doubles(twin[1:]):
            return twin, attempt
    raise RuntimeError("Histogram control reached its cap")


def sample_controls(eye):
    master = random.Random(SEED)
    samplers = [EulerSampler(values[PREFIX:]) for values in eye]
    for arm in ARMS:
        seen = set()
        for draw in range(1, REPLICATES + 1):
            seed = master.getrandbits(64)
            rng = random.Random(seed)
            packet, attempts, mobility = [], [], []
            for values, sampler in zip(eye, samplers):
                if arm == "histogram":
                    twin, tries = histogram(values, rng)
                else:
                    twin = values[:PREFIX] + tuple(sampler.draw(rng))
                    tries = 1
                    assert twin[-1] == values[-1] and bigrams(twin[1:]) == bigrams(values[1:])
                assert twin[:PREFIX + 1] == values[:PREFIX + 1]
                assert len(twin) == len(values) and no_doubles(twin[1:])
                assert Counter(twin[1:]) == Counter(values[1:])
                packet.append(twin)
                attempts.append(tries)
                mobility.append(sum(original != shuffled for original, shuffled in zip(values, twin)))
            packet = tuple(packet)
            assert sum(mobility) > 0 and packet not in seen
            seen.add(packet)
            yield arm, draw, packet, {"seed": seed, "attempts": attempts, "changed": mobility,
                                     "wire_sha256": digest(b"".join(map(bytes, packet)))}


def grade_packet(packet, panels, chart, menu, tables, auditors):
    rank_by_glyph = {glyph: rank for rank, glyph in enumerate(chart)}
    target_rows = [literal.target_rows(raw, panel.message) for raw, panel in zip(packet, panels)]
    result = {}
    for setting in menu:
        ranks = [decode(raw, panel.widths, setting, rank_by_glyph) for raw, panel in zip(packet, panels)]
        plaintext = list(map(text_for, ranks))
        for text, raw, panel, target in zip(plaintext, packet, panels, target_rows):
            forward = literal_encode(text, panel.widths, setting, chart, raw[:FRAME])
            assert forward == raw == encode(text, panel.widths, setting, chart, raw[:FRAME])
            assert literal.physical_replay(forward, panel.physical) == target
        by_language = scores(ranks, tables, auditors)
        result[setting.name] = {"scores": by_language, "score": max(by_language.values()), "texts": plaintext}
    return result


def run_menu(panels, chart, menu, tables, auditors, stem):
    eye = tuple(panel.values for panel in panels)
    eye_output = grade_packet(eye, panels, chart, menu, tables, auditors)
    draws = {arm: [] for arm in ARMS}
    selected = {arm: {} for arm in ARMS}
    path = BULK / f"{stem}_controls.jsonl"
    with path.open("w", encoding="utf-8") as bulk:
        for arm, draw, packet, metadata in sample_controls(eye):
            output = grade_packet(packet, panels, chart, menu, tables, auditors)
            bulk.write(json.dumps({"arm": arm, "draw": draw, "output": output}, ensure_ascii=False) + "\n")
            draws[arm].append({**metadata, "draw": draw, "scores": {name: record["score"]
                                                                   for name, record in output.items()}})
            for name, record in output.items():
                if name not in selected[arm] or record["score"] > selected[arm][name]["score"]:
                    selected[arm][name] = {"draw": draw, **record}
    for arm in ARMS:
        for name in eye_output:
            best = min(draws[arm], key=lambda row: (-row["scores"][name], row["draw"]))
            assert selected[arm][name]["draw"] == best["draw"]
    for output in (eye_output, *selected.values()):
        if "identity" in output and "unit_forward" in output:
            assert output["identity"] == output["unit_forward"]
    return {"eye": eye_output, "selected": selected, "draws": draws,
            "bulk_controls_sha256": digest(path.read_bytes()),
            "replayed_panels": len(menu) * len(panels) * (1 + len(ARMS) * REPLICATES)}


def main():
    started = utc()
    start = time.perf_counter()
    confirm_titles()
    tables, auditors, heldout, pins = establish_score_models()
    preflight = validate_routes(heldout)
    panels, chart = load_eyes()
    output = run_menu(panels, chart, MENU, tables, auditors, "main")
    receipt = {"start_utc": started, "end_utc": utc(), "elapsed_seconds": time.perf_counter() - start,
               "titles": TITLES, "counts": COUNTS, "w060_pins": pins, "chart": chart, "alphabet": ALPHABET,
               "widths": dict(zip(LABELS, (panel.widths for panel in panels))),
               "raw_frames": [panel.values[:FRAME] for panel in panels],
               "inputs": {str(path.relative_to(ROOT)): digest(path.read_bytes()) for path in (CSV, JSON)},
               "preflight": preflight, **output}
    saved = write_json(RESULTS / "trial.json", receipt)
    print(json.dumps({"receipt": saved, "widths": receipt["widths"], "w060": pins,
                      "replayed_panels": receipt["replayed_panels"],
                      "elapsed_seconds": receipt["elapsed_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
