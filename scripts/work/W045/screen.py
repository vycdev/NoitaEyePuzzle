"""Screen the fixed W045 quote pairs for literal post-reset equality."""

import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
QUOTES = {
    "Q1": "UKKO POHJOLAN SOKEA",
    "Q2": "UNTAMOLAN UMPISILMÄ",
    "Q3": "TYTTÖ OLI TUONELAN SOKEA",
    "Q4": "PESI SILMÄT SIRKEÄKSI",
    "Q5": "LOI SILMÄNSÄ LUOTEHELLE",
}
PASSAGES = {
    "P01": (("east1", 52, 77), ("east2", 64, 89)),
    "P03": (("west1", 28, 56), ("east2", 33, 61)),
    "P09": (("east4", 67, 101), ("west4", 70, 104)),
    "P18": (("west4", 33, 66), ("east5", 32, 65)),
}
MINIMUM_TAIL = 5


def first_double_end(source):
    return next(
        (i for i in range(1, len(source)) if source[i - 1] == source[i]),
        None,
    )


def encode(source, state, reset_enabled):
    previous_letter = None
    glyphs = []
    for letter in source:
        glyph = (state + ALPHABET.index(letter)) % 83
        glyphs.append(glyph)
        state = (state + glyph) % 83
        if reset_enabled and letter == previous_letter:
            state = 0
        previous_letter = letter
    return glyphs


def verify_controls(quotes):
    controls = []
    for quote_id, quote in quotes.items():
        end = quote["double_end"]
        if quote["later_letters"] is None or quote["later_letters"] < MINIMUM_TAIL:
            continue
        source = quote["normalized"]
        for reset_enabled in (True, False):
            left = encode(source, 11, reset_enabled)
            right = encode(source, 47, reset_enabled)
            equal = [a == b for a, b in zip(left, right)]
            expected = [False] * (end + 1) + [reset_enabled] * (len(source) - end - 1)
            if len(left) != len(right) or equal != expected:
                raise RuntimeError(f"Synthetic control failed for {quote_id}, reset={reset_enabled}")
            controls.append({
                "quote": quote_id,
                "reset": reset_enabled,
                "left_entry_state": 11,
                "right_entry_state": 47,
                "left_glyphs": left,
                "right_glyphs": right,
            })
    return controls


def load_bodies():
    panels = {panel for passage in PASSAGES.values() for panel, _, _ in passage}
    glyphs = {panel: [] for panel in panels}
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["message"] in panels:
                panel = glyphs[row["message"]]
                if int(row["index"]) != len(panel):
                    raise ValueError(f"CSV index out of order in {row['message']}")
                panel.append(int(row["value"]))
    bodies = {panel: values[1:] for panel, values in glyphs.items()}
    if any(not body or body[0] != 66 for body in bodies.values()):
        raise ValueError("Body framing check failed")
    for passage in PASSAGES.values():
        for panel, _, stop in passage:
            if stop > len(bodies[panel]):
                raise ValueError(f"Registered window exceeded {panel} body length")
    return bodies


def screen_cells(bodies, quotes):
    for passage_id, (left, right) in PASSAGES.items():
        left_panel, left_start, left_end = left
        right_panel, right_start, right_end = right
        width = min(left_end - left_start, right_end - right_start)
        for quote_id, quote in quotes.items():
            length = len(quote["normalized"])
            cell = {"passage": passage_id, "quote": quote_id}
            if length > width:
                yield {**cell, "status": "quote_does_not_fit"}
                continue
            if quote["double_end"] is None:
                yield {**cell, "status": "no_double"}
                continue
            if quote["later_letters"] < MINIMUM_TAIL:
                yield {**cell, "status": "short_suffix"}
                continue

            start = quote["double_end"] + 1
            left_suffix = bodies[left_panel][left_start + start:left_start + length]
            right_suffix = bodies[right_panel][right_start + start:right_start + length]
            if len(left_suffix) != length - start or len(right_suffix) != length - start:
                raise ValueError(f"Truncated suffix in {passage_id}/{quote_id}")
            mismatches = [
                offset
                for offset, (a, b) in enumerate(zip(left_suffix, right_suffix), start)
                if a != b
            ]
            first = None
            if mismatches:
                offset = mismatches[0]
                first = {
                    "quote_offset": offset,
                    "source_letter": quote["normalized"][offset],
                    "left_body_index": left_start + offset,
                    "right_body_index": right_start + offset,
                    "left_value": left_suffix[offset - start],
                    "right_value": right_suffix[offset - start],
                }
            yield {
                **cell,
                "status": "contradiction" if mismatches else "survivor",
                "left_suffix": left_suffix,
                "right_suffix": right_suffix,
                "mismatch_count": len(mismatches),
                "first_contradiction": first,
            }


def main():
    quotes = {}
    for quote_id, quote in QUOTES.items():
        source = "".join(letter for letter in quote if letter in ALPHABET)
        end = first_double_end(source)
        quotes[quote_id] = {
            "literal": quote,
            "normalized": source,
            "double_end": end,
            "later_letters": None if end is None else len(source) - end - 1,
        }

    controls = verify_controls(quotes)
    if not controls:
        raise RuntimeError("No eligible control quotes")
    cells = list(screen_cells(load_bodies(), quotes))
    result = {"quotes": quotes, "passages": PASSAGES, "controls": controls, "cells": cells}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
