#!/usr/bin/env python3
"""Census the fixed bank and sample certified one-letter outside-bank aliases."""

import ctypes
import hashlib
import itertools
import math
import resource
import signal
import sys
import time
from collections import Counter, defaultdict
from functools import lru_cache

from fixtures import (
    ALPHABET, ARMS, BANK, BULK, LENGTHS, NOTE, READERS, RESULT, ROOT, SEEDS, SIZE, WIDTH,
    independent_paragraphs, menu, model, partition, reencrypt, source, stream, verify_origins,
)
from engine import encode, flatten
from profiles import analyze, bank_profiles, encode_frozen_bank, match, translated_deck, wire_profile
from run import file_pin, load, save
import oracle

POPS = range(272200, 272296)
NEARS = range(272310, 272334)
TOYS = range(272900, 272924)
WORK = BULK / "population"
CAP = 600.0


@lru_cache(maxsize=1)
def terminal():
    native = ctypes.CDLL(str(BULK / "terminal.so")).terminal_aliases
    pointers = [ctypes.POINTER(ctypes.c_uint32)] * 2
    native.argtypes = [ctypes.c_char_p] * 2 + pointers + [ctypes.c_int] * 6
    native.restype = None
    return native


def terminal_masks(text, settings, allowed, size, readers):
    panels, width = len(text), len(text[0])
    choices = (ctypes.c_uint32 * panels)(*allowed)
    results = [(ctypes.c_uint32 * (len(settings) * panels))() for _ in range(2)]
    for route, output in enumerate(results):
        terminal()(flatten(text), flatten(settings), choices, output, size, readers, panels, width, len(settings), route)
    assert bytes(results[0]) == bytes(results[1])
    return results[0]


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def toy_cases():
    size, readers, panels, width = 5, 3, 3, 4
    settings = oracle.menu(size, readers)
    keys = list(itertools.permutations(range(size)))
    counts = Counter()
    for seed in TOYS:
        rng = stream(seed, "terminal-toy")
        text = [tuple(rng.randrange(readers) for _ in range(width)) for _ in range(panels)]
        allowed = [(1 << readers) - 1 - (1 << row[-1]) for row in text]
        results = terminal_masks(text, settings, allowed, size, readers)
        for i, setting in enumerate(settings):
            target = [oracle.trace(row, range(size), setting)[0] for row in text]
            for panel, p in itertools.product(range(panels), range(readers)):
                if p == text[panel][-1]:
                    continue
                rival = text.copy()
                rival[panel] = rival[panel][:-1] + (p,)
                hits = []
                for key in keys:
                    if all(oracle.trace(row, key, setting)[0] == observed for row, observed in zip(rival, target)):
                        hits.append(key)
                    counts["complete_key_trials"] += 1
                pred = results[i * panels + panel] & (1 << p)
                assert bool(pred) == bool(hits)
                counts["comparisons"] += 1
                counts["positive"] += bool(hits)
        counts["packets"] += 1
    return counts


def terminal_library(opening, bank):
    _, _, late, _ = partition()
    by_panel = []
    for panel, (row, fork) in enumerate(zip(opening, model.FORKS)):
        groups = defaultdict(list)
        if fork < WIDTH - 1:
            length = LENGTHS[panel] - WIDTH + 1
            choices, width = late.matches(row[:-1], length, False, (row[-1],))
            for local, offset in choices:
                letter = late.chunks[local][offset]
                variant = opening[:panel] + (row[:-1] + letter,) + opening[panel + 1:]
                if variant not in bank:
                    groups[ALPHABET.index(letter)].append((local + late.first, offset, width))
        by_panel.append(groups)
    return by_panel


def near_sweep(bank, openings, encoded, member, indexes, seed):
    settings = menu()
    opening = openings[member]
    library = terminal_library(opening, bank)
    allowed = [sum(1 << p for p in letters) for letters in library]
    masks = terminal_masks(encoded[member], settings, allowed, SIZE, READERS)
    count, certificates = Counter(), []
    for index, hits in enumerate(match(encoded[member], indexes, settings, SIZE, READERS)):
        alone = all(candidate // len(settings) == member for candidate in hits)
        assert member * len(settings) + index in hits
        count["planting_schedules"] += 1
        alleles = masks[index * len(opening):(index + 1) * len(opening)]
        count["with_same_schedule_alias"] += any(alleles)
        count["with_certified_false_singleton"] += alone and any(alleles)
        for panel, variants in enumerate(alleles):
            for p in bits(variants):
                count["same_schedule_variant_pairs"] += 1
                if alone:
                    count["certified_false_singleton_pairs"] += 1
                    if seed is not None:
                        certificates.append((index, panel, p))
    count["distinct_variants"] = sum(map(len, library))
    count["variant_schedule_pairs"] = count["distinct_variants"] * len(settings)
    if seed is not None and certificates:
        index, panel, p = stream(seed, "near-certificate").choice(certificates)
        origin = stream(seed, "near-suffix").choice(library[panel][p])
        save(WORK / f"near-{seed}.private.json", {
            "seed": seed, "bank_index": member, "schedule_index": index, "panel": panel,
            "letter": ALPHABET[p], "origin": origin, "eligible_tuples": len(certificates),
        })
    return {"bank_index": member, "probe_seed": seed, "counts": count,
            "source_letters_by_body": {model.NAMES[panel]: sorted(ALPHABET[p] for p in letters)
                                       for panel, letters in enumerate(library) if letters}}


def primary_audit(indexes, bank):
    output = []
    for seed in SEEDS:
        ticket = BULK / f"ticket-{seed}"
        prefix = load(ticket / "prefix.json.gz")
        fitted = load(ticket / "fit.sealed.json.gz") if (ticket / "fit.sealed.json.gz").exists() else None
        answers = load(ticket / "answers.private.json.gz")
        for arm in ARMS:
            if arm not in prefix["wires"]:
                continue
            observed = prefix["wires"][arm]
            found = indexes[0].get(wire_profile(observed), ())
            assert found == indexes[1].get(wire_profile(observed, previous=True), ())
            pairs = [divmod(value, len(menu())) for value in found]
            if fitted is not None:
                expected = [(i, s) for i, schedules in enumerate(fitted["fits"][arm]["shared"]) for s in schedules]
                assert pairs == expected
            for member, setting in pairs:
                translated_deck(bank[member], observed, menu()[setting], SIZE)
            truth_id = answers["present" if arm == "clone" else arm]["index"]
            members = sorted({member for member, _ in pairs})
            output.append({"seed": seed, "arm": arm, "training_seal_compared": fitted is not None,
                           "members": members, "settings": len(pairs), "truth_index": truth_id,
                           "sole_true": truth_id is not None and members == [truth_id],
                           "wrong_singleton": len(members) == 1 and members[0] != truth_id})
    return output


def late_opening(seed, existing):
    _, _, late, bins = partition()
    rng = stream(seed, "population-source")
    for attempt in range(1, 129):
        try:
            body, origins = source.tree(late, rng, LENGTHS)
        except ValueError:
            continue
        clipped = tuple(row[:WIDTH] for row in body)
        if clipped in existing:
            continue
        assert list(body) == verify_origins(independent_paragraphs(), model.TREE, LENGTHS, origins,
                                            bins[2]["first"], bins[-1]["last"])
        return clipped, attempt
    return None, 128


class CpuCap(Exception):
    pass


def alarm(signum, frame):
    raise CpuCap()


def main():
    WORK.mkdir(exist_ok=True)
    started = time.process_time()
    fixed = NOTE.read_text().split("### Follow-up 2", 1)[1].split("\n## Results\n", 1)[0]
    save(RESULT / "population_protocol.json", {
        "files": {path: file_pin(ROOT / path) for path in (
            "scripts/work/W272/population.py", "scripts/work/W272/profiles.py", "scripts/work/W272/terminal.c",
            "scripts/work/W272/fixtures.py", "scripts/work/W256/profiles.c",
        )},
        "native": {name: file_pin(BULK / name) for name in ("terminal.so", "profiles.so")},
        "follow_up_sha256": hashlib.sha256(fixed.encode()).hexdigest(), "bank": file_pin(BANK),
        "near_seeds": list(NEARS), "population_seeds": list(POPS), "toy_seeds": list(TOYS), "cpu_cap": CAP,
    })
    record = load(BANK)
    bank = encode_frozen_bank(record)
    openings = [tuple(row["opening"]) for row in record["entries"]]
    original = set(openings)
    near_indices = stream(272300, "near-indices").sample(range(len(bank)), len(NEARS))
    assignment = dict(zip(near_indices, NEARS))
    rows = {"bank": [], "fresh_absent": [], "terminal": [], "primary_training": []}
    signal.signal(signal.SIGPROF, alarm)
    signal.setitimer(signal.ITIMER_PROF, CAP - time.process_time())
    resource.setrlimit(resource.RLIMIT_CPU, (math.ceil(CAP), math.ceil(CAP) + 1))
    capped = False
    try:
        rows["toys"] = toy_cases()
        index = bank_profiles(bank, menu(), SIZE, READERS)
        rows["index_patterns"] = [len(route) for route in index]
        assert rows["index_patterns"][0] == rows["index_patterns"][1]
        rows["primary_training"] = primary_audit(index, bank)
        for member, text in enumerate(bank):
            row = analyze(text, member, index, bank)
            rows["bank"].append({"index": member, **row})
            rows["terminal"].append(near_sweep(original, openings, bank, member, index, assignment.get(member)))
            print("bank schedule population", member, flush=True)
        for seed in POPS:
            clipped, attempts = late_opening(seed, original)
            row = {"seed": seed, "attempts": attempts, "available": clipped is not None}
            if clipped is not None:
                row.update(analyze(encode(clipped, ALPHABET), None, index, bank))
            rows["fresh_absent"].append(row)
            if seed % 16 == 15:
                print("late source population", seed, flush=True)
    except CpuCap:
        capped = True
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    rows.update(capped=capped, cpu_seconds=time.process_time() - started, near_indices=near_indices)
    save(RESULT / "population.json", rows)
    print("Schedule population", len(rows["bank"]), len(rows["fresh_absent"]), "capped", capped, flush=True)
    return 124 if capped else 0


if __name__ == "__main__":
    sys.exit(main())
