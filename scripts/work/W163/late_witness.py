"""Recover exact physical witnesses for the completed broad-bank 25-cell aliases."""

import argparse
import hashlib
from collections import defaultdict
from pathlib import Path

from census import calibration, calibration_frontier, make_contexts, separate_signature
from common import (
    ALPHABET, BULK, HOLD, LENGTHS, NOTE, RESULTS, SIZE, WIDTH, Budget, checked_load,
    codes, file_pin, load, model, oracle, rng, save, verified_menu,
)
from menu_size import source_groups
from packets import context_pool, index_book
from replay import complete_deck


HORIZONS = (25, 32, 40, 64, 96, 113)


def note_pin():
    note = NOTE.read_text(encoding="utf-8")
    fixed = note.split("### Follow-up 5 — Replay the broad bank's remaining 25-cell aliases\n", 1)[1]
    fixed = fixed.split("\n### Follow-up", 1)[0].split("\n## Limits\n", 1)[0]
    return hashlib.sha256(fixed.encode()).hexdigest()


def freeze(utc):
    paths = ("primary.json", "census.json", "menu_size.json", "forecast_probe.json", "supplied_schedule.json")
    save(BULK / "late-freeze.json", {"utc": utc, "protocol": note_pin(), "code": file_pin(Path(__file__)),
                                   "inputs": {name: file_pin(RESULTS / name) for name in paths}})


def select(receipt):
    result = []
    for row in receipt["records"]:
        for arm, report in row["arms"].items():
            histogram = report["25"]["distinct_source25_alias_histogram"]
            covered = sum(n for count, n in histogram.items() if int(count) > 0)
            if covered:
                result.append((row["seed"], arm, covered))
    return result


def alias_pairs(tokens, owners, frontier, emitted, budget):
    matches = defaultdict(list)
    for schedule, bindings in frontier:
        slot_names = [-1] * SIZE
        glyph_names = [-1] * SIZE
        for slot, glyph, _ in bindings:
            slot_names[slot] = glyph_names[glyph] = glyph
        lookup = defaultdict(list)
        for i, source in enumerate(tokens):
            if i % 256 == 0:
                budget.check()
            ids, _ = oracle.trace(source, range(SIZE), schedule)
            lookup[separate_signature(ids, slot_names)].append(i)
        for i, wire in enumerate(emitted):
            for j in lookup.get(separate_signature(wire, glyph_names), ()):
                if owners[i] != owners[j]:
                    matches[i].append((j, schedule))
    return matches


def locate(verse, locations, tokens):
    index = {"".join(ALPHABET[p] for p in text): i for i, text in enumerate(tokens)}
    sites = defaultdict(list)
    for runo, _, line, offset in locations:
        if runo >= 9 and offset + LENGTHS[-1] <= len(verse):
            sites[index[verse[offset:offset + WIDTH + HOLD]]].append((runo, line, offset))
    return sites


def replay_alias(left, right, verse, known, wires, planted, alternate, deck):
    actual = verse[left[2]:left[2] + LENGTHS[-1]]
    guess = verse[right[2]:right[2] + LENGTHS[-1]]
    a, b = list(map(codes, (actual, guess)))
    wire, _ = oracle.trace(a, deck, planted)
    longest = None
    for horizon in HORIZONS:
        reject, bindings = oracle.scan([*known, b[:horizon]], [*wires, wire[:horizon]], alternate, SIZE)
        if reject:
            break
        complete = complete_deck(bindings)
        assert oracle.trace(b[:horizon], complete, alternate)[0] == wire[:horizon]
        assert all(oracle.trace(row, complete, alternate)[0] == glyphs for row, glyphs in zip(known, wires))
        longest = {"horizon": horizon, "alternative_deck": complete, "matching_wire": wire[:horizon]}
    assert longest is not None, (left, right, alternate)
    return {"actual": actual, "alternative": guess, "actual_site": left, "alternative_site": right,
            "first_different_letter": next(i for i, (x, y) in enumerate(zip(a, b), 1) if x != y),
            "schedule": alternate, "same_schedule": alternate == planted, **longest}


def study(utc):
    config = load(BULK / "late-freeze.json")
    assert config["code"] == file_pin(Path(__file__)) and config["protocol"] == note_pin()
    previous = {name: checked_load(RESULTS / name, pin) for name, pin in config["inputs"].items()}
    p = previous.pop("primary.json")
    used = sum(p[stage]["cpu_seconds"] for stage in ("scan", "replay")) + p["score_cpu_seconds"]
    used += sum(row["cpu_seconds"] for row in previous.values())
    budget = Budget(limit=min(45, 2400 - used - 5))
    panels = select(previous["menu_size.json"])
    verse, locations, _ = index_book()
    choices = list(context_pool(locations, len(verse)))
    tree = model.Verse("FI30")
    tree.text = verse[:next(offset for runo, _, _, offset in locations if runo == 9) - 1]
    _, tokens, owners, *_ = source_groups(verse, locations)
    sites = locate(verse, locations, tokens)
    menu = verified_menu("FI30")
    records = []
    for seed, arm, n in panels:
        try:
            budget.check()
            planted = rng(seed, "schedule").choice(menu)
            deck = list(range(SIZE))
            rng(seed, "deck").shuffle(deck)
            known, wire = calibration(make_contexts(verse, tree, choices, seed)[arm], deck, planted)
            frontier = calibration_frontier(known, wire, menu, budget)
            emitted = [oracle.trace(text, deck, planted)[0] for text in tokens]
            matches = alias_pairs(tokens, owners, frontier, emitted, budget)
            assert len(matches) == n
            by_source = []
            for i, alternatives in sorted(matches.items()):
                cases = []
                for j, candidate_schedule in alternatives:
                    for left in sites[i]:
                        for right in sites[j]:
                            budget.check()
                            cases.append(replay_alias(left, right, verse, known, wire, planted, candidate_schedule, deck))
                by_source.append({"source25": "".join(ALPHABET[p] for p in tokens[i]),
                                  "site_schedule_witnesses": len(cases),
                                  "actual_schedule_witnesses": sum(case["same_schedule"] for case in cases),
                                  "longest": max(cases, key=lambda x: x["horizon"])})
            records.append({"seed": seed, "arm": arm, "n": n, "assigned_schedules": len(frontier),
                            "plant_schedule": planted, "plant_deck": deck,
                            "calibration_text_codes": known, "calibration_wire": wire, "sources": by_source})
        except TimeoutError:
            break
    save(RESULTS / "late_witness.json", {"utc": utc, "cpu_seconds": budget.elapsed,
                                        "config": config, "records": records, "unknown_panels": panels[len(records):]})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "study"))
    parser.add_argument("--utc", required=True)
    args = parser.parse_args()
    {"freeze": freeze, "study": study}[args.stage](args.utc)
