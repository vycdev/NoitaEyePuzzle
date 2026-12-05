"""Screen the two literal Kalevala offsets in the physical up/down lanes."""

import argparse
from collections import Counter
import csv
import hashlib
import json
from itertools import product
import math
from pathlib import Path
import random
import re
import sys
from time import perf_counter
import unicodedata

import replay


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts" / "work" / "W060"))
from solver import ALPHABET, LENGTHS, MODULUS, likelihood_table

SOURCE = {
    "EN": ROOT / "data/reference_texts/kalevala_english_pg5186.txt",
    "FI": ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt",
}
JSON_PATH = ROOT / "data/derived/messages.json"
CSV_PATH = ROOT / "data/derived/trigrams.csv"
NOTE = ROOT / "notes/work/WORK_W389.md"
RESULT = ROOT / "results/work/W389"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LETTERS = ALPHABET[:29]
CHAR_RANKS = {character: idx for idx, character in enumerate(ALPHABET)}
ORDINARY = set(LETTERS + " ")
OFFSETS = (10479, 16048)
ASSIGNMENTS = (OFFSETS, OFFSETS[::-1])
MODES = ("add", "beaufort")
MENU = list(product(SOURCE, ASSIGNMENTS, MODES))
WORD_COUNT = 99
WORD = re.compile(r"[^\W\d_]+(?:[’'\-][^\W\d_]+)*")

PROSE = {
    "EN": (
        "EVERY THURSDAY THE OLD LIBRARY SENT A CART ACROSS THE RIVER TO THE SCHOOL. "
        "ON THE FIRST COLD MORNING THE CART WAS LATE AND THE CHILDREN WAITED BY THE GATE. "
        "THEN A BELL RANG FROM THE BRIDGE AND THEY SAW THE DRIVER PUSHING A WHEELBARROW. "
        "THE RAIN HAD LOOSENED A STONE AND ONE WHEEL OF THE CART HAD BROKEN. "
        "THE DRIVER HAD WRAPPED THE BOOKS IN A BLUE BLANKET SO THE PAGES STAYED DRY. "
        "THE TEACHER HELPED HER CARRY THE LOAD TO THE PORCH AND BROUGHT TWO CUPS OF TEA. "
        "AFTER THE CHILDREN CHOSE THEIR BOOKS THEY HELPED WALK THE DRIVER BACK TO THE BRIDGE. "
        "A CARPENTER WAS ALREADY THERE AND HAD FASTENED A WOODEN WHEEL TO THE AXLE. "
        "BY THE TIME THE RIVER ROSE THE DRIVER WAS HOME AND THE CART WAS UNDER COVER. "
        "THE FOLLOWING WEEK THE CHILDREN SENT A SMALL PARCEL BACK WITH THE CART. "
        "INSIDE WAS A NEW BLUE BLANKET AND A NOTE THAT EVERYONE IN THE CLASS HAD SIGNED. "
        "THE DRIVER KEPT THAT NOTE IN THE POCKET OF HER COAT FOR THE REST OF THE WINTER."
    ),
    "FI": (
        "JOKA TORSTAI VANHA KIRJASTO LÄHETTI KÄRRYT JOEN YLI KOULULLE. "
        "ENSIMMÄISENÄ KYLMÄNÄ AAMUNA KÄRRYT MYÖHÄSTYIVÄT JA LAPSET ODOTTIVAT PORTILLA. "
        "SITTEN SILLALTA KUULUI KELLON ÄÄNI JA HE NÄKIVÄT AJURIN TYÖNTÄVÄN KOTTIKÄRRYJÄ. "
        "SADE OLI IRROTTANUT KIVEN JA YKSI KÄRRYJEN PYÖRISTÄ OLI MENNYT RIKKI. "
        "AJURI OLI KÄÄRINYT KIRJAT SINISEEN PEITTOON NIIN ETTÄ SIVUT PYSYIVÄT KUIVINA. "
        "OPETTAJA AUTTOI KANTAMAAN KUORMAN KUISTILLE JA TOI AJURILLE KUPILLISEN TEETÄ. "
        "KUN LAPSET OLIVAT VALINNEET KIRJANSA HE SAATTELIVAT AJURIN TAKAISIN SILLALLE. "
        "PUUSEPPÄ OLI JO SIELLÄ JA OLI KIINNITTÄNYT AKSELIIN UUDEN PUISEN PYÖRÄN. "
        "KUN JOKI NOUSI AJURI OLI JO KOTONA JA KÄRRYT OLIVAT KATOKSESSA. "
        "SEURAAVALLA VIIKOLLA LAPSET LÄHETTIVÄT KÄRRYJEN MUKANA PIENEN PAKETIN. "
        "SEN SISÄLLÄ OLI UUSI SININEN PEITTO JA KOKO LUOKAN ALLEKIRJOITTAMA KIRJE. "
        "AJURI PITI KIRJEEN TAKKINSA TASKUSSA KOKO LOPPUTALVEN AJAN."
    ),
}


def digest(content):
    return hashlib.sha256(content).hexdigest()


def pin(path):
    return {"path": str(path.relative_to(ROOT)), "sha256": digest(path.read_bytes())}


def write_json(name, item):
    path = RESULT / name
    path.write_text(json.dumps(item, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return pin(path)


def normalize(text):
    upper = unicodedata.normalize("NFC", unicodedata.normalize("NFC", text).upper())
    return "".join(char for char in upper if char in LETTERS)


def story(path, edition):
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    if edition == "EN":
        start = lines.index("RUNE I.")
        final = lines.index("RUNE L.", start)
        end = lines.index("THE END", final)
        headings = [
            i for i in range(start, end) if re.fullmatch(r"RUNE [IVXL]+\.", lines[i])
        ]
        assert headings[0] == start and headings[-1] == final and len(headings) == 50
        assert all(lines[i + 1] and lines[i + 1].isupper() for i in headings)
        omit = set(headings) | {i + 1 for i in headings}
    else:
        start = lines.index("  Ensimmäinen runo")
        final = lines.index("    Viideskymmenes runo", start)
        end = lines.index("*** END OF THE PROJECT GUTENBERG EBOOK KALEVALA ***", final)
        headings = [
            i for i in range(start, end)
            if re.fullmatch(r" {2,4}[^\W\d_]+ runo", lines[i])
        ]
        assert headings[0] == start and headings[-1] == final and len(headings) == 50
        omit = set(headings)
    return "\n".join(lines[i] for i in range(start, end) if i not in omit), {
        "heading_lines": [i + 1 for i in headings], "excluded_end_line": end + 1,
        "final_verse_line": next(i + 1 for i in range(end - 1, final, -1) if lines[i].strip()),
    }


def load_sources():
    books, words, info = {}, {}, {}
    for edition, path in SOURCE.items():
        verse, about = story(path, edition)
        clean = normalize(verse)
        # A decomposed character must be normalized as a unit before word splitting.
        tokens = WORD.findall(unicodedata.normalize("NFC", verse))
        assert normalize(" ".join(tokens)) == clean
        alternate, positions = replay.source_with_locations(path, edition)
        assert clean == alternate and len(clean) == len(positions) and len(clean) > max(OFFSETS) + max(LENGTHS)
        books[edition] = clean
        words[edition] = tokens
        info[edition] = about | {
            "characters": len(clean),
            "words": len(tokens),
            "normalized_sha256": digest(clean.encode()),
            "source_location_sha256": digest(json.dumps(positions, separators=(",", ":")).encode()),
            "offsets": [
                {"index": i, "line_column_one_based": positions[i], "letter": clean[i]} for i in OFFSETS
            ],
        }
    return books, words, info


def setting(row):
    edition, offsets, mode = row
    return {"edition": edition, "up": offsets[0], "down": offsets[1], "arithmetic": mode}


def protocol():
    note = NOTE.read_text(encoding="utf-8")
    return note.split("## Test as fixed before running\n", 1)[1].split("\n## What was run\n", 1)[0].strip()


def frozen_state():
    return {
        "protocol_sha256": digest(protocol().encode()),
        "menu": [setting(row) for row in MENU],
        "palette": ALPHABET,
        "body_lengths": LENGTHS,
        "word_shuffle_draws": WORD_COUNT,
        "inputs_and_programs": [
            pin(path) for path in [
                *SOURCE.values(), ROOT / "scripts/work/W060/solver.py",
                ROOT / "scripts/work/W389/trial.py", ROOT / "scripts/work/W389/replay.py",
            ]
        ],
    }


def verify_freeze():
    path = RESULT / "freeze.json"
    expected = json.loads(json.dumps(frozen_state()))
    assert json.loads(path.read_text(encoding="utf-8")) == expected


def decode(values, orientations, inverse, source, offsets, mode):
    assert len(values) == len(orientations)
    current = dict(zip(("up", "down"), offsets))
    text, trace = [], []
    for glyph, direction in zip(values, orientations):
        address = current[direction]
        key = CHAR_RANKS[source[address]]
        residue = inverse[glyph] - key
        plain = (residue if mode == "add" else -residue) % MODULUS
        text.append(ALPHABET[plain])
        trace.append((direction, address, key))
        current[direction] += 1
    return "".join(text), trace


def read_eye():
    registered = json.loads(JSON_PATH.read_text(encoding="utf-8"))["messages"]
    assert set(registered) == set(NAMES)
    columns = {name: [] for name in NAMES}
    sides = {name: [] for name in NAMES}
    with CSV_PATH.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            name, position = row["message"], int(row["index"])
            assert position == len(columns[name])
            trigram = registered[name]["trigrams"][position]
            assert trigram["type"] == row["type"]
            assert trigram["row_pair"] == int(row["row_pair"])
            assert int(row["digits_base5"], 5) == int(row["value"]) == trigram["value"]
            columns[name].append(int(row["value"]))
            sides[name].append(row["type"])
    packets = [(columns[name], sides[name], registered[name]["rows"]) for name in NAMES]
    assert tuple(len(values) - 1 for values, _, _ in packets) == LENGTHS
    assert all(values[1] == 66 for values, _, _ in packets)
    chart = sorted({glyph for values, _, _ in packets for glyph in values[1:]})
    assert len(chart) == MODULUS
    return registered, packets, chart


def plant_panel(source, offsets, mode, declaration, language, panel, size):
    rng = random.Random(f"W389/plant-geometry/{declaration}/{language}/{panel}")
    strips = []
    remaining = size + 1
    while remaining > 17:
        chunk = rng.randint(8, 17)
        strips.append(chunk)
        remaining -= chunk
    strips.append(remaining)
    rows = replay.rows_from_strips(strips)
    slots = replay.slots_from_rows(rows)
    assert slots[0][0] == "up" and slots[1][0] == "down"
    sides = [direction for direction, _ in slots]
    start = rng.randrange(len(PROSE[language]) - size + 1)
    expected = list(PROSE[language][start:start + size])
    up_positions = replay.groups(slots[1:])["up"]
    up_ordinal = len(up_positions) // 2
    for pos, index in [(0, offsets[1]), (up_positions[up_ordinal], offsets[0] + up_ordinal)]:
        key = replay.PALETTE.index(source[index])
        wanted = (66 - key) % 83 if mode == "add" else (key - 66) % 83
        expected[pos] = replay.PALETTE[wanted]
    text = "".join(expected)
    frame = rng.randrange(83, 125)
    chart = list(range(83))
    encoded_rows, values, truth_trace = replay.encode(
        text, rows, frame, chart, source, offsets, mode
    )
    assert values[1] == values[1 + up_positions[up_ordinal]] == 66
    return text, (values, sides, encoded_rows), truth_trace


def all_plaintexts(packets, chart, books):
    inverse = {glyph: rank for rank, glyph in enumerate(chart)}
    for edition, offsets, mode in MENU:
        yield [
            decode(values[1:], sides[1:], inverse, books[edition], offsets, mode)
            for values, sides, _ in packets
        ]


def qualify(books, source_info):
    expected_chart = list(range(83))
    inverse = dict(enumerate(expected_chart))
    assert ALPHABET == replay.PALETTE and NAMES == replay.NAMES
    out = []
    last = None
    for declared, row in enumerate(MENU):
        edition, offsets, mode = row
        source = books[edition]
        for language in SOURCE:
            samples = [
                plant_panel(source, offsets, mode, declared, language, name, size)
                for name, size in zip(NAMES, LENGTHS)
            ]
            expected, packets, truth_traces = map(list, zip(*samples))
            matching = []
            for idx, observed in enumerate(all_plaintexts(packets, expected_chart, books)):
                texts, traces = map(list, zip(*observed))
                if texts == expected:
                    matching.append(idx)
                if idx == declared:
                    assert traces == truth_traces
                    for plain, (values, _, rows) in zip(texts, packets):
                        encoded, again, _ = replay.encode(
                            plain, rows, values[0], expected_chart, source, offsets, mode
                        )
                        assert again == values and encoded == rows
            assert matching == [declared]
            values, sides, rows = packets[0]
            position = 1 + LENGTHS[0] // 2
            edited = list(values)
            original = values[position]
            edited[position] += 1 if original % 5 < 4 and original < 82 else -1
            changed, _ = decode(edited[1:], sides[1:], inverse, source, offsets, mode)
            changed_positions = [idx for idx, (a, b) in enumerate(zip(expected[0], changed)) if a != b]
            assert changed_positions == [position - 1]
            rebuilt, edited_again, _ = replay.encode(
                changed, rows, values[0], expected_chart, source, offsets, mode
            )
            point = replay.slots_from_rows(rows)[position][1][-1]
            assert edited == edited_again and edited != values
            assert [p for p in physical_diff(rows, rebuilt)] == [point]
            out.append({
                "declared": declared + 1, "plant_language": language, "unique_full_match": matching[0] + 1,
                "body_cells": sum(LENGTHS), "double_up_seams": sum(
                    sum(a == b == "up" for a, b in zip(sides[1:], sides[2:]))
                    for _, sides, _ in packets
                ),
                "perturbation": {"raw": position, "physical": point, "value": [original, edited[position]]},
            })
            last = (row, samples)

    (edition, offsets, mode), samples = last
    expected, (values, sides, rows), _ = samples[0]
    source = books[edition]
    slipped_rows, slipped, _ = replay.encode(
        expected, rows, values[0], expected_chart, source, offsets, mode, slip=True
    )
    incorrect, _ = decode(slipped[1:], sides[1:], inverse, source, offsets, mode)
    up = replay.groups(replay.slots_from_rows(rows)[1:])["up"]
    changes = [i for i, (a, b) in enumerate(zip(expected, incorrect)) if a != b]
    assert changes and set(changes) <= set(up[1:])
    for plain, (other_values, other_sides, _), _ in samples[1:]:
        assert decode(other_values[1:], other_sides[1:], inverse, source, offsets, mode)[0] == plain
    reconstructed, reencrypted, _ = replay.encode(
        incorrect, slipped_rows, slipped[0], expected_chart, source, offsets, mode
    )
    assert slipped_rows == reconstructed and slipped == reencrypted and slipped != values
    return {
        "status": "qualified",
        "sources": source_info,
        "plants": out,
        "cursor_slip": {
            "declaration": len(MENU), "panel": "east1", "inserted_skip_at_body_index": up[1],
            "up_cells": len(up), "changed_body_indices": changes,
        },
    }


def physical_diff(first, second):
    return [
        (row, column)
        for row, (left, right) in enumerate(zip(first, second))
        for column, (a, b) in enumerate(zip(left, right))
        if a != b
    ]


def calc_scores(texts, tables):
    ranks = [[CHAR_RANKS[char] for char in text] for text in texts]
    code = [x * 6889 + y * 83 + z for row in ranks for x, y, z in zip(row, row[1:], row[2:])]
    scores = {edition: math.fsum(map(table.__getitem__, code)) for edition, table in tables.items()}
    return {"log_likelihoods": scores, "max": max(scores.values())}


def metrics(texts, tables):
    by_panel = [sum(char in ORDINARY for char in body) for body in texts]
    return {
        **calc_scores(texts, tables),
        "ordinary": sum(by_panel), "ordinary_by_panel": by_panel,
        "longest_letter_run": max((len(run) for body in texts for run in re.findall(r"[A-ZÅÄÖ]+", body)), default=0),
    }


def shuffled_books(words, books, number):
    shuffled = {}
    for edition, tokens in words.items():
        mixed = list(tokens)
        rng = random.Random(f"W389/word-shuffle/{edition}/{number}")
        rng.shuffle(mixed)
        assert Counter(mixed) == Counter(tokens) and mixed != tokens
        shuffled[edition] = normalize(" ".join(mixed))
        assert Counter(shuffled[edition]) == Counter(books[edition])
    return shuffled


def render_packets(path, slate):
    with path.open("w", encoding="utf-8") as stream:
        for identifiers, texts in slate:
            print(identifiers, file=stream)
            print(file=stream)
            for name, text in zip(NAMES, texts):
                print(f"{name} [{len(text)}]:", file=stream)
                print(text, file=stream)
            print(file=stream)
    return pin(path)


def primary(books, words, qualified):
    assert qualified["status"] == "qualified" and len(qualified["plants"]) == 16
    assert qualified["freeze"] == pin(RESULT / "freeze.json")
    registered, packets, chart = read_eye()
    canonical_cells, pupils = replay.verify_carriers(CSV_PATH, registered)
    tables = {edition: likelihood_table([CHAR_RANKS[c] for c in text]) for edition, text in books.items()}
    distinct = {}
    real = []
    checked_body_cells, checked_pupils = 0, 0
    for number, (row, result) in enumerate(zip(MENU, all_plaintexts(packets, chart, books)), start=1):
        edition, offsets, mode = row
        source = books[edition]
        texts, traces = zip(*result)
        for (values, _, physical), text, cursor_trace in zip(packets, texts, traces):
            rows, recomposed, independent_trace = replay.encode(text, physical, values[0], chart, source, offsets, mode)
            assert recomposed == values and rows == physical and cursor_trace == independent_trace
            checked_body_cells += len(text)
            checked_pupils += sum(map(len, rows))
        distinct.setdefault(texts, []).append(number)
        real.append({"declaration": number, **metrics(texts, tables)})
    actual_manifest = render_packets(
        RESULT / "eye_outputs.txt", [(f"Declarations {indices}", texts) for texts, indices in distinct.items()]
    )
    observed = max(row["max"] for row in real)
    nulls, best = [], None
    for number in range(1, WORD_COUNT + 1):
        shuffled = shuffled_books(words, books, number)
        slate = []
        for idx, result in enumerate(all_plaintexts(packets, chart, shuffled), start=1):
            texts, _ = zip(*result)
            scores = metrics(texts, tables)
            slate.append({"declaration": idx, **scores})
            candidate = (scores["max"], number, idx, texts)
            if best is None or best[0] < candidate[0]:
                best = candidate
        nulls.append({"draw": number, "max": max(row["max"] for row in slate), "menu": slate})
    best_manifest = render_packets(
        RESULT / "word_null_review.txt", [(f"Word shuffle draw {best[1]}, declaration {best[2]}", best[3])]
    )
    return {
        "inputs": [pin(CSV_PATH), pin(JSON_PATH)],
        "qualified": pin(RESULT / "qualification.json"),
        "menu": real, "actual_transcripts": actual_manifest, "distinct_actual": len(distinct),
        "control": {
            "score_at_least_observed": sum(row["max"] >= observed for row in nulls),
            "draws": nulls, "best_review": best_manifest, "best_draw_declaration": best[1:3],
        },
        "geometry": {
            "body_lengths": LENGTHS, "chart": chart, "canonical_cells": canonical_cells, "pupils": pupils,
            "body_orientation_counts": [dict(Counter(sides[1:])) for _, sides, _ in packets],
            "body_sixty_sixes": [values[1:].count(66) for values, _, _ in packets],
            "raw_frames": [values[0] for values, _, _ in packets],
            "verified_eye_body_cells_across_menu": checked_body_cells,
            "verified_eye_pupils_across_menu": checked_pupils,
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "qualify", "primary"))
    stage = parser.parse_args().stage
    start = perf_counter()
    RESULT.mkdir(parents=True, exist_ok=True)
    if stage == "freeze":
        print(write_json("freeze.json", frozen_state()))
        return
    verify_freeze()
    books, words, source_info = load_sources()
    if stage == "qualify":
        item = qualify(books, source_info)
        item["freeze"] = pin(RESULT / "freeze.json")
        name = "qualification.json"
    else:
        qualified = json.loads((RESULT / "qualification.json").read_text(encoding="utf-8"))
        item = primary(books, words, qualified)
        name = "primary.json"
    item["wall_seconds"] = perf_counter() - start
    print(write_json(name, item))


if __name__ == "__main__":
    main()
