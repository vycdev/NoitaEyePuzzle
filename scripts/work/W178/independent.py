"""Rebuild physical cells and audit W178 by incidence sets and direct offsets."""

import csv
import json
import unicodedata
from collections import defaultdict
from itertools import product


def source_expansion():
    expanded = ("κῦρ Γεώργιε Καλωνά", "π(α)π(ᾶς) Μανουὴλ",
                "τὸν ὁδ(εῖ)ν(α)", "τὸ καὶ τό")
    alphabet = set("ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ")
    return tuple("".join(c for c in unicodedata.normalize("NFD", value).upper()
                         if c in alphabet) for value in expanded)


def physical_cells(rows):
    seen = set()
    assert len(rows) % 2 == 0
    for pair in range(len(rows) // 2):
        upper = 2 * pair
        lower = upper + 1
        for column in range(0, max(len(rows[upper]), len(rows[lower])), 3):
            for kind, coords in (
                ("up", ((upper, column), (upper, column + 1), (lower, column))),
                ("down", ((lower, column + 2), (lower, column + 1), (upper, column + 2))),
            ):
                present = [addr for addr in coords if addr[1] < len(rows[addr[0]])]
                if not present:
                    continue
                assert len(present) == 3 and not seen.intersection(present)
                seen.update(present)
                digits = "".join(str(rows[r][c]) for r, c in present)
                yield pair, kind, digits, int(digits, 5)
    assert len(seen) == sum(map(len, rows))


def check_physical(csv_path, json_path, names, expected):
    with csv_path.open(encoding="utf-8", newline="") as stream:
        numeric = defaultdict(list)
        for cell in csv.DictReader(stream):
            numeric[cell["message"]].append((
                int(cell["index"]), int(cell["row_pair"]), cell["type"],
                cell["digits_base5"], int(cell["value"]),
            ))
    physical = json.loads(json_path.read_text(encoding="utf-8"))["messages"]
    total = 0
    for name, body in zip(names, expected):
        cells = list(physical_cells(physical[name]["rows"]))
        assert [(i, *cell) for i, cell in enumerate(cells)] == numeric[name]
        assert tuple(c[-1] for c in cells[1:]) == tuple(body)
        total += len(cells)
    return total


def locations(layout, word_lengths):
    head_body, head_at, head_gap, tail_body, tail_at, tail_gap = layout
    return tuple(zip(
        (head_body, head_body, tail_body, tail_body),
        (head_at, head_at + word_lengths[0] + head_gap,
         tail_at, tail_at + word_lengths[2] + tail_gap),
        word_lengths,
    ))


def read_at(bodies, body, start, width):
    return tuple(bodies[body][i] for i in range(start, start + width))


def incidence(letters, symbols):
    """Keep distinct aligned pairs to test both directions without extending a chart."""
    pairs = set(zip(letters, symbols))
    decode_collision = len({g for _, g in pairs}) != len(pairs)
    if decode_collision:
        return None
    return max(sum(c == letter for c, _ in pairs) for letter in set(letters))


def local_data(bodies, fields, starts, last_gap):
    rows = {}
    individual = [{}, {}]
    widths = list(map(len, fields))
    for body, start, gap in product(range(len(bodies)), starts, range(last_gap + 1)):
        offsets = (start, start + widths[0] + gap)
        chunks = tuple(read_at(bodies, body, offset, width)
                       for offset, width in zip(offsets, widths))
        for field in range(2):
            key = body, offsets[field]
            if key not in individual[field]:
                individual[field][key] = incidence(fields[field], chunks[field])
        rows[body, start, gap] = incidence("".join(fields), sum(chunks, ())), chunks
    return rows, individual


def layout_census(bodies, fields):
    heads, singles_a = local_data(bodies, fields[:2], (2, 5, 9, 20, 24), 3)
    tails, singles_b = local_data(bodies, fields[2:], (36, 48), 4)
    caps = (1, 3)
    individual = {}
    for label, places in zip(("address", "issuer", "long", "short"), singles_a + singles_b):
        individual[label] = {"total": len(places)}
        for cap in caps:
            individual[label][str(cap)] = sum(n is not None and n <= cap for n in places.values())
    stats = {str(cap): dict.fromkeys((
        "names", "placeholders", "both_local", "locked_agrees", "forecast_floor",
        "exact", "qualified", "score"), 0) for cap in caps}
    for cap in caps:
        stats[str(cap)]["names"] = sum(n is not None and n <= cap for n, _ in heads.values())
        stats[str(cap)]["placeholders"] = sum(n is not None and n <= cap for n, _ in tails.values())
    full_letters = "".join(fields)
    legal = {}
    for (a, (ca, ha)), (b, (cb, tb)) in product(heads.items(), tails.items()):
        if a[0] == b[0] or ca is None or cb is None or max(ca, cb) > 3:
            continue
        in_head = set(ha[0] + ha[1])
        head_pairs = set(zip(full_letters, ha[0] + ha[1]))
        tail_pairs = [set(zip(word, chunk)) for word, chunk in zip(fields[2:], tb)]
        known = [{(c, g) for c, g in pairs if g in in_head} for pairs in tail_pairs]
        agrees = all(pairs <= head_pairs for pairs in known)
        total = len(known[0] | known[1])
        floor = bool(all(known) and total >= 4)
        requirement = incidence(full_letters, ha[0] + ha[1] + tb[0] + tb[1])
        if requirement is not None and requirement <= 3:
            assert agrees
            legal[a + b] = (requirement, len(known[0]), len(known[1]), total)
        for cap in caps:
            if max(ca, cb) > cap:
                continue
            stage = stats[str(cap)]
            stage["both_local"] += 1
            stage["locked_agrees"] += agrees
            stage["forecast_floor"] += agrees and floor
            if requirement is not None and requirement <= cap:
                stage["exact"] += 1
                stage["qualified"] += floor
                if floor:
                    stage["score"] = max(total, stage["score"])
    return individual, stats, legal


def literal_replay(bodies, fields, layout, cap, split=False):
    addresses = locations(layout, list(map(len, fields)))
    crops = [read_at(bodies, body, at, width) for body, at, width in addresses]
    if split:
        legs = (range(2), range(2, 4))
    else:
        legs = (range(4),)
    for leg in legs:
        meanings, spellings = defaultdict(set), defaultdict(set)
        for i in leg:
            for letter, glyph in zip(fields[i], crops[i]):
                meanings[glyph].add(letter)
                spellings[letter].add(glyph)
        assert all(len(letters) == 1 for letters in meanings.values())
        assert all(len(glyphs) <= cap for glyphs in spellings.values())
        for i in leg:
            decoded = "".join(next(iter(meanings[g])) for g in crops[i])
            assert decoded == fields[i]
            # A homophonic inverse verifies legal aliases, including both TOs.
            for letter, glyph in zip(decoded, crops[i]):
                assert glyph in spellings[letter]
                if cap == 1:
                    assert glyph == next(iter(spellings[letter]))
    return [{"body": body, "start": at, "letters": letters, "glyphs": list(glyphs)}
            for (body, at, _), letters, glyphs in zip(addresses, fields, crops)]
