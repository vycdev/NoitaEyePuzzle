"""Frame the W297 printed clock with W295's external indicator and null laws."""

import importlib
import random
import signal
import sys
import time
from contextlib import contextmanager
from math import fsum
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NOTE = ROOT / "notes/work/WORK_W314.md"
OUT = ROOT / "results/work/W314"
BULK = ROOT / "generated/work_W314/scratch"
sys.path.insert(0, str(ROOT / "scripts"))

from work.W295 import protocol as frame
from work.W297 import protocol as gear


@contextmanager
def legacy_protocol(protocol):
    """Bind the unqualified dependency during legacy module imports only."""
    previous = sys.modules.get("protocol")
    sys.modules["protocol"] = protocol
    try:
        yield
    finally:
        if previous is None:
            del sys.modules["protocol"]
        else:
            sys.modules["protocol"] = previous


with legacy_protocol(gear):
    search = importlib.import_module("work.W297.clock_search")
    sampling = importlib.import_module("work.W297.sampling")
    gear_audit = importlib.import_module("work.W297.audit")
with legacy_protocol(frame):
    controls = importlib.import_module("work.W295.cases")
    frame_audit = importlib.import_module("work.W295.verify")

SEED = 20261204314
MIN_CORRECT = 998
MIN_PLANTS = 3
TOTAL = sum(frame.PAYLOAD)
NULLS = frame.KINDS[1:]

assert frame.LENGTHS == gear.LENGTHS and frame.MOD == gear.MOD
assert frame.PALETTES == gear.PALETTES and frame.FRESH == gear.FRESH
assert frame.PAYLOAD == (97, 101, 116, 100, 135, 122, 117, 118, 112)
assert TOTAL == 1018 and frame.TERMS == 1000


def rng_for(*parts):
    return random.Random("|".join(map(str, ("W314", SEED, *parts))))


def make_plant(runes, numbers, key, rng, used):
    chosen, plaintext, ciphertext, proposals = [], [], [], []
    delta, phases = key
    shifted = dict.fromkeys(phases, delta)
    for name, length in zip(gear.BODIES, frame.PAYLOAD):
        for attempt in range(1, frame.SOURCE_DRAWS + 1):
            window, body = sampling.draw_window(runes, numbers, length, used + chosen, rng)
            cipher = frame.frame(sampling.encode(body, shifted))
            if not frame.repeats(cipher):
                break
        else:
            raise sampling.Exhausted(f"{frame.SOURCE_DRAWS} source proposals exhausted at {name}")
        chosen.append(window)
        plaintext.append(list(body))
        ciphertext.append(cipher)
        proposals.append(attempt)
    frame.validate(ciphertext)
    used.extend(chosen)
    return {
        "key": key, "windows": chosen, "text": plaintext, "cipher": ciphertext,
        "source_proposals": proposals,
    }


def cohort(books, stage, salt=None):
    if stage == "development":
        assert salt is None
        bands = (gear.CALIBRATION, gear.CALIBRATION)
        prefix = "D"
    else:
        assert stage == "fresh" and salt is not None
        bands = gear.FRESH
        prefix = "P"
    ids = [f"{prefix}{n:02d}" for n in range(1, 17)]
    rng_for(stage, salt, "ids").shuffle(ids)
    used = {language: [] for language in gear.PALETTES}
    tickets = {}
    for language in gear.PALETTES:
        for ordinal, band in enumerate(bands, 1):
            seed = (stage, salt, language, ordinal)
            key = sampling.sample_key(rng_for(*seed, "key"))
            try:
                plant = make_plant(books[language], band, key, rng_for(*seed, "windows"),
                                   used[language])
            except sampling.Exhausted as exc:
                plant = {"cipher": None, "key": key, "error": str(exc)}
            for kind in frame.KINDS:
                if kind == "plant":
                    payload = plant
                elif plant["cipher"] is None:
                    payload = {"cipher": None, "error": "Plant source cap"}
                else:
                    try:
                        payload = controls.make_null(plant["cipher"], kind, rng_for(*seed, kind))
                    except sampling.Exhausted as exc:
                        payload = {"cipher": None, "error": str(exc)}
                tickets[ids.pop()] = {
                    "language": language, "ordinal": ordinal, "kind": kind, "runes": band,
                    **payload,
                }
    return tickets


def payloads(packet):
    if any(type(rank) is not int for body in packet for rank in body):
        raise ValueError("Framed ranks must be integers")
    frame.validate(packet)
    return [frame.unframe(body) for body in packet]


def solve(packet, tables, cutoffs):
    arithmetic = payloads(packet)
    baseline = search.unclock(arithmetic)
    bounds = {
        language: search.phase_masks(search.palette_domains(baseline, palette))
        for language, palette in gear.PALETTES.items()
    }
    census = []
    for rank, (_, delta, phases, mask) in enumerate(search.ranking(arithmetic), 1):
        for language, table in tables.items():
            if not search.permitted(mask, delta, bounds[language]):
                continue
            plain = [
                [(value - delta) % gear.MOD
                 if t % gear.PERIOD >= gear.HALF and mask & (1 << (t % gear.HALF))
                 else value for t, value in enumerate(body)]
                for body in baseline
            ]
            score = fsum(table[triple] for body in plain
                         for triple in zip(body, body[1:], body[2:])) / frame.TERMS
            census.append({
                "language": language, "key": [delta, list(phases)], "text": plain,
                "score": score, "rotation_rank": rank,
            })
    held, delta, phases = search.transfer_score(arithmetic, gear.HALF, gear.MOD, 6, gear.DOSE)
    return {
        "census": census, "offer": search.select(census, cutoffs),
        "rotation": {"delta": delta, "phases": list(phases),
                     "held": [held.numerator, held.denominator]},
        "accounted_keys": gear.SIZE, "accounted_key_palette_cells": len(gear.PALETTES) * gear.SIZE,
    }


def solve_ticket(packet, tables, cutoffs, seconds=gear.CPU_SECONDS):
    started = time.process_time()
    previous = signal.signal(signal.SIGPROF, search.expire)
    try:
        signal.setitimer(signal.ITIMER_PROF, seconds)
        if packet is None:
            row = {"status": "incomplete", "census": [], "offer": None}
        else:
            row = {"status": "complete", **solve(packet, tables, cutoffs)}
    except search.BudgetExpired:
        row = {"status": "capped", "census": [], "offer": None}
    except ValueError as exc:
        row = {"status": "invalid-frame", "census": [], "offer": None, "error": str(exc)}
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, previous)
    return {**row, "cpu_seconds": time.process_time() - started}


def run(input_path, output_path):
    challenge = gear.read(input_path)
    assert set(challenge) == {"counts", "cutoffs", "packets"}
    tables = search.models(challenge["counts"])
    started = gear.utc()
    rows = {ticket: solve_ticket(packet, tables, challenge["cutoffs"])
            for ticket, packet in challenge["packets"].items()}
    output = {"started": started, "finished": gear.utc(), "rows": rows}
    gear.write(output_path, output)
    return output
