"""Run the frozen W198 literal menu, known-answer packets and two null arms."""

import csv
import hashlib
import io
import json
import random
from collections import Counter
from itertools import chain, cycle, groupby, product
from pathlib import Path
from time import perf_counter

import replay

ROOT = Path(__file__).resolve().parents[3]
OUTPUT = ROOT / "generated/work_W198/candidates.json"
RECEIPT = ROOT / "results/work/W198/receipt.json"
CSV = ROOT / "data/derived/trigrams.csv"
JSON = ROOT / "data/derived/messages.json"
PANELS = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
ALPHABET_HEAD = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
ALPHABET = (ALPHABET_HEAD + "".join(chr(i) for i in range(32, 127) if chr(i) not in ALPHABET_HEAD))[:83]
ALLOWED = frozenset(ALPHABET_HEAD + """.,!?;:'\"-""")
KEYWORDS = ("SALAKIELI", "KIRJOKANSI")
SIGNS = (1, -1)
MODES = ("row", "body", "late")
MENU = tuple(product(KEYWORDS, SIGNS, MODES))
SEED = 20261203198
PREFIX = 24
NULL_COUNT = 39
PLAIN = (
    "AT DAWN WE WALKED TO THE SHORE. A LONE BOAT LAY ON THE SAND, WITH ITS OARS UNDER A RED CLOTH.",
    "KUN ILTA SAAPUI, PALASIMME KOTIIN. TUULI TOI MUKANAAN MEREN TUOKSUN JA KAUKAISEN LAULUN.",
    "THE GUIDE LIT A LAMP. WE FOLLOWED HER DOWN THE PATH AND FOUND THE OLD GATE OPEN.",
    "LAPSET LÄHTIVÄT AAMULLA JÄRVEN RANTAAN. HE NÄKIVÄT VENEEN JA KUULIVAT LINTUJEN LAULUN.",
    "ON THE FAR SIDE OF THE HILL THE ROAD TURNED NORTH. THERE WE FOUND THE HOUSE WE HAD SEEN FROM THE BRIDGE.",
    "KULJIMME METSÄN LÄPI JA PYSÄHDYIMME KIVEN LUO. JOEN TOISELLA PUOLELLA NÄKYI HEIKKO VALO.",
    "WE WATCHED THE CLOUDS GATHER OVER THE VALLEY. BY EVENING THE RAIN HAD WASHED THE TRACKS AWAY.",
    "YÖLLÄ KUU NOUSI JA VALAISI POLUN. AAMULLA PALASIMME SAMAA TIETÄ JA AUKAISIMME PORTIN.",
    "THE OLD SIGN READ 'Å, Ä, Ö!'. THE NUMBERS BELOW IT WERE 7 AND 9. " + ALPHABET,
)


def keyed_chart(keyword):
    prefix = "".join(char for index, char in enumerate(keyword) if char not in keyword[:index])
    return prefix + "".join(char for char in ALPHABET if char not in prefix)


def load_csv(csv_bytes):
    rows_by_panel = {}
    records = csv.DictReader(io.StringIO(csv_bytes.decode("utf-8")))
    for name, cells in groupby(records, key=lambda row: row["message"]):
        pair_rows = []
        index = 0
        for pair, row in groupby(cells, key=lambda cell: int(cell["row_pair"])):
            assert pair == len(pair_rows)
            values = []
            for cell in row:
                assert int(cell["index"]) == index
                values.append(int(cell["value"]))
                index += 1
            pair_rows.append(tuple(values))
        assert name not in rows_by_panel
        rows_by_panel[name] = tuple(pair_rows)
    assert tuple(rows_by_panel) == PANELS
    return rows_by_panel


def body_rows(raw_rows):
    return (raw_rows[0][1:],) + raw_rows[1:]


def flatten(rows):
    return tuple(chain.from_iterable(rows))


def decode(raw_rows, keyword, sign, mode):
    chart = keyed_chart(keyword)
    rows = body_rows(raw_rows)
    output = []
    for pair, row in enumerate(rows):
        if mode == "body":
            indicator = rows[0][0]
            skip = 0 if pair == 0 else None
        else:
            skip = int(mode == "late")
            if len(row) <= skip:
                raise ValueError(f"missing {mode} indicator on pair {pair}")
            indicator = row[skip]
        output.append("".join(chart[(glyph - sign * indicator) % 83]
                              for col, glyph in enumerate(row) if col != skip))
    return tuple(output)


def plants():
    assert len(set(ALPHABET)) == len(ALPHABET) == 83
    assert all(keyed_chart(word) == replay.disk(word) for word in KEYWORDS)
    summary = []
    for packet, (keyword, sign) in enumerate(product(KEYWORDS, SIGNS)):
        chart = replay.disk(keyword)
        cases = []
        for panel, source in enumerate(PLAIN):
            mode = MODES[panel // 3]
            widths = cycle((5 + panel, 22, 7, 18, 12))
            indicators = cycle((0, 1, 41, 82, 17, 66, 22))
            for _ in range((panel + packet) % 7):
                next(indicators)
            frame = (35 + packet * len(PLAIN) + panel) % 83
            offset = 0
            cipher_rows, plain_rows, used = [], [], []
            body_indicator = next(indicators) if mode == "body" else None
            while offset < len(source):
                fragment = source[offset:offset + next(widths)]
                offset += len(fragment)
                if mode == "body":
                    marker, indicator = (None if cipher_rows else 0), body_indicator
                else:
                    marker, indicator = int(mode == "late"), next(indicators)
                encoded = replay.forward_row(fragment, chart, sign, indicator, marker)
                cipher_rows.append(encoded if cipher_rows else (frame,) + encoded)
                plain_rows.append(fragment)
                used.append(indicator)
            cipher = tuple(cipher_rows)
            output = decode(cipher, keyword, sign, mode)
            assert output == tuple(plain_rows) and "".join(output) == source
            assert replay.reencrypt(cipher, output, keyword, sign, mode) == cipher
            aliases = []
            for other in MENU:
                if other == (keyword, sign, mode):
                    continue
                try:
                    if "".join(decode(cipher, *other)) == source:
                        aliases.append(other)
                except ValueError:
                    pass  # Some body-mode positive tails contain only a single payload cell.
            expected_aliases = [(keyword, -sign, mode)] if mode == "body" and body_indicator == 0 else []
            assert aliases == expected_aliases
            cases.append({"mode": mode, "panel": PANELS[panel], "frame": frame, "indicator_by_row": used,
                          "raw_row_widths": list(map(len, cipher)), "plain_cells": len(source),
                          "wrong_setting_aliases": aliases})
        assert {0, 1, 41, 82}.issubset({value for case in cases for value in case["indicator_by_row"]})
        summary.append({"keyword": keyword, "sign": sign, "panels": cases})

    singleton = ((42, 0), (82,), (1, 41))
    candidate = decode(singleton, KEYWORDS[0], 1, "row")
    assert candidate[:2] == ("", "")
    assert replay.reencrypt(singleton, candidate, KEYWORDS[0], 1, "row") == singleton
    try:
        decode(singleton, KEYWORDS[0], 1, "late")
    except ValueError:
        pass
    else:
        raise AssertionError("missing late indicator accepted")
    return summary


def no_doubles(values):
    return all(a != b for a, b in zip(values, values[1:]))


def pins_for_rows(rows, freeze_indicators):
    # Work in raw coordinates. The frame plus the first 24 body cells are pinned.
    remaining = 1 + PREFIX
    limits = []
    for pair, row in enumerate(rows):
        indicator_slots = 2 + (pair == 0) if freeze_indicators else 0
        limits.append(min(len(row), max(remaining, indicator_slots)))
        remaining -= len(row)
    return limits


def shuffled_panel(rows, freeze_indicators, rng):
    limits = pins_for_rows(rows, freeze_indicators)
    output, attempts = [], []
    for pair, (row, pinned) in enumerate(zip(rows, limits)):
        left = output[-1][-1:] if output else ()
        next_pair = pair + 1
        right = rows[next_pair][:1] if next_pair < len(rows) and limits[next_pair] else ()
        tail = list(row[pinned:])
        for attempt in range(1, 10_001):
            rng.shuffle(tail)
            sample = row[:pinned] + tuple(tail)
            if no_doubles(left + sample + right):
                output.append(sample)
                attempts.append(attempt)
                break
        else:
            raise RuntimeError(f"fixed null budget exceeded on pair {pair}")
    return tuple(output), attempts


def audit_shuffle(original, control, freeze_indicators):
    changed = 0
    for name, rows in original.items():
        old, new = flatten(rows), flatten(control[name])
        assert old[:25] == new[:25] and all(a != b for a, b in zip(new[:-1], new[1:]))
        assert list(map(len, rows)) == list(map(len, control[name]))
        for parent, shuffled in zip(rows, control[name]):
            assert Counter(parent) == Counter(shuffled)
        if freeze_indicators:
            old_markers = [row[:2] for row in body_rows(rows)]
            new_markers = [row[:2] for row in body_rows(control[name])]
            assert old_markers == new_markers
        changed += sum(a != b for a, b in zip(old, new))
    assert changed
    return changed


def null_packets(original, freeze_indicators, master):
    seen = {tuple(original.values())}
    for _ in range(NULL_COUNT):
        rejected = []
        for _ in range(1_000):
            seed = master.getrandbits(64)
            rng = random.Random(seed)
            simulated = {name: shuffled_panel(rows, freeze_indicators, rng) for name, rows in original.items()}
            control = {name: pair[0] for name, pair in simulated.items()}
            snapshot = tuple(control.values())
            if snapshot in seen:
                rejected.append(seed)
                continue
            seen.add(snapshot)
            receipt = {"seed": seed, "rejected_seeds": rejected,
                       "maximum_row_attempts": max(max(pair[1]) for pair in simulated.values()),
                       "changed_glyphs": audit_shuffle(original, control, freeze_indicators)}
            yield control, receipt
            break
        else:
            raise RuntimeError("fixed packet budget exceeded")


def test_menu(panels, physical_json=None):
    candidates = {}
    for keyword, sign, mode in MENU:
        panel_outputs, pupils = {}, 0
        for name, raw in panels.items():
            plain = decode(raw, keyword, sign, mode)
            reconstructed = replay.reencrypt(raw, plain, keyword, sign, mode)
            assert reconstructed == raw
            if physical_json is not None:
                pupils += replay.verify_picture(physical_json[name], reconstructed)
            panel_outputs[name] = {"text": "".join(plain), "row_lengths": list(map(len, plain))}
        texts = [panel["text"] for panel in panel_outputs.values()]
        setting = f"{keyword}/{sign:+d}/{mode}"
        candidates[setting] = {"panels": panel_outputs, "allowed": sum(c in ALLOWED for text in texts for c in text),
                               "chars": sum(map(len, texts)), "pupils_replayed": pupils}
    return candidates


def common_receipt(candidates):
    records = {}
    for setting, data in candidates.items():
        records[setting] = {field: data[field] for field in ("chars", "allowed", "pupils_replayed")}
    return records


def main():
    start = perf_counter()
    plant_receipt = plants()
    csv_bytes = CSV.read_bytes()
    panels = load_csv(csv_bytes)
    physical, json_panels = replay.physical_input()
    assert panels == physical
    assert all(rows[0][1] == 66 and no_doubles(flatten(rows)) for rows in panels.values())
    assert {glyph for rows in panels.values() for glyph in flatten(body_rows(rows))} == set(range(83))

    eye = test_menu(panels, physical_json=json_panels)
    master = random.Random(SEED)
    packet_receipts, all_nulls = {}, {}
    for arm, freeze in (("baseline", False), ("indicator_fixed", True)):
        all_nulls[arm] = []
        packet_receipts[arm] = []
        for packet, packet_receipt in null_packets(panels, freeze, master):
            candidates = test_menu(packet)
            all_nulls[arm].append(candidates)
            packet_receipt["outputs"] = common_receipt(candidates)
            packet_receipts[arm].append(packet_receipt)

    selected = {}
    for arm, packets in all_nulls.items():
        selected[arm] = {}
        for setting in eye:
            best = max(range(NULL_COUNT), key=lambda inspection: packets[inspection][setting]["allowed"])
            selected[arm][setting] = best + 1
    serialized = json.dumps({"eye": eye, "nulls": all_nulls}, ensure_ascii=False, indent=2) + "\n"
    bulk = serialized.encode("utf-8")
    OUTPUT.write_bytes(bulk)
    receipt = {"alphabet": ALPHABET, "charts": {word: keyed_chart(word) for word in KEYWORDS},
               "prefix": PREFIX, "seed": SEED, "plant_packets": plant_receipt,
               "input_sha256": {str(CSV.relative_to(ROOT)): hashlib.sha256(csv_bytes).hexdigest(),
                                str(JSON.relative_to(ROOT)): hashlib.sha256(JSON.read_bytes()).hexdigest()},
               "geometry": {name: {"frame": rows[0][0], "body_widths": list(map(len, body_rows(rows))),
                                   "row_indicators": [row[0] for row in body_rows(rows)],
                                   "late_indicators": [row[1] for row in body_rows(rows)]}
                            for name, rows in panels.items()},
               "eye": common_receipt(eye), "nulls": packet_receipts, "nulls_selected_for_inspection": selected,
               "output": {"path": str(OUTPUT.relative_to(ROOT)), "bytes": len(bulk),
                          "sha256": hashlib.sha256(bulk).hexdigest()}, "seconds": perf_counter() - start}
    RECEIPT.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"settings": len(eye), "null_packets": {k: len(v) for k, v in all_nulls.items()},
                      "plants": sum(len(packet["panels"]) for packet in plant_receipt), "seconds": receipt["seconds"]}))


if __name__ == "__main__":
    main()
