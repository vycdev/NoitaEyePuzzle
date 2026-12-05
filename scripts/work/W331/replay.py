"""Prepare, launch once, and audit the frozen W314 Eye ticket."""

import argparse
import csv
import hashlib
import itertools
import json
import math
import random
import sys
import time
from collections import Counter
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[3]
BULK = ROOT / "generated/work_W331/scratch"
RESULTS = ROOT / "results/work/W331"
FREEZE = ROOT / "results/work/W314/freeze.json"
FREEZE_HASH = "e3a9d36752f48b25d68addf50c6a1c44658098be213080612721ff495fd5adaf"
JSON_EYES = ROOT / "data/derived/messages.json"
CSV_EYES = ROOT / "data/derived/trigrams.csv"
CHALLENGE = BULK / "challenge.json"
SOLUTION = BULK / "solution.json"
LAUNCH = BULK / "launch.json"
PREPARATION = RESULTS / "preparation.json"
TICKET = "T01"
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")


class Triangle(NamedTuple):
    row_pair: int
    direction: str
    coordinates: tuple
    digits: tuple

    @property
    def rank(self):
        left, middle, right = self.digits
        return (5 * left + middle) * 5 + right


def pin(path):
    raw = path.read_bytes()
    return {"size": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def frozen():
    assert pin(FREEZE)["sha256"] == FREEZE_HASH
    settings = json.loads(FREEZE.read_bytes())
    for path, digest in settings["pins"].items():
        assert pin(ROOT / path) == digest, path

    sys.path.insert(0, str(ROOT / "scripts/work/W314"))
    import check
    import clock

    gear, frame = clock.gear, clock.frame
    assert settings["framed_lengths"] == list(frame.LENGTHS)
    assert settings["arithmetic_lengths"] == list(frame.PAYLOAD)
    assert settings["training"] == list(gear.TRAIN)
    assert settings["indicator"] == frame.INDICATOR == 66
    assert settings["modulus"] == gear.MOD == 83
    assert settings["increments"] == list(gear.INCREMENTS)
    assert settings["baseline"] == list(gear.BASE)
    assert settings["palettes"] == {name: sorted(palette) for name, palette in gear.PALETTES.items()}
    assert settings["dose"] == gear.DOSE == 4
    assert settings["cpu_seconds_per_packet"] == gear.CPU_SECONDS == 180
    assert settings["key_menu"] == gear.SIZE == 195_160
    assert settings["key_palette_cells"] == 2 * gear.SIZE
    assert settings["score_terms"] == frame.TERMS == 1000
    assert settings["cutoffs"] == {"EN": None, "FI": None}
    return settings, clock, check


def rebuild_counts(settings, clock):
    frozen_books = clock.sampling.load_books()
    independent_books = clock.gear_audit.independent_books()
    counts = clock.sampling.train(frozen_books, clock.gear.TRAIN)
    assert frozen_books == independent_books
    assert counts == clock.gear_audit.independent_counts(independent_books)
    assert clock.gear.digest(clock.gear.dumps(counts)) == settings["counts_sha256"]
    return counts


def walk(rows):
    """Use only the rendered rows, without the stored triangle list."""
    used = set()
    assert len(rows) % 2 == 0
    assert all(type(value) is int and value in range(5) for row in rows for value in row)
    for upper in range(0, len(rows), 2):
        lower = upper + 1
        for column in range(0, max(len(rows[upper]), len(rows[lower])), 3):
            up = ((upper, column), (upper, column + 1), (lower, column))
            down = ((lower, column + 2), (lower, column + 1), (upper, column + 2))
            for name, coords in (("up", up), ("down", down)):
                present = [col < len(rows[row]) for row, col in coords]
                if any(present):
                    assert all(present) and used.isdisjoint(coords)
                    used.update(coords)
                    yield Triangle(upper // 2, name, coords, tuple(rows[row][col] for row, col in coords))
    assert len(used) == sum(map(len, rows))


def read_eyes():
    messages = json.loads(JSON_EYES.read_bytes())["messages"]
    assert set(messages) == set(NAMES)
    by_name = {name: [] for name in NAMES}
    with CSV_EYES.open(newline="", encoding="utf-8") as source:
        for row in csv.DictReader(source):
            cells = by_name[row["message"]]
            assert int(row["index"]) == len(cells)
            digits = row["digits_base5"]
            assert len(digits) == 3 and set(digits) <= set("01234")
            assert int(digits, 5) == int(row["value"])
            cells.append((int(row["row_pair"]), row["type"], digits))

    by_physical_rows, by_csv = [], []
    for engine_id, name in enumerate(NAMES):
        body = messages[name]
        assert body["engine_id"] == engine_id
        rows = body["rows"]
        assert "".join("".join(map(str, row)) + "5" for row in rows) == body["rendered_stream"]
        glyphs = [{"row": row, "col": col, "x2": 2 * col + row % 2, "orientation": value}
                  for row, line in enumerate(rows) for col, value in enumerate(line)]
        assert glyphs == body["glyphs"]
        triangles = list(walk(rows))
        assert [triangle.rank for triangle in triangles] == body["values"]
        assert len(triangles) == len(body["trigrams"]) == len(by_name[name])
        for index, (triangle, stored, csv_cell) in enumerate(zip(triangles, body["trigrams"], by_name[name])):
            assert stored == {
                "index": index, "row_pair": triangle.row_pair, "type": triangle.direction,
                "coordinates": [list(coord) for coord in triangle.coordinates],
                "digits": list(triangle.digits), "value": triangle.rank,
            }
            assert csv_cell == (triangle.row_pair, triangle.direction, "".join(map(str, triangle.digits)))
        by_physical_rows.append(triangles)
        by_csv.append([int(digits, 5) for _, _, digits in by_name[name]])
    return by_physical_rows, by_csv


def physical_cells(triangles, increments, modulus):
    for panel, body in zip(PANELS, triangles):
        bank, phase, shift = 0, 0, 0
        for raw_index, glyph in enumerate(body[2:], 2):
            yield panel, raw_index, bank, phase, glyph.rank, (glyph.rank - shift) % modulus
            shift += increments[phase]
            phase += 1
            if phase == len(increments):
                bank, phase, shift = 1 - bank, 0, 0


def csv_cells(raw_bodies, increments, modulus):
    half = len(increments)
    for panel, values in zip(PANELS, raw_bodies):
        for raw_index in range(2, len(values)):
            bank, phase = divmod((raw_index - 2) % (2 * half), half)
            rank = values[raw_index]
            yield panel, raw_index, bank, phase, rank, (rank - sum(increments[:phase])) % modulus


def literal_audit(cells, settings, triangles):
    """Directly enumerate the frozen four-subsets and common offsets."""
    modulus, half, dose = settings["modulus"], len(settings["increments"]), settings["dose"]
    arithmetic = {(bank, phase): [] for bank in range(2) for phase in range(half)}
    for _, _, bank, phase, _, baseline in cells:
        arithmetic[bank, phase].append(baseline)
    subsets = list(map(frozenset, itertools.combinations(range(half), dose)))
    assert len(subsets) * (modulus - 1) == settings["key_menu"]
    audit, keys = {}, {}
    for language, palette_ranks in settings["palettes"].items():
        palette = set(palette_ranks)
        fixed_misses = [(panel, raw, phase, rank, baseline)
                        for panel, raw, bank, phase, rank, baseline in cells
                        if bank == 0 and baseline not in palette]
        domains = [set(delta for delta in range(modulus)
                       if all((rank - delta) % modulus in palette for rank in arithmetic[1, phase]))
                   for phase in range(half)]
        required = {phase for phase, offsets in enumerate(domains) if 0 not in offsets}
        common = set(range(1, modulus))
        for phase in required:
            common.intersection_update(domains[phase])
        admitted = set()
        attempted = 0
        for delta in range(1, modulus):
            can_change = {phase for phase, offsets in enumerate(domains) if delta in offsets}
            for changed in subsets:
                attempted += 1
                if required <= changed <= can_change and not fixed_misses:
                    admitted.add((delta, tuple(sorted(changed))))
        assert attempted == settings["key_menu"]
        keys[language] = admitted
        audit[language] = {
            "enumerated": attempted,
            "legal_keys": len(admitted),
            "fixed_first_half_cells": sum(len(arithmetic[0, phase]) for phase in range(half)),
            "fixed_violations": len(fixed_misses),
            "by_body": {panel: sum(p == panel for p, *_ in fixed_misses) for panel in PANELS},
            "after_first_24_canonical": sum(raw >= 25 for _, raw, *_ in fixed_misses),
            "by_phase": dict(sorted(Counter(phase for _, _, phase, _, _ in fixed_misses).items())),
            "required_second_half_phases": sorted(required),
            "common_nonzero_offsets": sorted(common),
            "second_half_offsets_by_phase": [sorted(domain) for domain in domains],
            "witnesses": [{"panel": panel, "raw_index": raw, "phase": phase, "rank": rank,
                           "baseline_rank": baseline,
                           "digits": list(triangles[PANELS.index(panel)][raw].digits),
                           "coordinates": triangles[PANELS.index(panel)][raw].coordinates}
                          for panel, raw, phase, rank, baseline in fixed_misses],
        }
    return audit, keys


def base5(rank):
    high, rest = divmod(rank, 25)
    middle, low = divmod(rest, 5)
    return high, middle, low


def check_physical_forward(plaintext, key, triangles, settings):
    delta, changed = key
    increments, modulus = settings["increments"], settings["modulus"]
    half = len(increments)
    checked = 0
    assert len(plaintext) == len(triangles) == len(PANELS)
    for text, raw in zip(plaintext, triangles):
        assert raw[1].digits == base5(settings["indicator"])
        assert len(text) + 2 == len(raw)
        checked += 1
        for t, (plain, glyph) in enumerate(zip(text, raw[2:])):
            bank, phase = divmod(t % (2 * half), half)
            extra = delta if bank and phase in changed else 0
            predicted = (plain + sum(increments[:phase]) + extra) % modulus
            assert base5(predicted) == glyph.digits
            checked += 1
    return checked


def two_routes(triangles, raw, settings):
    increments, modulus = settings["increments"], settings["modulus"]
    visited = list(physical_cells(triangles, increments, modulus))
    via_csv = list(csv_cells(raw, increments, modulus))
    assert visited == via_csv
    assert len(visited) == sum(settings["arithmetic_lengths"])
    return literal_audit(via_csv, settings, triangles)


def synthetic_rows(raw):
    upper, lower = [], []
    for index in range(0, len(raw), 2):
        a, b, c = base5(raw[index])
        upper.extend((a, b))
        lower.append(c)
        if index + 1 < len(raw):
            x, y, z = base5(raw[index + 1])
            upper.append(z)
            lower.extend((y, x))
    return [upper, lower]


def fixture(name, language, shifts, settings):
    plain, raw = [], []
    increments = settings["increments"]
    palette = settings["palettes"][language]
    for ordinal, (panel, length) in enumerate(zip(PANELS, settings["arithmetic_lengths"])):
        rng = random.Random(f"W331|{name}|{panel}")
        offset = [sum(increments[:t % 17]) + (shifts.get(t % 17, 0) if t % 34 >= 17 else 0)
                  for t in range(length)]
        fixed = {t: 29 * ordinal for t in range(17, 34)} if ordinal in (0, 1) else {}
        if ordinal == 2:
            fixed[17] = 21
        if ordinal == 3 and language == "FI":
            fixed[0] = 27
        ranks, text = [124 - ordinal, 66], []
        for t, shift in enumerate(offset):
            excluded = {ranks[-1]}
            if t + 1 in fixed:
                excluded.add((fixed[t + 1] + offset[t + 1]) % 83)
            options = [rank for rank in ([fixed[t]] if t in fixed else palette)
                       if (rank + shift) % 83 not in excluded]
            assert options
            selected = rng.choice(options)
            text.append(selected)
            ranks.append((selected + shift) % 83)
        plain.append(text)
        raw.append(ranks)
    assert raw[2][19] == 66
    return plain, raw


def controls(settings, clock, check):
    key = (45, (0, 4, 8, 16))
    unchanged = dict.fromkeys(key[1], key[0])
    cases = (
        ("english", "EN", unchanged),
        ("finnish-only", "FI", unchanged),
        ("first-half", "EN", unchanged),
        ("five-phases", "EN", {**unchanged, 1: key[0]}),
        ("different-offsets", "EN", {**unchanged, 16: 54}),
    )
    rows = {}
    for name, language, shifts in cases:
        plain, raw = fixture(name, language, shifts, settings)
        if name == "first-half":
            # Pick the first legal replacement that introduces just the nominated violation.
            for t in range(34, 51):
                rank = (30 + sum(settings["increments"][:t % 17])) % 83
                if rank not in (raw[0][t + 1], raw[0][t + 3]):
                    raw[0][t + 2] = rank
                    break
            else:
                raise AssertionError("No valid one-cell control mutation")
        packet = [values[1:] for values in raw]
        check.verify_frame(packet)
        triangles = [list(walk(synthetic_rows(values))) for values in raw]
        assert [[triangle.rank for triangle in body] for body in triangles] == raw
        stats, observed = two_routes(triangles, raw, settings)
        bins = clock.gear_audit.grouped([body[1:] for body in packet])
        expected = {lang: clock.gear_audit.independent_census(bins, palette)
                    for lang, palette in clock.gear.PALETTES.items()}
        assert observed == expected
        verified = None
        if name in ("english", "finnish-only"):
            assert observed == {"EN": {key} if name == "english" else set(), "FI": {key}}
            assert check.replay(plain, key) == packet
            verified = check_physical_forward(plain, key, triangles, settings)
        else:
            assert observed == {"EN": set(), "FI": set()}
            for stat in stats.values():
                assert stat["fixed_violations"] == (1 if name == "first-half" else 0)
                assert stat["after_first_24_canonical"] == stat["fixed_violations"]
                assert len(stat["required_second_half_phases"]) == (5 if name == "five-phases" else 4)
                assert stat["common_nonzero_offsets"] == ([] if name == "different-offsets" else [45])
        rows[name] = {"physical_forward_cells": verified,
                      "interior_indicators": sum(body[2:].count(66) for body in raw),
                      "palettes": stats}
    return rows


def prepare(settings, clock, check):
    started, cpu_started = clock.gear.utc(), time.process_time()
    counts = rebuild_counts(settings, clock)
    control_receipt = controls(settings, clock, check)
    eye_opened = clock.gear.utc()
    triangles, raw = read_eyes()
    packet = [body[1:] for body in raw]
    check.verify_frame(packet)
    assert [len(body[2:]) for body in raw] == settings["arithmetic_lengths"]
    BULK.mkdir(parents=True, exist_ok=True)
    RESULTS.mkdir(parents=True, exist_ok=True)
    clock.gear.write(CHALLENGE, {"counts": counts, "cutoffs": settings["cutoffs"],
                                "packets": {TICKET: packet}})
    receipt = {
        "started_utc": started, "eye_files_opened_utc": eye_opened, "finished_utc": clock.gear.utc(),
        "cpu_seconds": time.process_time() - cpu_started, "python": sys.version.split()[0],
        "freeze": pin(FREEZE), "pin_count": len(settings["pins"]),
        "counts_sha256": settings["counts_sha256"], "challenge": pin(CHALLENGE),
        "eyes": {path.name: pin(path) for path in (JSON_EYES, CSV_EYES)},
        "raw_lengths": list(map(len, raw)), "physical_digit_count": 3 * sum(map(len, triangles)),
        "raw_index_zero": [body[0] for body in raw], "external_indicators": [body[1] for body in raw],
        "arithmetic_66_by_body": {panel: body[2:].count(66) for panel, body in zip(PANELS, raw)},
        "controls": control_receipt,
    }
    clock.gear.write(PREPARATION, receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key != "controls"}, indent=2))


def launch(clock):
    preparation = clock.gear.read(PREPARATION)
    assert preparation["challenge"] == pin(CHALLENGE)
    assert not SOLUTION.exists()
    clock.gear.write(LAUNCH, {"launched_utc": clock.gear.utc(), "challenge": pin(CHALLENGE),
                             "solver": pin(ROOT / "scripts/work/W314/clock.py")})
    output = clock.run(CHALLENGE, SOLUTION)
    row = output["rows"][TICKET]
    print(json.dumps({"status": row["status"], "candidates": len(row["census"]),
                      "has_offer": row["offer"] is not None, "cpu_seconds": row["cpu_seconds"]}))


def audit(settings, clock, check):
    started = time.process_time()
    assert clock.gear.read(LAUNCH)["challenge"] == pin(CHALLENGE)
    challenge = clock.gear.read(CHALLENGE)
    assert challenge["cutoffs"] == settings["cutoffs"]
    assert list(challenge["packets"]) == [TICKET]
    assert challenge["counts"] == rebuild_counts(settings, clock)
    assert clock.gear.read(PREPARATION)["eyes"] == {path.name: pin(path) for path in (JSON_EYES, CSV_EYES)}
    triangles, raw = read_eyes()
    packet = challenge["packets"][TICKET]
    assert packet == [body[1:] for body in raw]
    output = clock.gear.read(SOLUTION)
    assert list(output["rows"]) == [TICKET]
    row = output["rows"][TICKET]
    independent, clock_check, forward = None, None, None
    if row["status"] == "complete":
        independence, keys = two_routes(triangles, raw, settings)
        assert sum(part["enumerated"] for part in independence.values()) == settings["key_palette_cells"]
        observed = {lang: {(c["key"][0], tuple(c["key"][1])) for c in row["census"] if c["language"] == lang}
                    for lang in settings["palettes"]}
        assert observed == keys
        independent = independence
        clock_check = check.verify_census(packet, row, clock.gear_audit.independent_scores(challenge["counts"]),
                                         settings["cutoffs"])
        if row["offer"] is not None:
            offer = row["offer"]
            assert check.replay(offer["text"], offer["key"]) == packet
            forward = check_physical_forward(offer["text"], offer["key"], triangles, settings)
            for panel, body in zip(PANELS, offer["text"]):
                print(f"{panel} [{len(body)}] {clock.gear.text(body)}")
    diagnostics = {key: value for key, value in row.items() if key not in ("census", "offer")}
    receipt = {
        "audited_utc": clock.gear.utc(), "started_utc": output["started"], "finished_utc": output["finished"],
        "audit_cpu_seconds": time.process_time() - started, "runner": clock.gear.read(LAUNCH),
        "output": pin(SOLUTION), "census_size": len(row["census"]), "has_offer": row["offer"] is not None,
        "diagnostics": diagnostics, "w314_checker": clock_check, "palettes": independent,
        "selected_forward_cells": forward,
    }
    clock.gear.write(RESULTS / "eye_audit.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key != "palettes"}, indent=2))


def main():
    if not __debug__:
        raise RuntimeError("Run without Python optimization so replay checks remain active")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "launch", "audit"))
    args = parser.parse_args()
    settings, clock, check = frozen()
    if args.stage == "prepare":
        prepare(settings, clock, check)
    elif args.stage == "launch":
        launch(clock)
    else:
        audit(settings, clock, check)


if __name__ == "__main__":
    main()
