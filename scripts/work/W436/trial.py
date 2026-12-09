"""Run the fixed physical BACKGROUND mask screen and both matched control menus."""

import csv
from collections import Counter
from dataclasses import dataclass
import hashlib
from itertools import product
import json
from math import log
from pathlib import Path
import random
import re
import subprocess
import sys
import time
import unicodedata

import replay

ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
from lag4_isomorph_precision import EulerSampler

NOTE = ROOT / "notes/work/WORK_W436.md"
BULK = ROOT / "generated/work_W436/scratch"
RESULTS = ROOT / "results/work/W436"
JSON = ROOT / "data/derived/messages.json"
CSV = ROOT / "data/derived/trigrams.csv"
DEV = ROOT / "notes/DEV_STATEMENTS.md"
LORE = ROOT / "notes/LORE_CLUES.md"
W004 = ROOT / "notes/work/WORK_W004.md"
EDITION_MANIFEST = ROOT / "data/reference_texts/kalevala_manifest.json"
EDITIONS = (
    (ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt", "Mieleni minun tekevi,"),
    (ROOT / "data/reference_texts/kalevala_english_pg5186.txt", "In primeval times, a maiden,"),
)
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
SHORT_NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
GROUPS = "00010-00001-00011-01011-00111-10010-01111-10101-01110-00100"
HEAD = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
ALPHABET = (HEAD + "".join(chr(i) for i in range(32, 127) if chr(i) not in HEAD))[:83]
PREFIX = 25
SEED = 20261203436
DRAWS = 39


@dataclass(frozen=True)
class Setting:
    group: str
    sign: int
    within: str
    restart: str

    @property
    def bits(self):
        if self.group == "zero":
            return (0,) * 50
        groups = GROUPS.split("-")
        if self.group == "reversed":
            groups.reverse()
        if self.within == "reversed":
            groups = [part[::-1] for part in groups]
        return tuple(map(int, "".join(groups)))

    @property
    def label(self):
        return f"{self.group}/{self.sign:+}/{self.within}/{self.restart}"


MENU = tuple(Setting(*entry) for entry in product(
    ("printed", "reversed"), (1, -1), ("printed", "reversed"), ("panel", "pair")
)) + (Setting("zero", 1, "printed", "panel"),)


@dataclass(frozen=True)
class Panel:
    name: str
    rows: tuple
    triangles: tuple
    ranks: tuple

    @property
    def widths(self):
        return tuple(map(len, self.rows))


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def pin(path):
    data = path.read_bytes()
    return {"path": str(path.relative_to(ROOT)), "bytes": len(data), "sha256": digest(data)}


def dump(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return pin(path)


def load_eye():
    messages = json.loads(JSON.read_bytes())["messages"]
    csv_rows = {name: [] for name in NAMES}
    with CSV.open(newline="", encoding="utf-8") as handle:
        for record in csv.DictReader(handle):
            csv_rows[record["message"]].append(record)
    panels = []
    for name in NAMES:
        entry = messages[name]
        rows = tuple(map(tuple, entry["rows"]))
        assert entry["rendered_stream"] == "".join("".join(map(str, row)) + "5" for row in rows)
        triangles = tuple(tuple(map(tuple, item["coordinates"])) for item in entry["trigrams"])
        assert len(triangles) == len(csv_rows[name])
        for i, (coords, item, csv_record) in enumerate(zip(triangles, entry["trigrams"], csv_rows[name])):
            digits = tuple(rows[r][c] for r, c in coords)
            assert i == item["index"] == int(csv_record["index"])
            assert coords[0][0] // 2 == item["row_pair"] == int(csv_record["row_pair"])
            assert ("down" if coords[0][0] % 2 else "up") == item["type"] == csv_record["type"]
            assert digits == tuple(item["digits"]) == tuple(map(int, csv_record["digits_base5"]))
            assert int(csv_record["value"]) == item["value"]
        ranks = tuple(int(record["value"]) for record in csv_rows[name])
        panel = Panel(name, rows, triangles, ranks)
        pupils = {(r, c): value for r, row in enumerate(rows) for c, value in enumerate(row)}
        assert len(pupils) == 3 * len(triangles)
        assert set(pupils) == {site for triangle in triangles for site in triangle}
        assert len(entry["glyphs"]) == len(pupils)
        assert {(g["row"], g["col"]): g["orientation"] for g in entry["glyphs"]} == pupils
        assert all(g["x2"] == 2 * g["col"] + g["row"] % 2 for g in entry["glyphs"])
        assert triangles == replay.shape_triangles(panel.widths)
        assert metadata_read(rows, triangles) == replay.read(rows) == ranks == tuple(entry["values"])
        assert replay.paint(panel.widths, ranks) == rows
        assert ranks[1] == 66 and all(a != b for a, b in zip(ranks[1:], ranks[2:]))
        panels.append(panel)
    assert set(rank for panel in panels for rank in panel.ranks[1:]) == set(range(83))
    return tuple(panels)


def metadata_read(rows, triangles):
    ranks = []
    for triangle in triangles:
        a, b, c = (rows[r][c] for r, c in triangle)
        ranks.append(25 * a + 5 * b + c)
    return tuple(ranks)


def stream_transform(panel, bits, sign, restart, phase=0, padded=False):
    hold = set(panel.triangles[0] + panel.triangles[1])
    rows = []
    index = phase
    for r, line in enumerate(panel.rows):
        if r % 2 == 0 and restart == "pair":
            index = phase
        shifted = []
        for c, value in enumerate(line):
            bit = bits[index % len(bits)]
            if (r, c) in hold:
                shifted.append(value)
                index += padded
            else:
                shifted.append((value + sign * bit) % 5)
                index += 1
        rows.append(tuple(shifted))
    return tuple(rows)


def transform_checked(panel, setting, direction, phase=0, padded=False):
    bits = setting.bits
    sign = direction * setting.sign
    native = stream_transform(panel, bits, sign, setting.restart, phase, padded)
    independent = replay.transform(panel.rows, bits, sign, setting.restart, phase, padded)
    assert native == independent, (panel.name, setting.label, phase, padded)
    primary = metadata_read(native, panel.triangles)
    assert primary == replay.read(independent)
    assert primary[:2] == panel.ranks[:2]
    return native, primary


def evaluate(panel, setting, phase=0, padded=False):
    clear_rows, ranks = transform_checked(panel, setting, -1, phase, padded)
    bad = [(i - 1, rank) for i, rank in enumerate(ranks) if i >= 2 and rank >= len(ALPHABET)]
    if not bad:
        # Encode from the recovered character string and unchanged frame, using
        # only row sizes and independent direct coordinates.
        text = "".join(ALPHABET[rank] for rank in ranks[2:])
        replay_ranks = panel.ranks[:2] + tuple(ALPHABET.index(ch) for ch in text)
        assert replay.paint(panel.widths, replay_ranks) == clear_rows
        encoded = replay.transform(clear_rows, setting.bits, setting.sign, setting.restart, phase, padded)
        assert encoded == panel.rows and replay.read(encoded) == panel.ranks
        return bad, text
    return bad, None


def with_ranks(panel, ranks):
    return Panel(panel.name, replay.paint(panel.widths, ranks), panel.triangles, ranks)


def widths_for_triangles(n):
    widths = []
    while n:
        size = min(n, 22 if len(widths) == 2 else 23)
        length = (size // 2) * 3
        widths.extend((length + 2, length + 1) if size % 2 else (length, length))
        n -= size
    return tuple(widths)


def fixture(name, ranks):
    widths = widths_for_triangles(len(ranks))
    return Panel(name, replay.paint(widths, ranks), replay.shape_triangles(widths), ranks)


def edition_material():
    manifest = json.loads(EDITION_MANIFEST.read_bytes())
    plants, models = [], []
    for path, anchor in EDITIONS:
        raw = path.read_bytes()
        manifest_row = next(row for row in manifest if ROOT / row["path"] == path)
        assert digest(raw) == manifest_row["sha256"]
        book = raw.decode("utf-8-sig").split("*** START OF THE PROJECT GUTENBERG EBOOK", 1)[1]
        verse = book[book.index(anchor):].split("*** END OF THE PROJECT GUTENBERG EBOOK", 1)[0]
        first_lines = verse.splitlines()[:6]
        assert len(first_lines) == 6 and all(line.strip() for line in first_lines)
        plain = unicodedata.normalize("NFC", " ".join(" ".join(first_lines).split()).upper())
        plain = plain.translate(str.maketrans("‘’“”", "''\"\""))
        plants.append(" ".join("".join(c if c in ALPHABET else " " for c in plain).split()))
        training = re.sub(r"[^A-ZÅÄÖ]+", " ", unicodedata.normalize("NFC", verse.upper())).strip()
        ngrams = Counter(fourgrams(training))
        models.append((ngrams, len(training) - 3 + len(HEAD) ** 4))
    return plants, models


def fourscores(packet, models):
    counts = Counter(gram for text in packet for gram in fourgrams(text))
    n = sum(counts.values())
    return tuple(sum(count * log((counts_ref[gram] + 1) / total) for gram, count in counts.items()) / n
                 for counts_ref, total in models)


def fourgrams(text):
    return (text[i:i + 4] for i in range(len(text) - 3))


def validate_euler():
    original = (0, 1, 0, 2, 0, 3)
    expected = {(0, 1, 0, 2, 0, 3), (0, 2, 0, 1, 0, 3)}
    # Exhaust the small multiset permutation independently.
    from itertools import permutations
    routes = {(0,) + middle + (3,) for middle in permutations(original[1:-1])}
    assert {route for route in routes if edges(route) == edges(original)} == expected
    sampler, rng = EulerSampler(original), random.Random(SEED)
    assert {tuple(sampler.draw(rng)) for _ in range(64)} == expected


def plant_checks(plants):
    assert len(ALPHABET) == len(set(ALPHABET)) == 83 and ALPHABET[-1] == "o"
    assert GROUPS in DEV.read_text(encoding="utf-8")
    assert "".join(chr(64 + int(part, 2)) for part in GROUPS.split("-")) == "BACKGROUND"
    assert all(len(setting.bits) == 50 for setting in MENU)
    counts, clock_wraps = Counter(), Counter()
    texts = plants + [ALPHABET + ALPHABET[::-1]]
    for name, text, frame in zip(("Finnish", "English", "boundaries"), texts, (50, 80, 36)):
        clear = fixture(name, (frame, 66) + tuple(ALPHABET.index(c) for c in text))
        assert any(width % 3 for width in clear.widths) and any(width % 3 == 0 for width in clear.widths)
        for setting in MENU:
            encrypted_rows, ranks = transform_checked(clear, setting, 1)
            encrypted = Panel(name, encrypted_rows, clear.triangles, ranks)
            assert evaluate(encrypted, setting) == ([], text)
            counts["supplied_bodies"] += 1
            counts["ciphertext_out_of_plain_range"] += sum(rank >= 83 for rank in ranks[2:])
            for r, row in enumerate(clear.rows):
                for c in range(len(row)):
                    index = replay.clock_index(clear.widths, r, c, setting.restart)
                    if index and index % 50 == 0:
                        clock_wraps[setting.restart] += 1
            for value, at in product((83, 124), (2, len(clear.ranks) - 1)):
                mutated = list(clear.ranks)
                mutated[at] = value
                damaged = with_ranks(clear, tuple(mutated))
                rows, transmitted = transform_checked(damaged, setting, 1)
                packet = Panel(name, rows, damaged.triangles, transmitted)
                assert evaluate(packet, setting) == ([(at - 1, value)], None)
                counts["injected_invalid_controls"] += 1
    assert all(clock_wraps[kind] for kind in ("pair", "panel"))
    validate_euler()
    return {"counts": counts, "wrap_sites_by_reset": clock_wraps, "lengths": tuple(map(len, texts)),
            "source_excerpts": plants, "tiny_euler_distinct_paths": 2}


def edges(body):
    return Counter(zip(body, body[1:]))


def draw_histogram(prefix, tail, rng):
    draw = list(tail)
    for attempt in range(1, 10001):
        rng.shuffle(draw)
        if draw[0] != prefix[-1] and all(a != b for a, b in zip(draw, draw[1:])):
            return prefix + tuple(draw), attempt
    raise RuntimeError("no-double histogram draw reached its suffix cap")


def control_packets(panels, master, family, count=DRAWS):
    originals = tuple(panel.ranks for panel in panels)
    samplers = [EulerSampler(ranks[PREFIX:]) for ranks in originals] if family == "euler" else ()
    seen = {originals}
    original_edges = [edges(ranks[1:]) for ranks in originals]
    for _ in range(count):
        drawn_seeds = []
        for _attempt in range(100):
            seed = master.getrandbits(64)
            drawn_seeds.append(seed)
            rng, packet, attempts = random.Random(seed), [], []
            for i, ranks in enumerate(originals):
                if family == "histogram":
                    draw, tries = draw_histogram(ranks[:PREFIX + 1], ranks[PREFIX + 1:], rng)
                    attempts.append(tries)
                else:
                    draw = ranks[:PREFIX] + tuple(samplers[i].draw(rng))
                    assert draw[-1] == ranks[-1]
                    assert edges(draw[1:]) == original_edges[i]
                assert draw[:PREFIX + 1] == ranks[:PREFIX + 1]
                assert Counter(draw[1:]) == Counter(ranks[1:])
                assert all(a != b for a, b in zip(draw[1:], draw[2:]))
                packet.append(draw)
            packet = tuple(packet)
            if packet not in seen:
                seen.add(packet)
                changed = [sum(a != b for a, b in zip(before, after)) for before, after in zip(originals, packet)]
                yield tuple(with_ranks(panel, ranks) for panel, ranks in zip(panels, packet)), {
                    "draw_seeds": drawn_seeds, "changed_cells": changed, "hist_suffix_attempts": attempts,
                }
                break
        else:
            raise RuntimeError(f"{family} packet uniqueness cap reached")


def evaluate_menu(panels):
    traces, offers = {}, {}
    for setting in MENU:
        accepted, rejected = {}, {}
        for panel in panels:
            invalid, text = evaluate(panel, setting)
            if invalid:
                rejected[panel.name] = {"count": len(invalid), "first_body_cell_and_rank": invalid[0]}
            else:
                accepted[panel.name] = text
        traces[setting.label] = {"accepted": list(accepted), "rejected": rejected}
        if accepted:
            offers[setting.label] = accepted
    return traces, offers


def main():
    start, work = utc(), time.perf_counter()
    protocol = NOTE.read_text(encoding="utf-8").split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("\n## What was run\n", 1)[0].strip()
    plants, models = edition_material()
    qualification = plant_checks(plants)
    panels = load_eye()
    print("Both carriers and supplied-key controls passed.", flush=True)
    traces, offers = evaluate_menu(panels)
    bulk = {"eye_full_offers": offers, "selected_zero_controls": {}, "other_control_offers": {}}
    nulls = {}
    master = random.Random(SEED)
    for family in ("histogram", "euler"):
        rows, best_score = [], -float("inf")
        for i, (packet, record) in enumerate(control_packets(panels, master, family), start=1):
            control_trace, control_offer = evaluate_menu(packet)
            zero = control_offer.pop(MENU[-1].label)
            scores = fourscores(zero.values(), models)
            if max(scores) > best_score:
                best_score = max(scores)
                bulk["selected_zero_controls"][family] = {"draw": i, "bodies": zero}
            if control_offer:
                bulk["other_control_offers"][f"{family}/{i}"] = control_offer
            rows.append(dict(record, zero_scores=scores,
                             accepted_counts=[len(item["accepted"]) for item in control_trace.values()],
                             invalid_counts=[sum(x["count"] for x in item["rejected"].values())
                                             for item in control_trace.values()]))
        nulls[family] = rows
        print(f"{family} menus complete: {len(rows)}.", flush=True)
    offer_pin = dump(BULK / "offers.json", bulk)
    receipt = {
        "start": start, "end": utc(), "elapsed_seconds": time.perf_counter() - work,
        "regenerate": "python3 -B scripts/work/W436/trial.py",
        "python": sys.version.split()[0], "protocol_sha256": digest(protocol.encode("utf-8")),
        "groups": GROUPS, "alphabet": ALPHABET, "menu": [setting.label for setting in MENU],
        "inputs": [pin(path) for path in (DEV, LORE, W004, JSON, CSV, EDITION_MANIFEST)
                   + tuple(path for path, _ in EDITIONS)],
        "code": [pin(path) for path in (Path(__file__).resolve(), Path(replay.__file__).resolve(),
                                        SCRIPTS / "lag4_isomorph_precision.py")],
        "control_seed": SEED, "protected_body_cells": PREFIX, "qualification": qualification,
        "geometry": {panel.name: {"frame": panel.ranks[0], "indicator": panel.ranks[1],
                                  "widths": panel.widths, "payload_cells": len(panel.ranks) - 2}
                     for panel in panels},
        "eye": traces, "nulls": nulls, "bulk": offer_pin,
        "selected_zero_control_draw": {family: packet["draw"]
                                       for family, packet in bulk["selected_zero_controls"].items()},
    }
    dump(RESULTS / "literal.json", receipt)
    print(json.dumps({"eye_accepted": {key: len(value) for key, value in offers.items()},
                      "null_nonzero_packets": len(bulk["other_control_offers"]),
                      "selected_zero": receipt["selected_zero_control_draw"],
                      "seconds": receipt["elapsed_seconds"]}))


if __name__ == "__main__":
    main()
