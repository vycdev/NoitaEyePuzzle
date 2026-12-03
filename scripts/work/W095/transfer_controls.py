#!/usr/bin/env python3
"""Exercise the fixed W095 menu where locally valid cribs can or cannot transfer."""

from collections import Counter
import json
from time import perf_counter
import random

from screen import (
    ARMS, BODY_NAMES, OUT, STARTS, Unit, Window, compare_pairs, forms, load_sources, local,
    screen, transfer, utc,
)

N_SHUFFLES = 199
MAX_PROPOSALS = 50_000
BACKGROUND_SEED = 202612039501
NULL_SEED = 202612039599


def doubles(text):
    return tuple(i for i, (left, right) in enumerate(zip(text, text[1:])) if left == right)


def layout(text):
    return doubles(text), doubles(text.replace(" ", ""))


def fixed_positions(text):
    slots = [i for i, char in enumerate(text) if char != " "]
    doubled_spaced, doubled_joined = layout(text)
    fixed = {i for start in doubled_spaced for i in (start, start + 1)}
    fixed.update(slots[i] for start in doubled_joined for i in (start, start + 1))
    return fixed


def adjacency_null(unit, rng):
    frozen = fixed_positions(unit.text)
    movable = [i for i, char in enumerate(unit.text) if char != " " and i not in frozen]
    original = [unit.text[i] for i in movable]
    expected_layout = layout(unit.text)
    for proposal in range(1, MAX_PROPOSALS + 1):
        shuffled = original.copy()
        rng.shuffle(shuffled)
        candidate = list(unit.text)
        for i, letter in zip(movable, shuffled):
            candidate[i] = letter
        text = "".join(candidate)
        if layout(text) != expected_layout:
            continue
        assert Counter(text) == Counter(unit.text)
        assert [i for i, char in enumerate(text) if char == " "] == [
            i for i, char in enumerate(unit.text) if char == " "
        ]
        return Unit(unit.name, unit.group, text), proposal
    raise RuntimeError(f"Adjacency null hit the proposal cap for {unit.name}")


def background(lengths, rng):
    shared = rng.sample(range(83), 2)
    panels = {}
    for body, length in lengths.items():
        glyphs = shared.copy()
        while len(glyphs) < length:
            next_glyph = rng.randrange(83)
            if next_glyph != glyphs[-1]:
                glyphs.append(next_glyph)
        panels[body] = glyphs
    return panels


def first_heldout_split(text):
    boundary = 2 * len(text) // 3
    return next(
        text.rindex(char) for char in text[:boundary]
        if char != " " and text.count(char) == 2 and text.rindex(char) >= boundary
    )


def planted_packets(units, lengths, arm, index, seed):
    rng = random.Random(seed)
    loon, eggs = units
    loon_text, egg_text = [dict(forms(unit))[arm] for unit in units]
    chars = sorted(set(loon_text + egg_text))
    assignment = rng.sample(range(83), len(chars) + 2)
    chart = dict(zip(chars, assignment))
    loon_glyphs = tuple(chart[char] for char in loon_text)
    egg_glyphs = tuple(chart[char] for char in egg_text)
    base = background(lengths, rng)
    first, second = BODY_NAMES[index], BODY_NAMES[(index + 3) % 9]
    first_start, second_start = STARTS[index % 7], STARTS[(index + 4) % 7]
    left = Window(loon, arm, loon_text, first, first_start, loon_glyphs)
    outcome = local(left)
    missing = "O"
    assert missing in loon_text[left.split:] and missing not in loon_text[:left.split]
    assert missing in egg_text
    late = tuple(assignment[-2] if char == missing else glyph for char, glyph in zip(egg_text, egg_glyphs))
    corrupt_at = first_heldout_split(egg_text)
    corrupt = list(egg_glyphs)
    corrupt[corrupt_at] = assignment[-1]
    fixtures = {
        "shared": (eggs, egg_text, egg_glyphs),
        "late_chart_conflict": (eggs, egg_text, late),
        "heldout_conflict": (eggs, egg_text, tuple(corrupt)),
        "copy": (loon, loon_text, loon_glyphs),
    }
    for condition, (source, text, glyphs) in fixtures.items():
        panels = {body: cells.copy() for body, cells in base.items()}
        panels[first][first_start:first_start+len(loon_text)] = loon_glyphs
        panels[second][second_start:second_start+len(text)] = glyphs
        right = Window(source, arm, text, second, second_start, glyphs)
        assert local(right)[0] is not None
        check = {"origin": left.key, "destination": right.key, "destination_training_ok": True}
        if condition == "late_chart_conflict":
            origin_chart = outcome[0]
            assert all(origin_chart[char] == glyph for char, glyph in zip(text, glyphs) if char in origin_chart)
            assert local(right)[1] is not None and not transfer(left, right, outcome)[0]
            check.update({"changed_letter": missing, "origin_prefix_predictions_agree": True})
        if condition == "heldout_conflict":
            conflict = compare_pairs(text, glyphs)
            assert local(right)[1] is None and conflict["disagreements"] == 1
            check["first_conflict"] = conflict["first_conflict"]
        yield condition, {body: tuple(cells) for body, cells in panels.items()}, check


def main():
    start, started = perf_counter(), utc()
    snapshot = json.loads(OUT.read_text(encoding="utf-8"))
    lengths = snapshot["body_lengths"]
    sources, _ = load_sources()
    units = [unit for unit in sources if unit.group == "game"]
    rng = random.Random(NULL_SEED)
    null_bank, draws = [], []
    for _ in range(N_SHUFFLES):
        null_units, proposals = zip(*(adjacency_null(unit, rng) for unit in units))
        null_bank.append(null_units)
        draws.append({"shuffled_spaced": [unit.text for unit in null_units], "proposals": proposals})
    positive_conditions = {"shared", "copy"}
    rows = []
    for arm_index, arm in enumerate(ARMS):
        for index in range(8):
            seed = BACKGROUND_SEED + 100 * arm_index + index
            for condition, panels, check in planted_packets(units, lengths, arm, index, seed):
                totals, _, _, witnesses = screen(panels, units)
                expected_fits = 1 if condition == "heldout_conflict" else 2
                expected_transfers = 2 if condition in positive_conditions else 0
                assert totals["exact"] == expected_fits, (seed, condition, totals)
                assert totals["transfers"] == expected_transfers, (seed, condition, totals)
                if expected_transfers:
                    pair = (check["origin"], check["destination"])
                    assert {(row["origin"], row["destination"]) for row in witnesses} == {pair, pair[::-1]}
                row = {"seed": seed, "arm": arm, "condition": condition, **check,
                       "totals": totals, "witnesses": witnesses}
                if condition in positive_conditions:
                    null_scores = [screen(panels, draw)[0]["transfers"] for draw in null_bank]
                    row["whole_menu_null_transfer_scores"] = null_scores
                    row["inclusive_tail_numerator"] = 1 + sum(
                        score >= totals["transfers"] for score in null_scores
                    )
                    if condition == "shared":
                        assert row["inclusive_tail_numerator"] <= 10
                rows.append(row)
    result = {
        "started_utc": started, "finished_utc": utc(),
        "elapsed_seconds_before_write": perf_counter() - start,
        "max_proposals_per_unit_draw": MAX_PROPOSALS, "null_seed": NULL_SEED,
        "proposal_tallies": [sum(draw["proposals"][i] for draw in draws) for i in range(len(units))],
        "null_bank": draws, "packets": rows,
    }
    out = OUT.with_name("transfer_controls.json")
    out.write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"{result['finished_utc']} checked {len(rows)} packets in {result['elapsed_seconds_before_write']:.3f}s")


if __name__ == "__main__":
    main()
