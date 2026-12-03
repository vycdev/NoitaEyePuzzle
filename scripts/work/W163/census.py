"""Enumerate all target verse occurrences under paired fresh calibrations."""

import argparse
import hashlib
from collections import defaultdict
from dataclasses import dataclass

from common import (
    ALPHABET, BULK, HOLD, KNOWN, LENGTHS, NOTE, RESULTS, SIZE, WIDTH, Budget,
    checked_load, codes, file_pin, load, model, oracle, rng, save, slots, verified_menu,
)
from packets import context_pool, index_book
from replay import complete_deck


SEEDS = range(163100, 163228)
WIDTHS = (9, 13, 17, 25)
ARMS = ("verse", "tree")
LIMIT = 1650


@dataclass(frozen=True)
class Origin:
    entry: str
    origin: list
    index: int
    close: bool

    @property
    def opening(self):
        return self.entry + self.origin[3]


def note_pin():
    note = NOTE.read_text(encoding="utf-8")
    fixed = note.split("### Follow-up 1 — Census all verse starts under fresh paired calibrations\n", 1)[1]
    fixed = fixed.split("\n### Follow-up", 1)[0].split("\n## Results\n", 1)[0]
    return hashlib.sha256(fixed.encode()).hexdigest()


def freeze(utc):
    save(BULK / "census-freeze.json", {
        "utc": utc, "code": file_pin(__file_path()), "protocol": note_pin(),
        "primary": file_pin(RESULTS / "primary.json"), "seeds": [SEEDS.start, SEEDS.stop],
        "arm_names": ARMS, "widths": WIDTHS, "cpu_seconds": LIMIT,
    })


def __file_path():
    from pathlib import Path
    return Path(__file__)


def target_catalog(bank, outside):
    keys = sorted(bank)
    bank_origins = [Origin(entry, origin, i, False)
                    for i, entry in enumerate(keys) for origin in bank[entry]]
    close_prefixes = {entry for entry in outside if any(
        entry.startswith(peer[:13]) or sum(a != b for a, b in zip(entry, peer)) <= 2 for peer in keys
    )}
    outside_origins = [Origin(entry, origin, -1, entry in close_prefixes)
                       for entry in sorted(outside) for origin in outside[entry]]
    return bank_origins + outside_origins, len(bank_origins), sorted(close_prefixes)


def make_contexts(verse, tree_verse, choices, seed):
    draw = rng(seed, "context")
    direct = [verse[offset:offset + length] for offsets, length in zip(choices, LENGTHS)
              for offset in [draw.choice(offsets)]]
    nested, _ = model.draw_bodies(tree_verse, rng(seed, "tree"))
    assert tuple(map(len, direct)) == LENGTHS[:-1] and tuple(map(len, nested)) == LENGTHS
    return {"verse": direct, "tree": nested[:-1]}


def calibration(text, deck, planted):
    a, b, depth = planted
    rankbook = {c: (a * idx + b) % SIZE for idx, c in enumerate(ALPHABET)}
    cribs = [row[:KNOWN] for row in text]
    glyphs = [model.encrypt(row, deck, depth, rankbook)[0] for row in cribs]
    return list(map(codes, cribs)), glyphs


def calibration_frontier(cribs, glyphs, menu, budget):
    fits = []
    for i, schedule in enumerate(menu):
        if i % 64 == 0:
            budget.check()
        found = slots.scan(cribs, glyphs, schedule, SIZE, len(ALPHABET))
        assert found == oracle.scan(cribs, glyphs, schedule, SIZE), schedule
        if found[0] is None:
            fits.append((schedule, found[1]))
    return fits


def primary_trace(text, schedule):
    a, b, depth = schedule
    order = list(range(SIZE))
    trace = []
    for p in text:
        rank = (a * p + b) % SIZE
        trace.append(order[rank])
        slots.move(order, rank, depth)
    return trace


def labeled_signature(numbers, lookup):
    seen = {}
    result = []
    for i, n in enumerate(numbers):
        known = lookup[n]
        if known == -1:
            known = seen.setdefault(n, SIZE + i)
        result.append(known)
    return bytes(result)


def separate_signature(numbers, fixed):
    # Use equality of all pairs, including already named glyphs, plus the
    # exact fixed glyph at each position. This factors the test differently.
    first_positions = {}
    form = bytes(first_positions.setdefault(n, i) for i, n in enumerate(numbers))
    labels = bytes(255 if fixed[n] < 0 else fixed[n] for n in numbers)
    return form, labels


def index_schedule(sources, bank_size, tokens, schedule, bindings):
    names = [-1] * SIZE
    observed = [-1] * SIZE
    for slot, glyph, _ in bindings:
        names[slot] = observed[glyph] = glyph
    primary = {width: defaultdict(int) for width in WIDTHS}
    independent = {width: defaultdict(int) for width in WIDTHS}
    for i, source in enumerate(sources[:bank_size]):
        bit = 1 << source.index
        trace = primary_trace(tokens[i], schedule)
        literal, _ = oracle.trace(tokens[i], range(SIZE), schedule)
        main_key = labeled_signature(trace, names)
        form, labels = separate_signature(literal, names)
        for width in WIDTHS:
            primary[width][main_key[:width]] |= bit
            independent[width][(form[:width], labels[:width])] |= bit
    return observed, primary, independent


def shortlist(sources, bank_size, tokens, target_glyphs, frontier, budget):
    full = {width: [0] * len(sources) for width in WIDTHS}
    for schedule, bindings in frontier:
        budget.check()
        observed, primary, independent = index_schedule(sources, bank_size, tokens, schedule, bindings)
        for i, wire in enumerate(target_glyphs):
            sig = labeled_signature(wire, observed)
            form, labels = separate_signature(wire, observed)
            for width in WIDTHS:
                match = primary[width].get(sig[:width], 0)
                check = independent[width].get((form[:width], labels[:width]), 0)
                assert match == check, (i, width, schedule)
                full[width][i] |= match
    return full


def classify(sources, found):
    modes = {name: defaultdict(set) for name in ("bank", "deleted", "outside", "close")}
    counts = {name: defaultdict(int) for name in modes}
    for source, mask in zip(sources, found):
        if source.index >= 0:
            correct = 1 << source.index
            assert mask & correct
            inputs = [("bank", mask), ("deleted", mask ^ correct)]
        else:
            inputs = [("outside", mask)]
            if source.close:
                inputs.append(("close", mask))
        for name, candidates in inputs:
            outcome = "empty" if candidates == 0 else "nonunique" if candidates & (candidates - 1) else "unique"
            counts[name][outcome] += 1
            modes[name][outcome].add(source.entry)
    return {name: {**counts[name], "distinct": {k: len(v) for k, v in modes[name].items()}} for name in modes}


def resolved(sources, masks_17, masks_25):
    result = defaultdict(int)
    for source, a, b in zip(sources, masks_17, masks_25):
        assert b & a == b
        if source.index >= 0:
            original = 1 << source.index
            if a != original and b == original:
                result["deleted"] += 1
        elif a and not b:
            result["outside"] += 1
            if source.close:
                result["close"] += 1
    return dict(result)


def find_example(sources, masks, name):
    for i, (source, mask) in enumerate(zip(sources, masks)):
        if name == "deleted":
            if source.index < 0:
                continue
            mask ^= 1 << source.index
        elif source.index >= 0 or (name == "close" and not source.close):
            continue
        if mask and mask & (mask - 1) == 0:
            return i, mask.bit_length() - 1
    return None


def false_witness(source, candidate_origins, width, cribs, glyphs, frontier, deck, planted, verse):
    truth = verse[source.origin[2]:source.origin[2] + LENGTHS[-1]]
    actual = oracle.trace(codes(truth), deck, planted)[0]
    for candidate in candidate_origins:
        for schedule, _ in frontier:
            opening = codes(candidate.opening[:width])
            conflict, bindings = oracle.scan([*cribs, opening], [*glyphs, actual[:width]], schedule, SIZE)
            if conflict:
                continue
            physical = complete_deck(bindings)
            assert all(oracle.trace(row, physical, schedule)[0] == wire for row, wire in zip(cribs, glyphs))
            alternative = verse[candidate.origin[2]:candidate.origin[2] + LENGTHS[-1]]
            predicted = oracle.trace(codes(alternative), physical, schedule)[0]
            assert actual[:width] == predicted[:width] and source.entry != candidate.entry
            divergence = next((i + 1 for i, (x, y) in enumerate(zip(actual, predicted)) if x != y), None)
            return {"planted_prefix": source.entry, "planted_site": source.origin[:3], "planted_schedule": planted,
                    "candidate_prefix": candidate.entry, "candidate_site": candidate.origin[:3], "candidate_schedule": schedule,
                    "width": width, "shared_glyphs": actual[:width], "first_later_glyph_divergence": divergence,
                    "planted_deck": deck, "completed_candidate_deck": physical,
                    "cribs": ["".join(ALPHABET[p] for p in row) for row in cribs], "calibration_glyphs": glyphs}
    raise AssertionError("A census survivor has no literal witness")


def study_sheet(seed, menu, sources, bank_size, tokens, verse, contexts, examples, budget):
    schedule = rng(seed, "schedule").choice(menu)
    deck = list(range(SIZE))
    rng(seed, "deck").shuffle(deck)
    target_glyphs = [oracle.trace(text, deck, schedule)[0] for text in tokens]
    result = {"seed": seed, "arms": {}}
    recorded = {}
    for label, paragraphs in contexts.items():
        budget.check()
        cribs, glyphs = calibration(paragraphs, deck, schedule)
        frontier = calibration_frontier(cribs, glyphs, menu, budget)
        assert any(pick == schedule for pick, _ in frontier)
        masks = shortlist(sources, bank_size, tokens, target_glyphs, frontier, budget)
        for width in (17, 25):
            for name in ("outside", "close", "deleted"):
                witness_key = f"{label}:{width}:{name}"
                if witness_key in examples:
                    continue
                selected = find_example(sources, masks[width], name)
                if selected is None:
                    continue
                i, entry_id = selected
                origins = [origin for origin in sources[:bank_size] if origin.index == entry_id]
                witness = false_witness(sources[i], origins, width, cribs, glyphs, frontier, deck, schedule, verse)
                recorded[witness_key] = {"seed": seed, **witness}
        result["arms"][label] = {
            "schedules": len(frontier), "true_bound_slots": len(next(pairs for pick, pairs in frontier if pick == schedule)),
            "distinct_opening_cells": len({tuple(row[:d]) for row in cribs for d in range(1, KNOWN + 1)}),
            "widths": {str(width): classify(sources, masks[width]) for width in WIDTHS},
            "extra_eight_resolved": resolved(sources, masks[17], masks[25]),
        }
    return result, recorded


def study(utc):
    config = load(BULK / "census-freeze.json")
    assert config["code"] == file_pin(__file_path()) and config["protocol"] == note_pin()
    primary = checked_load(RESULTS / "primary.json", config["primary"])
    assert primary["qualification"] and not primary["unknown_packets"]
    spent = primary["scan"]["cpu_seconds"] + primary["replay"]["cpu_seconds"] + primary["score_cpu_seconds"]
    budget = Budget(limit=min(LIMIT, 2400 - spent - 2))
    bank = checked_load(BULK / "bank.json.gz", primary["freeze"]["bank"])
    outside = checked_load(BULK / "outside.json.gz", primary["freeze"]["outside"])
    sources, bank_size, close = target_catalog(bank, outside)
    tokens = [codes(source.opening) for source in sources]
    verse, locations, _ = index_book()
    choices = list(context_pool(locations, len(verse)))
    tree = model.Verse("FI30")
    tree.text = verse[:next(offset for runo, _, _, offset in locations if runo == 9) - 1]
    assert not tree.offsets
    menu = verified_menu("FI30")
    examples, records = {}, []
    for seed in SEEDS:
        try:
            budget.check()
            row, witnesses = study_sheet(seed, menu, sources, bank_size, tokens, verse,
                                         make_contexts(verse, tree, choices, seed), examples, budget)
            budget.check()
        except TimeoutError:
            break
        records.append(row)
        examples.update(witnesses)
        if len(records) % 8 == 0:
            print(f"Census audited {len(records)} paired sheets in {budget.elapsed:.1f} CPU seconds", flush=True)
    save(RESULTS / "census.json", {
        "utc": utc, "settings": config, "cpu_seconds": budget.elapsed, "wall_seconds": budget.wall,
        "menu_count": len(menu), "bank_occurrences": bank_size,
        "outside_occurrences": len(sources) - bank_size, "near_prefixes": close,
        "near_outside_occurrences": sum(source.close for source in sources),
        "unknown_seeds": list(SEEDS[len(records):]), "records": records, "examples": examples,
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "study"))
    parser.add_argument("--utc", required=True)
    args = parser.parse_args()
    {"freeze": freeze, "study": study}[args.stage](args.utc)
