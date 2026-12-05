"""Replay the literal 34-orb title interruption and its fixed controls."""

import csv
import hashlib
import json
import random
import re
import sys
import time
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from string import ascii_uppercase
from typing import Optional

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))

from corpus import NAMES, triangles
from work.W060.solver import ALPHABET, HEAD
from work.W304.trial import TITLES
from work.W407 import replay

SOURCE = ROOT / "notes/gather/GATHER_2213.md"
CSV = ROOT / "data/derived/trigrams.csv"
JSON = ROOT / "data/derived/messages.json"
OUTPUT = ROOT / "generated/work_W407"
RESULT = ROOT / "results/work/W407"
NOTE = ROOT / "notes/work/WORK_W407.md"
LENGTHS = (97, 101, 116, 100, 135, 122, 117, 118, 112)
SYNTHETIC_LABELS = tuple(sorted((11 + 29 * index) % 125 for index in range(83)))
EXCEPTION = "Amulet of Yendor"
SEEDS = (202612054071, 202612054072, 202612054073)
STRICT_PALETTE = HEAD + ".,!?;:'\"()-"
EXPANDED_PALETTE = STRICT_PALETTE + "0123456789" + "".join(
    letter for letter in ALPHABET if letter.islower()
)
PATTERNS = tuple(re.compile(f"[{re.escape(palette)}]+")
                 for palette in (STRICT_PALETTE, EXPANDED_PALETTE))
SAMPLES = {
    "English": (
        "THE FERRY LEFT THE QUAY AS SOON AS THE FOG BEGAN TO LIFT. "
        "WE COULD SEE THE LIGHTHOUSE AGAIN, BUT ITS LAMP WAS STILL BURNING. "
        "THE CAPTAIN ASKED US TO WAIT IN THE CABIN UNTIL THE SEA GREW CALMER. "
        "I OPENED MY BAG AND TOOK OUT THE LETTER THAT MY SISTER HAD GIVEN ME. "
        "SHE HAD WRITTEN THAT A FRIEND WOULD BE WAITING ON THE OTHER SHORE. "
        "WHEN THE BOAT TURNED TOWARD THE HARBOR, I SAW SOMEONE WAVING FROM THE STEPS. "
        "MY SISTER HAD SENT HER NEIGHBOR WITH A SPARE COAT, AND WE WALKED HOME TOGETHER. "
    ),
    "Finnish": (
        "KUN SUMU HÄLVENI, LAUTTA LÄHTI SATAMASTA KOHTI SAARTA. "
        "MAJAKKA NÄKYI JO KAUKAA, MUTTA SEN VALO PALOI YHÄ. "
        "KAPTEENI PYYSi MEITÄ ODOTTAMAAN SISÄLLÄ, KUNNES MERI RAUHOITTUISI. "
        "AVASIN LAUKKUNI JA OTIN ESIIN KIRJEEN, JONKA SISARENI OLI ANTANUT MINULLE. "
        "HÄN KERTOI, ETTÄ YSTÄVÄ ODOTTAISI TOISELLA RANNALLA. "
        "KUN LAUTTA KÄÄNTYI SATAMAAN, NÄIN JONKUN HEILUTTAVAN KÄTTÄÄN PORTAILLA. "
        "SISARENI OLI LÄHETTÄNYT NAAPURINSA MINUA VASTAAN, JA KÄVELIMME KOTIIN YHDESSÄ. "
    ).upper(),
}


@dataclass(frozen=True)
class Offer:
    name: str
    order: tuple
    title: str = EXCEPTION
    count: Optional[int] = 34
    repeat: bool = False


def normalize(title):
    return "".join(letter for letter in title.upper() if letter in ascii_uppercase)


def steps(order):
    return tuple(ord(normalize(title)[0]) - 64 for title in order)


def total(title):
    return sum(ord(letter) - 64 for letter in normalize(title))


def trace(offer, length):
    ordinary = steps(offer.order)
    exceptional = total(offer.title)
    phase = 0
    output = [phase]
    for cell in range(length):
        interrupt = offer.count is not None and (
            cell == offer.count or (offer.repeat and cell % 35 == offer.count)
        )
        advance = exceptional if interrupt else ordinary[cell % 14]
        phase = (phase + advance) % 83
        output.append(phase)
    return tuple(output)


def menu():
    offers = [
        Offer("one-shot", TITLES),
        Offer("repeat-35", TITLES, repeat=True),
        Offer("regular", TITLES, count=None),
        Offer("early-33", TITLES, count=33),
        Offer("late-35", TITLES, count=35),
    ]
    order_rng, spelling_rng, pool_rng = (random.Random(seed) for seed in SEEDS)
    used = {steps(TITLES)}
    for _ in range(10_000):
        order = list(TITLES)
        order_rng.shuffle(order)
        signature = steps(order)
        if signature not in used:
            used.add(signature)
            offers.append(Offer(f"order-{len(used) - 1:02d}", tuple(order)))
        if len(used) == 100:
            break
    assert len(offers) == 104

    original = normalize(EXCEPTION)
    distinct = list(dict.fromkeys(original))
    used = {tuple(distinct)}
    for _ in range(10_000):
        order = distinct.copy()
        spelling_rng.shuffle(order)
        if tuple(order) not in used:
            used.add(tuple(order))
            rearranged = "".join(sorted(original, key=order.index))
            assert Counter(rearranged) == Counter(original)
            offers.append(Offer(f"spelling-{len(used) - 1:02d}", TITLES, rearranged))
        if len(used) == 100:
            break
    assert len(offers) == 203

    pool = "".join(map(normalize, TITLES))
    used = set()
    for _ in range(10_000):
        candidate = "".join(pool_rng.sample(pool, len(original)))
        if candidate not in used and total(candidate) % 83 != total(original) % 83:
            used.add(candidate)
            offers.append(Offer(f"pseudo-{len(used):02d}", TITLES, candidate))
        if len(used) == 99:
            break
    assert len(offers) == 302
    return offers


def primary_decode(wire, alphabet, ranks, phase):
    assert wire[1] == 66 and len(wire) == len(phase) + 1
    return "".join(alphabet[(ranks[label] - shift) % 83]
                   for label, shift in zip(wire[2:], phase))


def verify(text, frame, lengths, rows, expected_wire, alphabet, labels, phase):
    wire = replay.encode(text, alphabet, labels, phase, frame)
    assert wire == expected_wire
    assert replay.rows_from_wire(wire, lengths) == rows


def synthetic_widths(n):
    pairs, tail = divmod(n, 14)
    widths = [21, 21] * pairs
    if tail:
        width = 3 * (tail // 2)
        widths.extend((width + 2, width + 1) if tail % 2 else (width, width))
    return widths


def plant_preflight(offers, traces, independent, alphabet):
    """Make supplied-key wires with the streaming clock before Eye access."""
    frame = 124
    labels = SYNTHETIC_LABELS
    ranks = {label: rank for rank, label in enumerate(labels)}
    assert len(ranks) == 83 and 66 in ranks and labels != tuple(range(83))
    positives = 0
    decoy_comparisons = 0
    for passage in SAMPLES.values():
        for panel, length in enumerate(LENGTHS):
            offset = 37 * panel
            text = passage[offset:offset + length]
            assert len(text) == length and set(text) <= set(alphabet)
            widths = synthetic_widths(length + 2)
            for index, (phase, check_phase) in enumerate(zip(traces, independent)):
                wire = (frame, 66, *(labels[(alphabet.index(c) + g) % 83]
                                     for c, g in zip(text, phase)))
                rows = replay.rows_from_wire(wire, widths)
                recovered_wire = tuple(item["value"] for item in triangles(rows))
                decoded = primary_decode(recovered_wire, ALPHABET, ranks, phase[:length + 1])
                assert decoded == text
                verify(decoded, frame, widths, rows, recovered_wire, alphabet, labels, check_phase)
                positives += 1
                if index >= 5:
                    continue
                for other in range(5):
                    if other == index:
                        continue
                    wrong_phase = traces[other][:length + 1]
                    wrong = primary_decode(recovered_wire, ALPHABET, ranks, wrong_phase)
                    assert wrong != text
                    assert [a != b for a, b in zip(wrong, text)] == [
                        a != b for a, b in zip(phase[:length], wrong_phase[:length])
                    ]
                    decoy_comparisons += 1
    assert positives == len(offers) * len(LENGTHS) * len(SAMPLES)
    return positives, decoy_comparisons


def eye_input():
    wires = {name: [] for name in NAMES}
    with CSV.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            wire = wires[row["message"]]
            assert len(wire) == int(row["index"])
            wire.append(int(row["value"]))
    physical = replay.physical_bodies(JSON, CSV, NAMES)
    assert wires == physical
    assert all(wires[name][1] == 66 for name in NAMES)
    assert tuple(len(wires[name]) - 2 for name in NAMES) == LENGTHS
    labels = tuple(sorted({label for wire in wires.values() for label in wire[1:]}))
    assert len(labels) == 83
    bodies = json.loads(JSON.read_text(encoding="utf-8"))["messages"]
    return {name: tuple(wire) for name, wire in wires.items()}, labels, {
        name: bodies[name]["rows"] for name in NAMES
    }


def describe(text):
    head = sum(letter in HEAD for letter in text)
    runs = [max((len(hit.group()) for hit in pattern.finditer(text)), default=0)
            for pattern in PATTERNS]
    return [head, *runs]


def digest(path):
    data = path.read_bytes()
    return {"size_bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def trials(offers, traces, independent, alphabet, wires, labels, rows):
    ranks = {label: rank for rank, label in enumerate(labels)}
    widths = {name: list(map(len, panel)) for name, panel in rows.items()}
    packets = {}
    settings = {}
    for offer, phase, check_phase in zip(offers, traces, independent):
        texts = {}
        for name, wire in wires.items():
            decoded = primary_decode(wire, ALPHABET, ranks, phase[:len(wire) - 1])
            verify(decoded, wire[0], widths[name], rows[name], wire, alphabet, labels, check_phase)
            texts[name] = decoded
        packet = packets.setdefault(tuple(texts.values()), {"bodies": texts, "offers": []})
        packet["offers"].append(offer.name)
        settings[offer.name] = {
            "first_letter_steps": steps(offer.order),
            "exception_letters": normalize(offer.title),
            "exception_total": total(offer.title),
            "first_count": offer.count, "repeat_35": offer.repeat,
            "representative": packet["offers"][0],
        }
    return list(packets.values()), settings


def main():
    started = time.monotonic()
    assert "## Test as fixed before running" in NOTE.read_text(encoding="utf-8")
    titles, alphabet, exception = replay.source(SOURCE)
    assert (titles, alphabet, exception) == (TITLES, ALPHABET, EXCEPTION)
    offers = menu()
    traces = [trace(offer, max(LENGTHS)) for offer in offers]
    independent = [replay.phases(offer.order, offer.title, offer.count, offer.repeat, max(LENGTHS))
                   for offer in offers]
    assert traces == independent
    assert total(EXCEPTION) == 174 and steps(TITLES)[34 % 14] == 3
    assert traces[0][:35] == traces[2][:35]
    assert {(a - b) % 83 for a, b in zip(traces[0][35:], traces[2][35:])} == {5}
    assert all(g == traces[0] for g in traces[104:203])
    plants, comparisons = plant_preflight(offers, traces, independent, alphabet)
    before_target = time.monotonic()
    wires, labels, rows = eye_input()
    packets, settings = trials(offers, traces, independent, alphabet, wires, labels, rows)
    assert [packet["offers"][0] for packet in packets[:5]] == [o.name for o in offers[:5]]
    for packet in packets:
        packet["diagnostics"] = {name: describe(text) for name, text in packet["bodies"].items()}
    bulk = OUTPUT / "eye_packets.jsonl"
    with bulk.open("w", encoding="utf-8") as handle:
        for packet in packets:
            print(json.dumps(packet, ensure_ascii=False), file=handle)
    receipt = {
        "alphabet": alphabet,
        "chart_labels": labels,
        "raw_frames": [wire[0] for wire in wires.values()],
        "indicator": 66,
        "panels": NAMES,
        "lengths": LENGTHS,
        "sources": {str(path.relative_to(ROOT)): digest(path) for path in (SOURCE, CSV, JSON)},
        "seeds": SEEDS,
        "regular_titles": titles,
        "menu": settings,
        "nominal_offers": len(offers),
        "independent_phase_checks": sum(map(len, traces)),
        "distinct_eye_packets": len(packets),
        "plant_bodies": plants,
        "plant_wrong_schedule_checks": comparisons,
        "eye_replayed_bodies": len(offers) * len(NAMES),
        "eye_replayed_raw_trigrams": len(offers) * sum(len(wire) for wire in wires.values()),
        "fixed_packets": packets[:5],
        "bulk": {str(bulk.relative_to(ROOT)): digest(bulk)},
        "command": "python3 -B scripts/work/W407/trial.py",
        "pretarget_seconds": before_target - started,
        "elapsed_seconds": time.monotonic() - started,
    }
    (RESULT / "literal.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n",
                                        encoding="utf-8")
    print(json.dumps({key: receipt[key] for key in (
        "nominal_offers", "independent_phase_checks", "distinct_eye_packets",
        "plant_bodies", "plant_wrong_schedule_checks", "eye_replayed_bodies",
        "eye_replayed_raw_trigrams", "pretarget_seconds", "elapsed_seconds",
    )}))


if __name__ == "__main__":
    main()
