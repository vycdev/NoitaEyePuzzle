"""Reproduce the sealed minimax choices and check glyph-renaming symmetry."""

import argparse
import hashlib
import random
from pathlib import Path

from anchor_selection import selection
from common import KNOWN, SIZE, Budget, checked_load, file_pin, load, oracle, save, verified_menu
from physical import literal_map
from study import BULK, NOTE, RESULTS, pins


def possible_choices(fits, slots):
    free = [(forward, set(range(SIZE)) - set(forward.values())) for forward in fits.values()]
    choices = {}
    for slot in slots:
        counts = [sum((glyph == row[slot]) if slot in row else (glyph in unused) for row, unused in free)
                  for glyph in range(SIZE)]
        if sum(n > 0 for n in counts) != 1:
            choices[slot] = (max(counts), sum(n ** 2 for n in counts))
    return choices


def independent(evidence, fits):
    source = {}
    first = {}
    for body, cell, slot, glyph in evidence:
        assert source.setdefault(slot, glyph) == glyph
        first[slot] = min(first.get(slot, (body, cell)), (body, cell))
    result = []
    for turn in range(min(4, len(source))):
        counts = possible_choices(fits, source)
        if counts:
            slot = min(counts, key=lambda x: (*counts[x], first[x]))
        else:
            slot = min(source, key=first.__getitem__)
        glyph = source.pop(slot)
        result.append([slot, glyph])
        retained = {}
        for schedule, earlier in fits.items():
            trial = literal_map((*earlier, slot), (*earlier.values(), glyph))
            if trial is not None:
                retained[schedule] = trial
        assert retained
        fits = retained
    return result


def prior_packets():
    exported = load(BULK / "selectors-export.json")
    evidence = checked_load(BULK / "selectors-export-rows.json.gz", exported["rows"])
    scheduled = load(BULK / "selectors-solve.json")
    scored = checked_load(BULK / "selectors-solve-rows.json.gz", scheduled["rows"])
    for name, row in evidence.items():
        if name in scored:
            yield name, row["observed"], {idx: dict(v) for idx, v in row["fits"]}, scored[name]["choices"]["minimax4"]


def holdout_packets():
    prep = load(BULK / "holdout-prepare.json")
    packets = checked_load(BULK / "holdout-prepare-rows.json.gz", prep["rows"])
    answers = checked_load(BULK / "holdout-reveal.json.gz", prep["reveal"])
    menu = verified_menu("FI30")
    for packet, answer in zip(packets, answers):
        assert packet["id"] == answer["id"]
        evidence = []
        forced = dict(answer["selection"]["fixed"])
        schedule = menu[answer["planted"]]
        for body, text in enumerate(answer["body_codes"][:-1]):
            ids = oracle.trace(text[:48], range(SIZE), schedule)[0]
            for cell, slot in enumerate(ids[KNOWN:], KNOWN):
                if slot not in forced:
                    evidence.append([body, cell, slot, answer["glyphs"][body][cell]])
        yield packet["id"], evidence, {idx: dict(v) for idx, v in packet["fits"]}, packet["minimax"]


def run(utc):
    budget = Budget(limit=81)
    packets = [*prior_packets(), *holdout_packets()]
    rng = random.Random("W205:selector-audit:rename")
    rename_packets = set(rng.sample([row[0] for row in packets], min(64, len(packets))))
    counts = {"checked": 0, "choices": 0, "renamed": 0}
    for name, evidence, fits, result in packets:
        try:
            budget.check()
        except TimeoutError:
            break
        verify = independent(evidence, fits)
        assert verify == result, name
        counts["checked"] += 1
        counts["choices"] += len(verify)
        if name in rename_packets:
            perm = list(range(SIZE))
            rng.shuffle(perm)
            renamed = [[b, c, slot, perm[glyph]] for b, c, slot, glyph in evidence]
            renamed_fits = {idx: {slot: perm[glyph] for slot, glyph in row.items()} for idx, row in fits.items()}
            assert selection(renamed_fits, renamed)["minimax4"] == [[slot, perm[glyph]] for slot, glyph in result]
            counts["renamed"] += 1
    fixed = NOTE.read_text().split("### Follow-up 12", 1)[1].split("\n### Follow-up 11", 1)[0]
    save(RESULTS / "selector_audit.json", {
        "utc": utc, "protocol": hashlib.sha256(fixed.encode()).hexdigest(),
        "program": file_pin(Path(__file__)), "shared": pins(), "enumerated": len(packets),
        "counts": counts, "unknown": len(packets) - counts["checked"], "cpu_seconds": budget.elapsed,
    })
    print(counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True)
    run(parser.parse_args().utc)
