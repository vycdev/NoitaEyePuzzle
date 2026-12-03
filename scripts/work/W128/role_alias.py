"""Certify a real distinction between role-specific and shared phase charts."""

from collections import Counter, defaultdict
import random
import time

from alternating import charts_and_palettes
from marker_free import constraints, generate_token, merge, planted_carriers, predict, relations, token_roles
from replay import legal_map, physical_tokens
from screen import (ENDINGS, LETTERS, RESULTS, corpus_slots, draw_recipes, form,
                    only_letters, source, utc, write)
from seams import CUTS


CHANGES = {"N-even": ("N", 0), "Ä-odd": ("Ä", 1)}
DOSES = ("0", "8", "24", "64", "24+1 N-even", "24+2 N-even", "24+1 Ä-odd", "24+2 Ä-odd")


def source_refs(verse, slots, recipes, rng):
    protected = {token.line for recipe in recipes for token in recipe[-2:]}
    withheld = {form(recipe[5], role) for recipe in recipes for role in range(4)}
    by_line = defaultdict(list)
    for token, stem, side, role in slots:
        if token.half == 0 and token.line not in protected and token.word not in withheld:
            start = len(only_letters(verse[token.line][:token.start]))
            by_line[token.line].append((token, stem, ENDINGS[side][role], start))
    calibration = [rng.choice(by_line[line]) for line in rng.sample(sorted(by_line), 64)]
    cal_lines = {record[0].line for record in calibration}
    pools = [item for line, items in by_line.items() if line not in cal_lines for item in items]
    bridge_sets = {}
    for label, (letter, phase) in CHANGES.items():
        used = set()
        picked = []
        for role in (0, 1):
            want = 2 * role + phase
            found = next((record for record in pools if record[0].line not in used
                          and any(char == letter and state == want
                                  for char, state in zip(record[1] + record[2],
                                                         token_roles(*record[1:], 0)))), None)
            if found is None:
                break
            used.add(found[0].line)
            picked.append(found)
        bridge_sets[label] = picked
    return calibration, bridge_sets


def laws(independent, palettes, rng):
    ordinary = independent[:2]
    unchanged = ordinary + tuple(dict(chart) for chart in ordinary)
    outputs = {"independent": independent, "identical": unchanged}
    for name, (letter, parity) in CHANGES.items():
        replacement = rng.choice(sorted(set(palettes[parity]) - set(ordinary[parity].values())))
        suffix = [dict(chart) for chart in ordinary]
        suffix[parity][letter] = replacement
        outputs[name] = ordinary + tuple(suffix)
    return outputs


def certificate(known, key, checks, physical):
    observed = [set(), set(), set(), set()]
    witnesses = [[], []]
    encoded = []
    for token, stem, ending, start in known:
        assert (token.rune, token.line, token.start, token.stop, stem + ending) in physical
        data = generate_token(stem, ending, start, key)
        roles = token_roles(stem, ending, start, 0)
        for index, (role, char, glyph) in enumerate(zip(roles, stem + ending, data)):
            observed[role].add((char, glyph))
            witnesses[role % 2].append((char, glyph, role, token.line, start + index))
        checks["calibration_word_replays"] += 1
        for chart in range(4):
            inverse = {glyph: char for char, glyph in key[chart].items()}
            assert all(inverse[glyph] == letter for letter, glyph, role in zip(stem + ending, data, roles)
                       if role == chart)
        encoded.append((stem, ending, start, data))
    pooled = [legal_map(observed[p] | observed[2 + p]) for p in (0, 1)]
    blocker = None
    for phase in (0, 1):
        first_by_letter = {}
        first_by_glyph = {}
        for witness in witnesses[phase]:
            char, glyph = witness[:2]
            old = first_by_letter.setdefault(char, witness)
            if old[1] != glyph:
                blocker = ("letter", phase, old, witness)
                break
            old = first_by_glyph.setdefault(glyph, witness)
            if old[0] != char:
                blocker = ("glyph", phase, old, witness)
                break
        if blocker:
            break
    assert (blocker is not None) == any(table is None for table in pooled)
    if blocker is None:
        used = [set(table.values()) for table in pooled]
        empty = sorted(set(range(82)) - used[0] - used[1])
        even = 41 - len(used[0])
        pools = [used[0] | set(empty[:even]), used[1] | set(empty[even:])]
        completion = []
        for table, pool in zip(pooled, pools):
            complete = {**table, **dict(zip(sorted(set(LETTERS) - table.keys()),
                                            sorted(pool - set(table.values()))))}
            assert len(complete) == len(set(complete.values())) == len(LETTERS)
            completion.append(complete)
        for stem, ending, start, data in encoded:
            assert generate_token(stem, ending, start, completion * 2) == data
        checks["constructed_exact_pooled_alternatives"] += 1
    return blocker, observed, encoded


def calibration_fit(observed, checks):
    images = [{glyph for _, _, start, data in observed for i, glyph in enumerate(data, start)
               if i % 2 == phase} for phase in (0, 1)]
    fits = {}
    for shift in CUTS:
        merged = merge([relations(stem, end, start, shift, data) for stem, end, start, data in observed])
        if constraints(merged, [set(), set()], images, checks):
            fits[shift] = merged, images
    assert 0 in fits
    return fits


def fourths(recipes, printed, calibration, checks):
    exact = wrong = 0
    for offset in range(64, 128, 4):
        row_one, row_two = recipes[offset][5], recipes[offset + 2][5]
        bases = row_one[0], row_two[0]
        three = [(line, start) for line, start, _, _ in printed[offset:offset + 3]]
        _, viable, forecast = predict(bases, row_one[2], three, 1, calibration, checks)
        assert viable
        _, start, spelling, truth = printed[offset + 3]
        if forecast is not None:
            attained = (forecast[0], forecast[1 + start % 2]) == (spelling, truth)
            exact += attained
            wrong += not attained
    return exact, wrong


def run():
    verse, tokens = source()
    _, checked = physical_tokens()
    checked = set(checked)
    slots = corpus_slots(tokens)
    counts = defaultdict(lambda: {dose: Counter() for dose in DOSES})
    audit = Counter()
    choices = {}
    blockers = {}
    for seed in range(1288001, 1288065):
        rng = random.Random(seed)
        recipes = draw_recipes(tokens, slots, rng)
        maps, palettes = charts_and_palettes(rng)
        references, extra = source_refs(verse, slots, recipes, rng)
        choices[seed] = {label: [record[0].line for record in items] for label, items in extra.items()}
        schedule = {str(n): references[:n] for n in (0, 8, 24, 64)}
        for name, items in extra.items():
            for n in (1, 2):
                schedule[f"24+{n} {name}"] = references[:24] + items[:n] if len(items) >= n else None
        for law, key in laws(maps, palettes, rng).items():
            printed = planted_carriers(verse, recipes, key)
            cache = {}
            for dose, calibration in schedule.items():
                stats = counts[law][dose]
                if calibration is None:
                    stats["unavailable"] += 1
                    continue
                signature = tuple(record[0].line for record in calibration)
                if signature not in cache:
                    blocked, pages, encoded = certificate(calibration, key, audit, checked)
                    fit_data = calibration_fit(encoded, audit)
                    exact, wrong = fourths(recipes, printed, fit_data, audit)
                    if law in CHANGES:
                        target, phase = CHANGES[law]
                        in_ordinary = any(letter == target for letter, _ in pages[phase])
                        in_ending = any(letter == target for letter, _ in pages[phase + 2])
                        assert bool(blocked) == (in_ordinary and in_ending)
                        audit["exact_sparse_criterion_checks"] += 1
                    cache[signature] = blocked, exact, wrong
                blocked, exact, wrong = cache[signature]
                stats["pooled_refuted"] += blocked is not None
                stats["exact fourths"] += exact
                stats["wrong fourths"] += wrong
                stats["coverage qualified"] += exact >= 12 and wrong == 0
                stats["distinct charts qualified"] += exact >= 12 and wrong == 0 and blocked is not None
                if blocked is not None:
                    blockers.setdefault(f"{law} {dose}", (seed, blocked))
    decisions = {law: [dose for dose in DOSES if counts[law][dose]["distinct charts qualified"] >= 48
                       and counts["identical"][dose]["distinct charts qualified"] == 0]
                 for law in counts if law != "identical"}
    return {"rungs": DOSES, "counts": counts, "audit": audit, "qualification": decisions,
            "physical_refuters": blockers, "acquired_witness_lines": choices}


if __name__ == "__main__":
    started = utc()
    begin = time.monotonic()
    result = run()
    result.update(followup="K", started_utc=started, finished_utc=utc(), seconds=time.monotonic() - begin)
    write(RESULTS / "role_alias.json", result)
    print(result["qualification"], result["audit"])
    for law, outcomes in result["counts"].items():
        print(law, [(label, item["distinct charts qualified"], item["coverage qualified"],
                     item["pooled_refuted"], item["unavailable"]) for label, item in outcomes.items()])
