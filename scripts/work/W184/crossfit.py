"""Recheck formulaic compression with disjoint early head and inventory folds."""

import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import accumulate

from common import RESULTS, ROOT, WIDTH, answer_path, native, read, rng, utc, w150, write
from verify import exact_sign_tail

CONTROLS = ("once", "unseen")
HEAD_WIDTH = 12


def independent_inventory(edition, verse, parity):
    ranked = {}
    for width in (2, 3):
        counts = Counter(
            word[i:i + width] for rune in range(1, 26) if rune % 2 == parity
            for _, words in verse[rune] for word in words for i in range(len(word) - width + 1)
        )
        ranked[width] = iter(sorted(counts, key=lambda val: (-counts[val], val)))
    singles = list(w150.ALPHABET[edition])
    return singles + [next(ranked[2 + i % 2]) for i in range(83 - len(singles))]


def overlaps(first, second):
    return first.rune == second.rune and first.start < second.stop and second.start < first.stop


def cut_replay(crib, inventory, by_rune):
    line = next(i for i, (physical, _) in enumerate(by_rune[crib.rune]) if physical == crib.first_line)
    span = by_rune[crib.rune]
    head = "".join(span[line][1])
    offset = sum(len(word) for _, words in span[:line] for word in words)
    assert offset == crib.start
    blocks = []
    ordered = sorted(inventory, key=lambda unit: (-len(unit), unit))
    for physical, words in span[line:]:
        for word in words:
            while word:
                token = next(unit for unit in ordered if word.startswith(unit))
                blocks.append(token)
                word = word[len(token):]
                if len(blocks) == WIDTH:
                    assert tuple(blocks) == crib.units and physical == crib.last_line
                    lengths = list(accumulate(map(len, blocks)))
                    assert crib.stop == offset + lengths[-1]
                    return head, lengths[-1], bisect_left(lengths, HEAD_WIDTH) + 1
    raise AssertionError("Incomplete independent cut")


def fold(edition, parity, verses, audited, taken):
    filtered = {rune: rows if rune % 2 == parity else [] for rune, rows in verses.items()}
    inventory = w150.inventory(edition, filtered)
    assert inventory == independent_inventory(edition, audited, parity)
    early_heads = [defaultdict(set), defaultdict(set)]
    for rune in range(1, 26):
        for _, line in verses[rune]:
            full = "".join(line)
            if len(full) >= HEAD_WIDTH:
                early_heads[rune % 2][full[:HEAD_WIDTH]].add(rune)
    formula = defaultdict(list)
    controls = {kind: defaultdict(list) for kind in CONTROLS}
    line_lookup = {line: "".join(words) for rune in range(26, 51) for line, words in verses[rune]}
    _, candidates = w150.late_book(verses, inventory)
    for crib in candidates:
        line = line_lookup[crib.first_line]
        head = line[:HEAD_WIDTH]
        if len(head) < HEAD_WIDTH or head in early_heads[parity]:
            continue
        recurrence = len(early_heads[1 - parity][head])
        if recurrence >= 2:
            formula[head].append(crib)
        else:
            controls["once" if recurrence else "unseen"][len(line)].append(crib)

    def available(crib):
        return all(crib.stop <= low or high <= crib.start for low, high in taken[crib.rune])

    def choices(crib, kind):
        length = len(line_lookup[crib.first_line])
        return [other for other in controls[kind][length] if available(other) and not overlaps(crib, other)]

    def prefer(crib, options, generator):
        return generator.choice([other for other in options if other.rune == crib.rune] or options)

    generator = rng(edition, parity, "matching", cohort="crossfit")
    head_order = sorted(formula)
    generator.shuffle(head_order)
    selected = []
    for head in head_order:
        possible = list(formula[head])
        generator.shuffle(possible)
        for crib in possible:
            if not available(crib):
                continue
            unseen = choices(crib, "unseen")
            once = [other for other in choices(crib, "once")
                    if any(not overlaps(other, candidate) for candidate in unseen)]
            if not once:
                continue
            mate1 = prefer(crib, once, generator)
            mate2 = prefer(crib, [item for item in unseen if not overlaps(item, mate1)], generator)
            spans = [crib, mate1, mate2]
            replay = [cut_replay(item, inventory, audited) for item in spans]
            assert replay[0][0][:HEAD_WIDTH] == head
            assert len({len(record[0]) for record in replay}) == 1
            heads = [record[0][:HEAD_WIDTH] for record in replay]
            assert all(key not in early_heads[parity] for key in heads)
            assert [len(early_heads[1 - parity][key]) for key in heads[1:]] == [1, 0]
            selected.append(dict(head=head, formula_early_runes=sorted(early_heads[1 - parity][head]),
                                 controls=heads[1:], measures=[row[1:] for row in replay],
                                 locations=[item.location for item in spans],
                                 same_rune=[crib.rune == mate.rune for mate in spans[1:]]))
            for item in spans:
                taken[item.rune].append((item.start, item.stop))
            break
        if len(selected) == 48:
            break
    return dict(inventory_rune_parity=parity, units=inventory, possible_formula_heads=len(formula), rows=selected)


def contrasts(rows):
    first = {}
    for i, kind in enumerate(CONTROLS, 1):
        cuts = []
        heads = []
        for row in rows:
            a, x = row["measures"][0]
            b, y = row["measures"][i]
            cuts.append(Fraction(WIDTH, b) - Fraction(WIDTH, a))
            heads.append(Fraction(y - x, HEAD_WIDTH))
        if rows:
            first[kind] = dict(full_cut=exact_sign_tail(cuts), first12=exact_sign_tail(heads),
                               same_rune=sum(row["same_rune"][i - 1] for row in rows))
    return first


def run(edition):
    began = native.cpu()
    source = (ROOT / w150.CORPUS[edition]).read_text(encoding="utf-8-sig")
    verses = w150.verse(edition, source)
    audited = w150.independent_verse(edition, source)
    assert verses == audited
    taken = defaultdict(list)
    for packet in read(answer_path(edition)):
        if packet["arm"] == "variable":
            for window in packet["windows"]:
                rune, start, stop, *_ = window["location"]
                taken[rune].append((start, stop))
    folds = []
    all_rows = []
    used = set()
    for parity in (0, 1):
        result = fold(edition, parity, verses, audited, taken)
        rows = result["rows"]
        for row in rows:
            assert row["head"] not in used
            used.add(row["head"])
        all_rows.extend(rows)
        result["contrasts"] = contrasts(rows)
        folds.append(result)
    write(RESULTS / f"crossfit_{edition}.json", dict(
        time=utc(), folds=folds, pooled_heads=len(all_rows), pooled=contrasts(all_rows), cpu=native.cpu() - began,
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", choices=w150.ALPHABET)
    run(parser.parse_args().edition)
