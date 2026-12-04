"""Freeze and replay the Sampo title-ring decryption menu."""

import csv
import hashlib
import itertools
import json
import random
import re
import sys
import time
import unicodedata
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from string import ascii_uppercase

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))

from corpus import NAMES
from latin_homophonic_search import constrained_shuffle
from work.W055.sampo_trial import ALPHABET, HEAD, TITLES
from work.W304 import replay

NOTE = ROOT / "notes/work/WORK_W304.md"
SOURCE = ROOT / "notes/gather/GATHER_2213.md"
CSV = ROOT / "data/derived/trigrams.csv"
JSON = ROOT / "data/derived/messages.json"
RESULT = ROOT / "results/work/W304/receipt.json"
BULK = ROOT / "generated/work_W304/all_outputs.jsonl"
MODULUS = 83
PERIOD = 14
N_NULL = 39
MASTER_SEED = 20261203304
IDENTITY = tuple(range(PERIOD))
PALETTE = HEAD + ".,!?;:'\"-"
PALETTE_SPAN = re.compile(f"[{re.escape(PALETTE)}]+")


@dataclass(frozen=True)
class Setting:
    bank: str
    order: str
    growing: bool
    sign: int
    indicator: bool

    @property
    def label(self):
        return "_".join((
            self.bank, self.order, "growing" if self.growing else "fixed",
            "plus" if self.sign == 1 else "minus",
            "indicator" if self.indicator else "data",
        ))

    def rings(self, source, order):
        if self.bank == "base":
            return (ALPHABET,) * PERIOD
        indices = order if self.order == "forward" else order[::-1]
        return tuple(source[index] for index in indices)


MENU = tuple(
    Setting(bank, order, growing, sign, indicator)
    for bank, orders in (("titles", ("forward", "reverse")), ("base", ("constant",)))
    for order, growing, sign, indicator in itertools.product(
        orders, (True, False), (1, -1), (False, True)
    )
)
TITLE_MENU = tuple(setting for setting in MENU if setting.bank == "titles")


def build_rings():
    normalized = tuple(
        "".join(letter for letter in unicodedata.normalize("NFC", title).upper()
                if letter in ascii_uppercase)
        for title in TITLES
    )
    rings = tuple("".join(dict.fromkeys(title + ALPHABET)) for title in normalized)
    assert len(set(rings)) == PERIOD
    assert all(len(ring) == len(set(ring)) == MODULUS for ring in rings)
    assert all(ring[26:] == ALPHABET[26:] for ring in rings)
    return normalized, rings


@lru_cache(maxsize=None)
def decode_table(ring, step):
    return "".join(ring[(ring.index(symbol) - step) % MODULUS] for symbol in ALPHABET)


def decrypt(body, ranks, setting, rings):
    text = []
    for offset, label in enumerate(body[setting.indicator:]):
        lap, stage = divmod(offset, PERIOD)
        step = setting.sign * (lap + 1 if setting.growing else 1)
        text.append(decode_table(rings[stage], step % MODULUS)[ranks[label]])
    return "".join(text)


def encrypt(text, chart, setting, rings):
    body = [66] if setting.indicator else []
    for offset, char in enumerate(text):
        lap, stage = divmod(offset, PERIOD)
        ring = rings[stage]
        step = setting.sign * (lap + 1 if setting.growing else 1)
        moved = ring[(ring.index(char) + step) % MODULUS]
        body.append(chart[ALPHABET.index(moved)])
    return body


def read_csv():
    raw = {name: [] for name in NAMES}
    with CSV.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            body = raw[row["message"]]
            assert int(row["index"]) == len(body)
            body.append(int(row["value"]))
    return raw


PLANT_PASSAGES = (
    "THE KEEPER OPENED THE GATE AT DAWN. TWO RIDERS CROSSED THE BRIDGE BEFORE THE FOG LIFTED. THE KEEPER THEN MARKED THEIR PASSAGE IN THE LEDGER.",
    "THE SMALL BOAT PASSED THE HEADLAND JUST BEFORE DARK. ITS CREW COULD SEE THE LIGHT IN THE WINDOW AS THEY ROWED TOWARD THE SHELTER OF THE HARBOR.",
    "HE SET THE BREAD ON THE TABLE AND LOOKED OUT AT THE GARDEN. THE ROSES HAD BEEN WHITE THE DAY BEFORE. THIS MORNING THEIR PETALS WERE PALE PINK.",
    "WE TURNED BACK AT THE BROKEN FENCE. THE ROAD BEYOND IT WAS COVERED BY WATER, AND THE FARMER TOLD US TO WAIT FOR THE RIVER TO DROP BEFORE CROSSING.",
    "AFTER THE LAST TRAIN LEFT THE STATION, THE CLERK CLOSED THE OFFICE. HE FOUND A SMALL LEATHER BAG ON THE BENCH AND PUT IT BESIDE THE TICKET WINDOW.",
    "SHE HAD WRITTEN THE ADDRESS ON THE OUTSIDE OF THE ENVELOPE. THE HOUSE NUMBER WAS HARD TO SEE, SO SHE COPIED IT AGAIN IN INK BEFORE SENDING THE LETTER.",
    "WHEN THE WIND FELL, WE COULD HEAR THE OLD CLOCK IN THE CHURCH TOWER. IT STRUCK TWICE, AND THEN A DOG BEGAN TO BARK FROM THE FAR SIDE OF THE SQUARE.",
    "THE CARPENTER MEASURED THE DOOR AGAIN BEFORE CUTTING THE WOOD. ANNA HELD THE FRAME STEADY WHILE HE MARKED BOTH CORNERS WITH THE POINT OF HIS KNIFE.",
    "VARTIJA AVASI PORTIN AAMULLA. KAKSI RATSASTAJAA YLITTI SILLAN ENNEN KUIN SUMU HÄLVENI. VARTIJA MERKITSI HEIDÄN KULKUNSA KIRJAAN JA SULKI PORTIN.",
    "PIENI VENE OHITTI NIEMEN JUURI ENNEN PIMEÄÄ. SOUTAJAT NÄKIVÄT VALON IKKUNASSA, KUN HE KÄÄNTYIVÄT KOHTI SATAMAA. RANNALLA HEITÄ ODOTTIVAT LAPSET.",
    "HÄN NOSTI LEIVÄN PÖYDÄLLE JA KATSOI ULOS PUUTARHAAN. EILEN RUUSUT OLIVAT VALKOISIA. TÄNÄÄN NIIDEN TERÄLEHDET OLIVAT VAALEANPUNAISIA.",
    "KÄÄNNYIMME TAKAISIN RIKKOUTUNEEN AIDAN LUONA. TIE OLI VEDEN PEITOSSA, JA MAANVILJELIJÄ PYYSI MEITÄ ODOTTAMAAN, ETTÄ VESI LASKISI ENNEN YLITYSTÄ.",
    "KUN VIIMEINEN JUNA LÄHTI ASEMALTA, VIRKAILIJA SULKI TOIMISTON. HÄN LÖYSI PENKILTÄ PIENEN NAHKALAUKUN JA ASETTI SEN LIPPUKASSAN VIEREEN.",
    "HÄN OLI KIRJOITTANUT OSOITTEEN KUOREEN. TALON NUMEROA OLI VAIKEA LUKEA, JOTEN HÄN KIRJOITTI SEN UUDELLEEN MUSTEELLA ENNEN KIRJEEN LÄHETTÄMISTÄ.",
    "KUN TUULI LAANTUI, KUULIMME KIRKONTORNIN VANHAN KELLON. SE LÖI KAHDESTI, JA SITTEN KOIRA ALKOI HAUKKUA TORIN TOISELLA PUOLELLA VANHAN LADON VIERESSÄ.",
    "PUUSEPPÄ MITTASI OVEN VIELÄ KERRAN ENNEN KUIN HÄN SAHASI LAUDAN. ANNA PITELI KARMIA PAIKALLAAN, KUN MIES MERKITSI MOLEMMAT KULMAT VEITSEN KÄRJELLÄ.",
)


def plant_controls(rings, reference_rings):
    chart = [glyph for glyph in range(125) if glyph % 3 != 1]
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    assert len(ranks) == MODULUS and chart != list(range(MODULUS)) and 66 in ranks
    lengths = list(range(112, 128))
    assert Counter({length % PERIOD for length in lengths}) == Counter(range(PERIOD))
    assert all(len(text) >= length for text, length in zip(PLANT_PASSAGES, lengths))
    outputs = 0
    audit_cells = 0
    for setting in MENU:
        bank = setting.rings(rings, IDENTITY)
        oracle = setting.rings(reference_rings, IDENTITY)
        for length, passage in zip(lengths, PLANT_PASSAGES):
            text = passage[:length]
            ciphertext = encrypt(text, chart, setting, bank)
            assert replay.encoder(
                text, oracle, setting.sign, setting.growing, setting.indicator,
                ALPHABET, chart,
            ) == ciphertext
            assert decrypt(ciphertext, ranks, setting, bank) == text
            outputs += 1
        width = PERIOD * (MODULUS if setting.growing else 1)
        for offset in range(width):
            lap, stage = divmod(offset, PERIOD)
            step = setting.sign * (lap + 1 if setting.growing else 1)
            decoded = decode_table(bank[stage], step % MODULUS)
            encoded = replay.rotation_map(oracle[stage], step)
            assert "".join(encoded[letter] for letter in decoded) == ALPHABET
            audit_cells += MODULUS
    return {"lengths": lengths, "exact_bodies": outputs, "audit_clock_symbols": audit_cells}


def no_doubles(body):
    return all(a != b for a, b in zip(body, body[1:]))


def histogram_null(bodies, seed):
    rng = random.Random(seed)
    prefixes = [body[:24] for body in bodies]
    suffixes = [body[24:] for body in bodies]
    attempted_shuffles = 0
    for seam_attempt in range(1, 101):
        tails, attempts = constrained_shuffle(suffixes, rng.getrandbits(64))
        attempted_shuffles += sum(attempts)
        if all(prefix[-1] != tail[0] for prefix, tail in zip(prefixes, tails)):
            packet = [prefix + tail for prefix, tail in zip(prefixes, tails)]
            if packet == bodies:
                continue
            assert all(
                len(after) == len(before) and after[:24] == before[:24]
                and Counter(after) == Counter(before) and no_doubles(after)
                for before, after in zip(bodies, packet)
            )
            changes = sum(a != b for before, after in zip(bodies, packet) for a, b in zip(before, after))
            return packet, {"seam_attempts": seam_attempt, "suffix_attempts": attempted_shuffles,
                            "changed_cells": changes}
    raise RuntimeError(f"Seam budget exceeded for seed {seed}")


def title_null(seed, seen):
    rng = random.Random(seed)
    for attempt in range(1, 101):
        order = list(IDENTITY)
        rng.shuffle(order)
        order = tuple(order)
        if order not in seen:
            seen.update((order, order[::-1]))
            return order, attempt
    raise RuntimeError(f"Title order budget exceeded for seed {seed}")


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def describe(text):
    spans = list(PALETTE_SPAN.finditer(text))
    maximum = max((len(span.group()) for span in spans), default=0)
    long_spans = [[span.start(), span.group()] for span in spans if len(span.group()) >= 24]
    return sum(letter in HEAD for letter in text), maximum, long_spans


def decode_packet(bodies, chart, rings, reference_rings, menu, order, label, bulk):
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    outputs = {}
    for setting in menu:
        bank = setting.rings(rings, order)
        oracle = setting.rings(reference_rings, order)
        texts, head, spans, long_spans = [], [], [], []
        for name, body in zip(NAMES, bodies):
            text = decrypt(body, ranks, setting, bank)
            encoded = replay.encoder(
                text, oracle, setting.sign, setting.growing, setting.indicator,
                ALPHABET, chart,
            )
            assert encoded == body, (label, setting.label, name)
            texts.append(text)
            count, span, qualifying = describe(text)
            head.append(count)
            spans.append(span)
            long_spans.extend([name, start, span_text] for start, span_text in qualifying)
        output = {"setting": setting.label, "texts": texts, "head": head, "palette_runs": spans}
        bulk.write(json.dumps({"input": label, **output}, ensure_ascii=False) + "\n")
        outputs[setting.label] = {**output, "long_spans": long_spans}
    return outputs


def add_null(rows, selections, long_title_spans, outputs, draw, meta):
    metrics = {}
    for name, output in outputs.items():
        head = sum(output["head"])
        metrics[name] = [head, max(output["palette_runs"])]
        if name not in selections or head > sum(selections[name]["head"]):
            selections[name] = {"draw": draw, **output}
        if long_title_spans is not None:
            long_title_spans.extend([draw, name, *span] for span in output["long_spans"])
    rows.append({"draw": draw, **meta, "metrics_total_head_max_run": metrics})


def main():
    start = time.perf_counter()
    protocol = NOTE.read_text(encoding="utf-8").split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("## What was run\n", 1)[0].strip()
    normalized, rings = build_rings()
    source_titles, alphabet, reference_rings = replay.source_rings(SOURCE)
    assert tuple(source_titles) == TITLES and alphabet == ALPHABET and rings == reference_rings
    plants = plant_controls(rings, reference_rings)

    raw = read_csv()
    assert raw == replay.physical_bodies(JSON, CSV, NAMES)
    bodies = [raw[name][1:] for name in NAMES]
    assert all(body[0] == 66 and len(body) > 24 and no_doubles(body) for body in bodies)
    chart = sorted({glyph for body in bodies for glyph in body})
    assert len(chart) == MODULUS
    histogram_rows, histogram_selected = [], {}
    title_rows, title_selected, long_title_spans = [], {}, []
    seen_orders = {IDENTITY, IDENTITY[::-1]}
    rng = random.Random(MASTER_SEED)
    with BULK.open("w", encoding="utf-8") as bulk:
        eye = decode_packet(bodies, chart, rings, reference_rings, MENU, IDENTITY, "eye", bulk)
        for draw in range(1, N_NULL + 1):
            seed = rng.getrandbits(64)
            packet, attempts = histogram_null(bodies, seed)
            outputs = decode_packet(
                packet, chart, rings, reference_rings, MENU, IDENTITY, f"histogram_{draw}", bulk,
            )
            add_null(histogram_rows, histogram_selected, None, outputs, draw, {"seed": seed, **attempts})
        for draw in range(1, N_NULL + 1):
            seed = rng.getrandbits(64)
            order, attempts = title_null(seed, seen_orders)
            outputs = decode_packet(
                bodies, chart, rings, reference_rings, TITLE_MENU, order, f"title_{draw}", bulk,
            )
            add_null(title_rows, title_selected, long_title_spans, outputs, draw, {
                "seed": seed, "order": order, "order_attempts": attempts,
            })

    receipt = {
        "command": "python3 -B scripts/work/W304/trial.py",
        "python": sys.version.split()[0],
        "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
        "source_sha256": sha256(SOURCE),
        "input_sha256": {str(path.relative_to(ROOT)): sha256(path) for path in (CSV, JSON)},
        "names": NAMES, "chart": chart, "alphabet": ALPHABET,
        "titles": TITLES, "normalized": normalized, "rings": rings,
        "natural_body_lengths": list(map(len, bodies)),
        "raw_frames": [raw[name][0] for name in NAMES],
        "raw_trigrams_checked": sum(map(len, raw.values())),
        "main_plant_controls": plants,
        "master_seed": MASTER_SEED,
        "fixed_eye": eye,
        "histogram_nulls": histogram_rows,
        "histogram_null_selected": histogram_selected,
        "permuted_title_nulls": title_rows,
        "permuted_title_null_selected": title_selected,
        "permuted_title_spans_ge_24": long_title_spans,
        "independently_replayed_bodies": {
            "fixed_eye": len(MENU) * len(NAMES),
            "histogram_nulls": len(MENU) * N_NULL * len(NAMES),
            "permuted_title_nulls": len(TITLE_MENU) * N_NULL * len(NAMES),
        },
        "bulk": {"path": str(BULK.relative_to(ROOT)), "bytes": BULK.stat().st_size,
                 "sha256": sha256(BULK)},
        "seconds": time.perf_counter() - start,
    }
    RESULT.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: receipt[key] for key in (
        "natural_body_lengths", "main_plant_controls", "independently_replayed_bodies",
        "permuted_title_spans_ge_24", "seconds",
    )}))


if __name__ == "__main__":
    main()
