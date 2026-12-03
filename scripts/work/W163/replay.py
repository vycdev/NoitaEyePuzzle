"""Audit the full W163 menus and forecasts without opening answers."""

import argparse
import re
import unicodedata
from collections import Counter, defaultdict

from common import (
    BOOK, BULK, DEPTHS, HOLD, KNOWN, SEED, SIZE, WIDTH, Budget, checked_load, codes,
    file_pin, load, model, oracle, rng, save, verified_menu,
)


def independent_pools():
    edition = BOOK.read_text(encoding="utf-8-sig").split("*** END OF THE PROJECT GUTENBERG", 1)[0]
    sections = list(re.finditer(r"(?m)^[ \t]+[A-ZÅÄÖ]\S* runo$", edition))
    assert len(sections) == 50
    lines, offsets = [], []
    at = 0
    for number, (a, b) in enumerate(zip(sections, (*sections[1:], None)), 1):
        section = edition[a.end():b.start() if b else len(edition)]
        line_number = edition.count("\n", 0, a.end()) + 1
        previous = None
        stanza = 0
        for match in re.finditer(r"(?m)^[ \t]*[^ \t\n][^\n]*$", section):
            normalized = re.sub(r"[^A-ZÅÄÖ]+", " ", unicodedata.normalize("NFC", match[0]).upper()).strip()
            if not normalized:
                continue
            physical_line = line_number + section.count("\n", 0, match.start())
            if previous is None or physical_line > previous + 1:
                stanza += 1
            previous = physical_line
            offsets.append((number, stanza, physical_line, at))
            lines.append(normalized)
            at += len(normalized) + 1
    verse = " ".join(lines)
    assert verse == model.Verse("FI30").text
    bank, outside = defaultdict(list), defaultdict(list)
    for number, stanza, line, at in offsets:
        if 33 <= number <= 42:
            entries = bank if stanza > 1 else outside
            entries[verse[at:at + WIDTH]].append([number, line, at, verse[at + WIDTH:at + WIDTH + HOLD]])
    return dict(bank), {opening: origins for opening, origins in outside.items() if opening not in bank}


def complete_deck(bindings, descending=False):
    labels = {slot: glyph for slot, glyph, _ in bindings}
    available = iter(sorted(set(range(SIZE)).difference(labels.values()), reverse=descending))
    return [labels[slot] if slot in labels else next(available) for slot in range(SIZE)]


def replay_forecasts(opening, origins, schedule, bindings, possible):
    # The card-name assigned to each initial slot is fixed or can be any
    # unused glyph. Literal slot traces find the queried slot at every cell.
    card_trace, _ = oracle.trace(opening, range(SIZE), schedule)
    assert len(card_trace) == WIDTH
    mapped = {slot: glyph for slot, glyph, _ in bindings}
    unused = sorted(set(range(SIZE)).difference(mapped.values()))
    for next_text in sorted({origin[3] for origin in origins}):
        source = opening + codes(next_text)
        slot_trace, _ = oracle.trace(source, range(SIZE), schedule)
        deck = complete_deck(bindings)
        emissions, _ = oracle.trace(source, deck, schedule)
        for i, slot in enumerate(slot_trace[WIDTH:]):
            if slot in mapped:
                assert emissions[WIDTH + i] == mapped[slot]
                possible[i].add(emissions[WIDTH + i])
                continue
            for extreme in (unused[0], unused[-1]):
                alternative = deck.copy()
                other = alternative.index(extreme)
                alternative[slot], alternative[other] = alternative[other], alternative[slot]
                emission, _ = oracle.trace(source[:WIDTH + i + 1], alternative, schedule)
                assert emission[-1] == extreme
                possible[i].add(emission[-1])


def audit_packet(packet, report, bank, keys, menu, budget):
    calibration = list(map(codes, packet["cribs"]))
    wire = packet["calibration"]
    expected_base = {row["index"]: row for row in report["schedules"]}
    counts = Counter()
    possible = [set() for _ in range(HOLD)]
    for index, schedule in enumerate(menu):
        if index % 64 == 0:
            budget.check()
        base_failure, base_bindings = oracle.scan(calibration, wire, schedule, SIZE)
        assert (base_failure is None) == (index in expected_base), (packet["id"], index)
        if base_failure:
            continue
        expected = expected_base[index]
        assert [list(binding) for binding in base_bindings] == expected["bindings"]
        literal = {str(width): [] for width in DEPTHS}
        for i, entry in enumerate(keys):
            if i % 64 == 0:
                budget.check()
            opening = codes(entry)
            full_failure, full_bindings = oracle.scan(
                [*calibration, opening], [*wire, packet["target"]], schedule, SIZE,
            )
            counts["entry_schedule_trials"] += 1
            for width in DEPTHS:
                if full_failure and full_failure[1] < len(calibration) * KNOWN + width:
                    continue
                literal[str(width)].append(i)
                stated = opening[:width]
                observed = packet["target"][:width]
                if width == WIDTH:
                    bindings = full_bindings
                else:
                    failure, bindings = oracle.scan([*calibration, stated], [*wire, observed], schedule, SIZE)
                    assert failure is None
                deck = complete_deck(bindings)
                assert set(deck) == set(range(SIZE))
                for tokens, glyphs in zip([*calibration, stated], [*wire, observed]):
                    assert oracle.trace(tokens, deck, schedule)[0] == glyphs
                    counts["physical_cells"] += len(tokens)
                counts[f"witnesses_{width}"] += 1
                if width == WIDTH:
                    replay_forecasts(opening, bank[entry], schedule, bindings, possible)
        assert literal == expected["entries"], (packet["id"], index, literal, expected["entries"])
    assert [next(iter(options)) if len(options) == 1 else None for options in possible] == report["consensus"]
    counts["base_trials"] = len(menu)
    return dict(counts)


def rejection_sample(packets, reports, keys, menu, budget):
    all_edges = [(report["id"], *edge) for report in reports for edge in report["reject_edges"]]
    samples = rng(SEED, "certificates").sample(all_edges, min(12, len(all_edges)))
    rows = []
    for packet_id, index, entry, first, last, direction in samples:
        budget.check()
        packet = packets[packet_id]
        cribs = list(map(codes, [*packet["cribs"], keys[entry]]))
        wire = [*packet["calibration"], packet["target"]]
        expected = (first, last, direction)
        schedule = menu[index]
        failure, _ = oracle.scan(cribs, wire, schedule, SIZE)
        assert failure == expected
        slots = [oracle.trace(crib, range(SIZE), schedule)[0] for crib in cribs]
        x, y = divmod(first, KNOWN), divmod(last, KNOWN)
        cards = [slots[body][cell] for body, cell in (x, y)]
        glyphs = [wire[body][cell] for body, cell in (x, y)]
        assert (cards[0] == cards[1], glyphs[0] == glyphs[1]) == ((True, False) if direction == "slot" else (False, True))
        rows.append({"id": packet_id, "schedule": index, "entry": keys[entry], "direction": direction,
                     "coordinates_zero_based": [x, y], "slots": cards, "glyphs": glyphs})
    return len(all_edges), rows


def main(utc):
    scan = load(BULK / "scan.json")
    budget = Budget(used=scan["cpu_seconds"])
    prepared = checked_load(BULK / "prepare.json", scan["inputs"])
    frozen = checked_load(BULK / "freeze.json", prepared["freeze"])
    bank = checked_load(BULK / "bank.json.gz", frozen["bank"])
    packets = checked_load(BULK / "packets.json.gz", prepared["packets"])
    shortlisted = checked_load(BULK / "shortlist.sealed.json.gz", scan["seal"])
    independent_bank, independent_outside = independent_pools()
    assert bank == independent_bank
    assert independent_outside == checked_load(BULK / "outside.json.gz", frozen["outside"])
    keys = sorted(bank)
    menu = oracle.menu(SIZE, 30)
    assert menu == verified_menu("FI30")
    reports = shortlisted["packets"]
    audited = []
    try:
        for report in reports:
            budget.check()
            packet = packets[report["id"]]
            audited.append({"id": report["id"], **audit_packet(packet, report, bank, keys, menu, budget)})
            print(f"Replayed packet {report['id']:02}", flush=True)
        edges, samples = rejection_sample(packets, reports, keys, menu, budget)
    except TimeoutError:
        edges, samples = None, []
    unknown = sorted(set(range(len(packets))) - {row["id"] for row in audited})
    save(BULK / "replay.json", {
        "utc": utc, "scan": file_pin(BULK / "scan.json"), "audited": audited, "unknown": unknown,
        "edge_count": edges, "sampled_certificates": samples,
        "cpu_seconds": budget.elapsed, "wall_seconds": budget.wall,
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True)
    main(parser.parse_args().utc)
