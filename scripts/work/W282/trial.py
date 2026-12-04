"""Run the frozen W282 literal menu on bilingual plants, controls and Eye bodies."""

import csv
import hashlib
import json
import random
import subprocess
import sys
from collections import Counter
from itertools import groupby, product
from pathlib import Path
from time import perf_counter
from typing import NamedTuple, Optional

import replay


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES
from latin_homophonic_search import constrained_shuffle

SOURCE = ROOT / "data/derived/messages.json"
CSV = ROOT / "data/derived/trigrams.csv"
NOTE = ROOT / "notes/work/WORK_W282.md"
RESULT = ROOT / "results/work/W282"
BULK = ROOT / "generated/work_W282/scratch"
MODULUS = 83
HEAD = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
ALPHABET = (HEAD + "".join(chr(code) for code in range(32, 127) if chr(code) not in HEAD))[:MODULUS]
RANK = {char: rank for rank, char in enumerate(ALPHABET)}
KEYWORD = "SUMMONPORTAL"
KEY_RANKS = tuple(RANK[char] for char in KEYWORD)
PREFIX = 24
SEED = 20261203282
NULL_COUNT = 39


class Setting(NamedTuple):
    reflected: Optional[bool]
    reverse_ew: bool
    sign: int

    @property
    def label(self):
        order = "NSWE" if self.reverse_ew else "NSEW"
        start = "UR" if self.reflected else "UL"
        route = "mask-only" if self.reflected is None else f"{start}-{order}"
        return f"{route}/{self.sign:+d}"


ROUTES = tuple(product((False, True), repeat=2))
PRIMARY = tuple(Setting(*route, sign) for route, sign in product(ROUTES, (1, -1)))
MENU = PRIMARY + tuple(Setting(*route, 0) for route in ROUTES) + tuple(
    Setting(None, False, sign) for sign in (1, -1)
)
QUADRANTS = (
    (0, 1, 4, 5), (2, 3, 6, 7), (10, 11, 14, 15), (8, 9, 12, 13),
)
PASSAGES = (
    (
        "THE LAST TRAIN LEFT BEFORE DAWN. WE WALKED TO THE STATION WITH OUR BAGS "
        "AND WAITED UNTIL THE LAMPS ALONG THE TRACK WENT OUT.",
        "RAIN HAD FILLED THE BOAT OVERNIGHT. HELEN TOOK A BUCKET FROM THE SHED "
        "WHILE HER BROTHER UNFASTENED THE ROPE FROM THE PIER.",
        "MY AUNT MADE COFFEE WHILE I OPENED THE WINDOWS. OUTSIDE THE FIRST SWALLOWS "
        "WERE CIRCLING THE ROOF OF THE EMPTY BARN.",
    ), (
        "JÄRVI OLI AAMULLA TYYNI. NOSTIMME VERKOT VENEESEEN JA SOUDIMME KOTIIN, "
        "KUN AURINKO NOUSI MÄNTYJEN YLÄPUOLELLE. KEITIMME KAHVIA.",
        "METSÄSSÄ SATAA HILJAA. KULJEMME POLKUA PITKIN VANHALLE SILLALLE JA "
        "PYSÄHDYMME KUUNTELEMAAN, KUN VESI KOHAHTAA KIVIIN.",
        "NAAPURI TOI MEILLE KORILLISEN OMENOITA. LAPSET PESIVÄT HEDELMÄT JA "
        "VEIVÄT SUURIMMAT OMENAT KEITTIÖÖN ILTAPALAA VARTEN.",
    ),
)


def now():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def digest(content):
    return hashlib.sha256(content).hexdigest()


def pin(path):
    content = path.read_bytes()
    return {"path": str(path.relative_to(ROOT)), "bytes": len(content), "sha256": digest(content)}


def dump(path, payload):
    content = (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    return {"path": str(path.relative_to(ROOT)), "bytes": len(content), "sha256": digest(content)}


def protocol_hash():
    note = NOTE.read_text(encoding="utf-8")
    rule = note.split("## Test as fixed before running\n", 1)[1].split("## What was run\n", 1)[0]
    return digest(rule.encode("utf-8"))


def local_route(size, setting):
    if setting.reflected is None:
        return tuple(range(size))
    turns = (0, 2, 3, 1) if setting.reverse_ew else (0, 2, 1, 3)
    return tuple(index for turn in turns for index in QUADRANTS[(turn + setting.reflected) % 4] if index < size)


def route_indices(size, setting):
    return tuple(
        start + index
        for start in range(0, size, 16)
        for index in local_route(min(16, size - start), setting)
    )


def decode(body, setting, chart_rank):
    plain = [""] * len(body)
    for cell, glyph in zip(route_indices(len(body), setting), body):
        mask = setting.sign * KEY_RANKS[cell % len(KEY_RANKS)]
        plain[cell] = ALPHABET[(chart_rank[glyph] - mask) % MODULUS]
    assert all(plain)
    return "".join(plain)


def calibrate():
    assert len(RANK) == MODULUS and len(KEYWORD) == 12 and KEY_RANKS == replay.KEY_RANKS
    for setting, size in product(MENU, range(17)):
        order = local_route(size, setting)
        assert sorted(order) == list(range(size))
        assert order == replay.block_visits(size, setting.reflected, setting.reverse_ew)
    chart = tuple(glyph for glyph in range(125) if glyph % 3 != 1)
    assert len(chart) == MODULUS and chart != tuple(range(MODULUS))
    chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    samples = []
    for packet in range(12):
        bodies = []
        for body in range(3):
            length = 80 + 16 * (packet % 2) + (3 * packet + body) % 16
            passage = PASSAGES[(packet + body) % 2][body]
            assert length <= len(passage)
            bodies.append(passage[:length])
        samples.append(bodies)
    assert {len(text) % 16 for bilingual in samples for text in bilingual} == set(range(16))
    for text, setting in product((text for packet in samples for text in packet), MENU):
        framed = replay.encode(text, setting, ALPHABET, chart, 124)
        assert framed[0] == 124 and decode(framed[1:], setting, chart_rank) == text, (setting, len(text))
    for setting in MENU:
        framed = replay.encode(ALPHABET, setting, ALPHABET, chart, 124)
        assert decode(framed[1:], setting, chart_rank) == ALPHABET
        if setting in PRIMARY:
            assert decode(framed[1:], Setting(None, False, setting.sign), chart_rank) != ALPHABET
            assert decode(framed[1:], setting._replace(sign=0), chart_rank) != ALPHABET
    return {
        "lengths": [[len(text) for text in packet] for packet in samples],
        "remainder_counts": dict(sorted(Counter(len(text) % 16 for packet in samples for text in packet).items())),
        "bilingual_body_decodes": 36 * len(MENU),
        "inventory_controls": len(MENU),
        "matched_wrong_control_decodes": 2 * len(PRIMARY),
        "local_route_checks": 17 * len(MENU),
    }


def load_panels():
    source = json.loads(SOURCE.read_text(encoding="utf-8"))["messages"]
    values = {name: [] for name in NAMES}
    records = {name: [] for name in NAMES}
    with CSV.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            name, digits = row["message"], row["digits_base5"]
            assert int(row["index"]) == len(values[name])
            assert len(digits) == 3 and set(digits) <= set("01234")
            records[name].append((int(row["row_pair"]), row["type"], digits))
            values[name].append(int(row["value"]))
    panels = []
    for name in NAMES:
        message = source[name]
        rows = replay.original_rows(message)
        layout = replay.physical_layout(rows)
        parsed = replay.read_physical(rows, layout)
        assert tuple(records[name]) == parsed
        assert tuple(values[name]) == tuple(int(digits, 5) for _, _, digits in parsed) == tuple(message["values"])
        assert tuple(cells for _, _, cells in layout) == tuple(
            tuple(map(tuple, trigram["coordinates"])) for trigram in message["trigrams"]
        )
        frame, *body = values[name]
        assert body[0] == 66 and all(a != b for a, b in zip(body, body[1:]))
        panels.append((frame, tuple(body), rows, layout, parsed))
    return tuple(panels)


def histogram_nulls(original):
    rng = random.Random(SEED)
    nulls, receipts = [], []
    tails = tuple(body[PREFIX:] for body in original)
    for _ in range(NULL_COUNT):
        draws = []
        for _ in range(100):
            seed = rng.getrandbits(64)
            shuffled, attempts = constrained_shuffle(tails, seed)
            candidate = tuple(body[:PREFIX] + tuple(tail) for body, tail in zip(original, shuffled))
            draws.append({"seed": seed, "tail_shuffle_attempts": attempts})
            if candidate in nulls or any(
                result == body or result[PREFIX - 1] == result[PREFIX]
                for body, result in zip(original, candidate)
            ):
                continue
            verify_null(original, candidate)
            nulls.append(candidate)
            receipts.append({"draws": draws, "changed_cells": changed_cells(original, candidate)})
            break
        else:
            raise RuntimeError("prefix-conditioned null cap reached")
    return nulls, receipts


def verify_null(original, candidate):
    for body, shuffled in zip(original, candidate):
        assert shuffled[:PREFIX] == body[:PREFIX] and len(shuffled) == len(body)
        assert Counter(shuffled) == Counter(body)
        assert all(a != b for a, b in zip(shuffled, shuffled[1:]))


def changed_cells(original, candidate):
    return sum(a != b for body, other in zip(original, candidate) for a, b in zip(body, other))


def packet_outputs(panels, bodies, chart, menu=MENU):
    chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    frames_and_rows = []
    for (frame, original, eye_rows, layout, records), body in zip(panels, bodies):
        shape = tuple(map(len, eye_rows))
        expected = eye_rows if body == original else replay.null_rows(records, body, layout, shape)
        frames_and_rows.append((frame, layout, shape, expected))
    outputs = []
    for setting in menu:
        decoded = tuple(decode(body, setting, chart_rank) for body in bodies)
        for body, text, frame_info in zip(bodies, decoded, frames_and_rows):
            frame, layout, shape, expected = frame_info
            framed = replay.encode(text, setting, ALPHABET, chart, frame)
            assert framed == (frame,) + body
            assert replay.scatter(framed, layout, shape) == expected
        outputs.append(decoded)
    return tuple(outputs)


def measures(texts):
    head = sum(char in HEAD for body in texts for char in body)
    runs = (
        sum(1 for _ in group)
        for body in texts
        for allowed, group in groupby(body, HEAD.__contains__)
        if allowed
    )
    run = max(runs, default=0)
    return {"head_cells": head, "longest_head_run": run}


def summarize_controls(outputs):
    scores = [[measures(setting) for setting in packet] for packet in outputs]
    winners = [max(range(len(scores)), key=lambda index: scores[index][setting]["head_cells"])
               for setting in range(len(scores[0]))]
    selected = tuple(outputs[index][setting] for setting, index in enumerate(winners))
    return scores, winners, selected


def main():
    start_utc, start = now(), perf_counter()
    frozen = protocol_hash()
    code = [pin(HERE / name) for name in ("trial.py", "replay.py")]
    plants = calibrate()
    panels = load_panels()
    original = tuple(body for _, body, _, _, _ in panels)
    chart = tuple(sorted(set.union(*(set(body) for body in original))))
    assert len(chart) == MODULUS
    nulls, null_receipts = histogram_nulls(original)
    null_outputs = [packet_outputs(panels, packet, chart) for packet in nulls]
    null_scores, winners, selected = summarize_controls(null_outputs)
    eyes = packet_outputs(panels, original, chart)
    content = dump(BULK / "literal_outputs.json", {
        "names": NAMES, "settings": [setting.label for setting in MENU],
        "eye": eyes, "histogram_selected": selected, "histogram_all": null_outputs,
    })
    receipt = {
        "protocol_sha256": frozen, "code": code, "inputs": [pin(SOURCE), pin(CSV)],
        "start_utc": start_utc, "end_utc": now(), "seconds": round(perf_counter() - start, 6),
        "chart": chart, "alphabet": ALPHABET, "keyword_ranks": KEY_RANKS,
        "settings": [setting.label for setting in MENU], "frames": [panel[0] for panel in panels],
        "body_lengths": list(map(len, original)), "plants": plants, "seed": SEED,
        "ranks_replayed": len(MENU) * (1 + len(nulls)) * sum(1 + len(body) for body in original),
        "eye": [measures(texts) for texts in eyes], "histogram_nulls": null_receipts,
        "histogram_scores": null_scores, "histogram_winning_null_1_based": [index + 1 for index in winners],
        "bulk": content,
    }
    dump(RESULT / "literal.json", receipt)
    print(json.dumps({key: receipt[key] for key in ("start_utc", "end_utc", "seconds", "plants", "ranks_replayed", "bulk")}))


if __name__ == "__main__":
    main()
