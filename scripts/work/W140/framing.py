"""Replay the metadata framing and certify the common-reset bank constraint."""

from itertools import permutations, product
from time import perf_counter

import replay
from trial import (
    ALPHABET, CSV_PATH, J, JSON_PATH, MENU, NOTE, ORDINARY, PANELS, PLANT_PHRASES,
    RESULTS, WIDTH, control_ranks, matched_packets, no_doubles, score, utc, write_json,
)


def first_run(glyphs, width, swapped):
    for clock, glyph in enumerate(glyphs):
        if glyph == 2 * width:
            return clock, "first_separator"
        initial_bank = int(glyph >= width)
        if (clock + swapped) % 2 != initial_bank:
            return clock, "wrong_bank"
    return len(glyphs), "end"


def check_first_run(glyphs, chart, width, swapped):
    bank_a = set(chart[:width])
    bank_b = set(chart[width:2 * width])
    if swapped:
        bank_a, bank_b = bank_b, bank_a
    for clock, glyph in enumerate(glyphs):
        if glyph in bank_b:
            return clock, "wrong_bank"
        if glyph not in bank_a:
            assert glyph == chart[-1]
            return clock, "first_separator"
        bank_a, bank_b = bank_b, bank_a
    return len(glyphs), "end"


def tiny_exhaustive():
    width = 2
    orders = list(permutations(range(width)))
    checks = separator_routes = 0
    for swapped in (False, True):
        base = (2, 3, 0, 1, 4) if swapped else (0, 1, 2, 3, 4)
        states = {(): {base}}
        for width_of_run in range(6):
            for glyphs in product(range(4), repeat=width_of_run):
                admitted = first_run(glyphs, width, swapped) == (width_of_run, "end")
                assert (glyphs in states) == admitted
                checks += 1
            next_states = {}
            for glyphs, decks in states.items():
                assert first_run((*glyphs, 4), width, swapped) == (width_of_run, "first_separator")
                for deck in decks:
                    for h in range(width):
                        after = replay.move(list(deck), 4, h, width)
                        assert after[width + h] == 4 and after[-1] == deck[h]
                        assert after[h] == deck[width + h]
                        separator_routes += 1
                    for index in range(width):
                        next_glyphs = (*glyphs, deck[index])
                        reached = next_states.setdefault(next_glyphs, set())
                        for front, back in product(orders, repeat=2):
                            reached.add(tuple(deck[width + rank] for rank in back)
                                        + tuple(deck[rank] for rank in front) + (4,))
            states = next_states
    return {"ordinary_words": checks, "separator_routes": separator_routes}


def full_controls():
    chart = list(range(J + 1))
    count = 0
    for keyword, h in MENU:
        deck = replay.reset(keyword, ALPHABET, chart)
        for swapped in (False, True):
            initial = deck[WIDTH:J] + deck[:WIDTH] + [deck[J]] if swapped else deck
            for phrase in PLANT_PHRASES:
                # All bodies have an ordinary pair before the first separator.
                glyphs, _ = replay.encode("KA" + phrase, initial, ORDINARY, h)
                assert no_doubles(glyphs)
                expected = (phrase.index(" ") + 2, "first_separator")
                assert first_run(glyphs, WIDTH, swapped) == expected
                assert check_first_run(glyphs, chart, WIDTH, swapped) == expected
                _, pre_read = replay.encode("K", initial, ORDINARY, h)
                replacement = next(card for card in pre_read[WIDTH:J] if card != glyphs[0])
                broken = [glyphs[0], replacement, *glyphs[2:]]
                assert first_run(broken, WIDTH, swapped) == (1, "wrong_bank")
                replay.check(broken, "K", (1, replacement, pre_read.index(replacement)),
                             initial, ORDINARY, h)
                count += 1
    return count


def certificates(bodies, physical, chart):
    rank = {glyph: index for index, glyph in enumerate(chart)}
    settings = []
    for offset, swapped in product((0, 1), (False, True)):
        per_body = []
        for name, body, raw in zip(PANELS, bodies, physical):
            glyphs = body[offset:]
            position, reason = first_run([rank[glyph] for glyph in glyphs], WIDTH, swapped)
            assert (position, reason) == check_first_run(raw[offset + 1:], chart, WIDTH, swapped)
            row = {
                "body": name, "ordinary_prefix": position, "reason": reason,
                "body_index": offset + position, "preceding": glyphs[:position],
            }
            if position < len(glyphs):
                glyph = glyphs[position]
                row.update(glyph=glyph, glyph_rank=rank[glyph], physical_index=offset + position + 1)
            per_body.append(row)
        settings.append({"offset": offset, "banks_swapped": swapped, "bodies": per_body})
    return settings


def main():
    assert "## Follow-up — Treat 66" in NOTE.read_text(encoding="utf-8")
    started = utc()
    start = perf_counter()
    tiny = tiny_exhaustive()
    control_count = full_controls()
    csv_raw, physical = replay.read_physical(CSV_PATH, JSON_PATH)
    bodies = tuple(raw[1:] for raw in csv_raw)
    chart = tuple(sorted(set().union(*bodies)))
    eye = score([body[1:] for body in bodies], physical, chart, keep_text=True, body_offset=1)
    null = [score([body[1:] for body in packet],
                  [(raw[0], *body) for raw, body in zip(csv_raw, packet)], chart, body_offset=1)
            for _, packet in matched_packets(bodies)]
    ranks = control_ranks(eye, null)
    verdicts = certificates(bodies, physical, chart)
    write_json(RESULTS / "framing.json", {
        "utc_start": started, "utc_end": utc(), "wall_seconds": perf_counter() - start,
        "controls": {"tiny": tiny, "full_size_plants_and_faults_each": control_count},
        "literal_trimmed": eye, "literal_menu_rank": ranks,
        "arbitrary_letter_keys_and_exchanges": verdicts,
    })
    for row in eye:
        print(row["keyword"], row["h"], row["legal_prefix_total"], row["complete_bodies"],
              [(body["legal_prefix"], body.get("stop", {}).get("site")) for body in row["scores"]])
    for row in verdicts:
        print(row["offset"], row["banks_swapped"],
              [(body["body"], body["ordinary_prefix"], body["reason"], body.get("glyph"))
               for body in row["bodies"]])


if __name__ == "__main__":
    main()
