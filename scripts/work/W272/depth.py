#!/usr/bin/env python3
"""Count verified same-schedule false singletons by single-edit depth."""

import ctypes
import hashlib
import itertools
import resource
import signal
import sys
import time
from collections import Counter
from functools import lru_cache

from fixtures import ALPHABET, BANK, BULK, LENGTHS, NOTE, READERS, RESULT, ROOT, SIZE, WIDTH, check_origin, menu, model, partition, reencrypt, stream
from engine import flatten
from population import bits, terminal_masks
from profiles import bank_profiles, encode_frozen_bank, match, translated_deck
from run import file_pin, load, save
import oracle

BEGIN = 20
CAP = 600
TOYS = range(272950, 272974)
STRIDE = 97


@lru_cache(maxsize=16384)
def count_bits(mask):
    return bin(mask).count("1")


@lru_cache(maxsize=1)
def native():
    routine = ctypes.CDLL(str(BULK / "depth.so")).alias_depth
    u32 = ctypes.POINTER(ctypes.c_uint32)
    routine.argtypes = [ctypes.c_char_p] * 2 + [u32] * 2 + [ctypes.c_int] * 7
    routine.restype = None
    return routine


def scan(text, settings, allowed, size, readers, begin, literal=False):
    width = len(text[0])
    assert len(allowed) == len(text) * (width - begin)
    choices = (ctypes.c_uint32 * len(allowed))(*allowed)
    out = (ctypes.c_uint32 * (len(settings) * len(choices)))()
    native()(flatten(text), flatten(settings), choices, out, size, readers, len(text), width, begin, len(settings), literal)
    return out


def changed(text, panel, cell, replacement):
    row = text[panel]
    return text[:panel] + (row[:cell] + (replacement,) + row[cell + 1:],) + text[panel + 1:]


def qualify():
    size, readers, panels, width = 5, 3, 3, 4
    keys, settings = list(itertools.permutations(range(size))), oracle.menu(size, readers)
    counts = Counter()
    for seed in TOYS:
        rng = stream(seed, "one-edit-depth-toy")
        text = tuple(tuple(rng.randrange(readers) for _ in range(width)) for _ in range(panels))
        choices = [(1 << readers) - 1 - (1 << p) for p in flatten(text)]
        predicted = scan(text, settings, choices, size, readers, 0)
        assert bytes(predicted) == bytes(scan(text, settings, choices, size, readers, 0, literal=True))
        for i, setting in enumerate(settings):
            target = [oracle.trace(row, range(size), setting)[0] for row in text]
            for slot, mask in enumerate(choices):
                panel, cell = divmod(slot, width)
                for replacement in bits(mask):
                    variant = changed(text, panel, cell, replacement)
                    matches = sum(all(oracle.trace(row, key, setting)[0] == glyphs
                                      for row, glyphs in zip(variant, target)) for key in keys)
                    observed = bool(predicted[i * len(choices) + slot] & (1 << replacement))
                    assert observed == bool(matches), (seed, setting, panel, cell, replacement)
                    counts["complete_key_comparisons"] += len(keys)
                    counts["decisions"] += 1
                    counts["positive"] += observed
                    counts["preterminal_positives"] += observed and cell < width - 1
        counts["packets"] += 1
    return counts


def source_choices(opening, bank):
    _, _, late, _ = partition()
    library = []
    for panel, row in enumerate(opening):
        for cell in range(BEGIN, WIDTH):
            options = {}
            if model.FORKS[panel] <= BEGIN:
                matches, width = late.matches(row[:cell], LENGTHS[panel] - cell, False, (row[cell],))
                for paragraph, offset in matches:
                    chunk = late.chunks[paragraph]
                    letter = chunk[offset]
                    if chunk[offset + 1:offset + WIDTH - cell] != row[cell + 1:]:
                        continue
                    edited = row[:cell] + letter + row[cell + 1:]
                    if opening[:panel] + (edited,) + opening[panel + 1:] not in bank:
                        options.setdefault(ALPHABET.index(letter), (paragraph + late.first, offset, width))
            library.append(options)
    return library


def audit_tree(member, openings, encoded, frozen, index, bins, terminal_expected):
    settings, tree = menu(), encoded[member]
    library = source_choices(openings[member], frozen)
    choices = [sum(1 << p for p in options) for options in library]
    depth = WIDTH - BEGIN
    cases = len(choices)
    decisions = scan(tree, settings, choices, SIZE, READERS, BEGIN)
    terminal = terminal_masks(tree, settings, choices[depth - 1::depth], SIZE, READERS)
    assert decisions[depth - 1::depth] == list(terminal)
    checks = Counter(terminal_route_decisions=sum(map(count_bits, choices[depth - 1::depth])) * len(settings))
    if member % 4 == 0:
        literal = scan(tree, settings[::STRIDE], choices, SIZE, READERS, BEGIN, literal=True)
        for i, j in enumerate(range(0, len(settings), STRIDE)):
            assert literal[i * cases:(i + 1) * cases] == decisions[j * cases:(j + 1) * cases]
        checks["literal_decisions"] = len(settings[::STRIDE]) * sum(map(count_bits, choices))
    counts = [Counter(variants=sum(map(count_bits, choices[k::depth]))) for k in range(depth)]
    witnesses, examples = {}, {}
    for i, hits in enumerate(match(tree, index, settings, SIZE, READERS)):
        assert member * len(settings) + i in hits
        singleton = all(value // len(settings) == member for value in hits)
        masks = decisions[i * cases:(i + 1) * cases]
        for k, counter in enumerate(counts):
            at_depth = masks[k::depth]
            total = sum(map(count_bits, at_depth))
            counter["planting_schedules"] += 1
            counter["with_same_schedule_alias"] += bool(total)
            counter["with_certified_false_singleton"] += singleton and bool(total)
            counter["same_schedule_variant_pairs"] += total
            counter["certified_false_singleton_pairs"] += total if singleton else 0
            for panel, mask in enumerate(at_depth):
                for p in bits(mask):
                    key = (k, panel, p)
                    if key not in witnesses or (singleton and not witnesses[key][1]):
                        witnesses[key] = i, singleton
    for (k, panel, p), (i, singleton) in witnesses.items():
        cell = BEGIN + k
        original = openings[member][panel]
        segment = check_origin(original[:cell], LENGTHS[panel] - cell, library[panel * depth + k][p],
                               bins[2]["first"], bins[-1]["last"], (original[cell],))
        assert segment[:WIDTH - cell] == ALPHABET[p] + original[cell + 1:]
        setting = settings[i]
        original_wire = [reencrypt(row, list(range(SIZE)), setting) for row in tree]
        rival = changed(tree, panel, cell, p)
        key = translated_deck(rival, original_wire, setting, SIZE)
        checks["physical_keys"] += 1
        checks["physical_emission_cells"] += len(tree) * WIDTH
        if singleton and str(cell + 1) not in examples:
            examples[str(cell + 1)] = {"schedule_index": i, "schedule": setting, "body": model.NAMES[panel],
                                       "from": original[cell], "to": ALPHABET[p], "replacement_deck": key}
    if terminal_expected is not None:
        for key in ("planting_schedules", "with_same_schedule_alias", "with_certified_false_singleton",
                    "same_schedule_variant_pairs", "certified_false_singleton_pairs"):
            assert counts[-1][key] == terminal_expected["counts"][key], (member, key)
        assert counts[-1]["variants"] == terminal_expected["counts"]["distinct_variants"]
    for counter in counts:
        counter["variant_schedule_pairs"] = counter["variants"] * len(settings)
    return {"bank_index": member, "by_cell": dict(zip(range(BEGIN + 1, WIDTH + 1), counts)),
            "checks": checks, "examples": examples}


class CpuCap(Exception):
    pass


def capped(signum, frame):
    raise CpuCap()


def main():
    start = time.process_time()
    fixed = NOTE.read_text().split("### Follow-up 4", 1)[1].split("<!-- End of Follow-up 4 protocol. -->", 1)[0]
    reference = RESULT / "population.json"
    terminal = {row["bank_index"]: row for row in load(reference)["terminal"]}
    save(RESULT / "depth_protocol.json", {"files": {name: file_pin(ROOT / name) for name in (
        "scripts/work/W272/depth.py", "scripts/work/W272/depth.c", "scripts/work/W272/population.py",
        "scripts/work/W272/profiles.py", "scripts/work/W272/fixtures.py")},
        "follow_up_sha256": hashlib.sha256(fixed.encode()).hexdigest(), "population": file_pin(reference),
        "native": file_pin(BULK / "depth.so"), "bank": file_pin(BANK), "begin": BEGIN, "cpu_cap": CAP, "toy_seeds": list(TOYS)})
    bank = load(BANK)
    encoded = encode_frozen_bank(bank)
    openings = [tuple(row["opening"]) for row in bank["entries"]]
    frozen = set(openings)
    rows, toys, stopped = [], {}, False
    signal.signal(signal.SIGPROF, capped)
    signal.setitimer(signal.ITIMER_PROF, CAP - time.process_time())
    resource.setrlimit(resource.RLIMIT_CPU, (CAP, CAP + 1))
    try:
        toys = qualify()
        index = bank_profiles(encoded, menu(), SIZE, READERS)
        for member in range(len(openings)):
            rows.append(audit_tree(member, openings, encoded, frozen, index, bank["bins"], terminal.get(member)))
            print("ONE_EDIT_DEPTH", member, flush=True)
    except CpuCap:
        stopped = True
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    save(RESULT / "depth.json", {"capped": stopped, "trees": rows, "toys": toys, "cpu_seconds": time.process_time() - start})
    return 124 if stopped else 0


if __name__ == "__main__":
    sys.exit(main())
