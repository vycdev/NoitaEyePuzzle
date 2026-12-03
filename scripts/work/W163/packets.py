"""Freeze the verse bank and generate sealed-answer W163 sheets."""

import argparse
import bisect
import itertools
import re
import unicodedata
from collections import defaultdict

from common import (
    ALPHABET, BOOK, BULK, HOLD, KNOWN, LENGTHS, PACKETS, SEED, SIZE, WIDTH,
    checked_load, file_pin, input_pins, load, model, protocol_pin, rng, save, verified_menu,
)


def normalize(line):
    line = unicodedata.normalize("NFC", line).upper()
    return " ".join("".join(c if c in ALPHABET else " " for c in line).split())


def index_book():
    text = BOOK.read_text(encoding="utf-8-sig")
    text = text[:text.index("*** END OF THE PROJECT GUTENBERG")]
    lines = text.splitlines()
    headings = [i for i, line in enumerate(lines) if re.fullmatch(r" *[A-ZÅÄÖ][\w-]+ runo", line)]
    assert len(headings) == 50
    verse, locations, stanza_sizes = [], [], {}
    offset = 0
    for runo, (start, stop) in enumerate(zip(headings, (*headings[1:], len(lines))), 1):
        stanza = 0
        inside = False
        counts = []
        for number in range(start + 1, stop):
            line = normalize(lines[number])
            if not line:
                inside = False
                continue
            if not inside:
                stanza += 1
                counts.append(0)
                inside = True
            locations.append((runo, stanza, number + 1, offset))
            verse.append(line)
            offset += len(line) + 1
            counts[-1] += 1
        stanza_sizes[str(runo)] = counts
    return " ".join(verse), locations, stanza_sizes


def pools(verse, locations):
    bank, outside = defaultdict(list), defaultdict(list)
    for runo, stanza, line, offset in locations:
        if 33 <= runo <= 42:
            opening = verse[offset:offset + WIDTH]
            assert len(verse[offset:offset + LENGTHS[-1]]) == LENGTHS[-1]
            next_text = verse[offset + WIDTH:offset + WIDTH + HOLD]
            pool = outside if stanza == 1 else bank
            pool[opening].append((runo, line, offset, next_text))
    skipped = sum(len(outside.get(entry, ())) for entry in bank)
    outside = {entry: occurrences for entry, occurrences in outside.items() if entry not in bank}
    return dict(bank), outside, skipped


def freeze(utc):
    verse, locations, stanza_sizes = index_book()
    bank, outside, skipped = pools(verse, locations)
    BULK.mkdir(parents=True, exist_ok=True)
    save(BULK / "bank.json.gz", bank)
    save(BULK / "outside.json.gz", outside)
    save(BULK / "freeze.json", {
        "utc": utc,
        "inputs": input_pins(),
        "protocol_sha256": protocol_pin(),
        "bank": file_pin(BULK / "bank.json.gz"),
        "outside": file_pin(BULK / "outside.json.gz"),
        "bank_entries": len(bank),
        "outside_entries": len(outside),
        "bank_occurrences": sum(map(len, bank.values())),
        "outside_occurrences": sum(map(len, outside.values())),
        "excluded_outside_occurrences": skipped,
        "target_stanza_sizes": {str(i): stanza_sizes[str(i)] for i in range(33, 43)},
        "verse_tokens": len(verse),
    })


def sample_target(pool, membership):
    draw = rng(SEED, membership)
    for key in draw.sample(sorted(pool), PACKETS // 2):
        yield membership, key, draw.choice(pool[key])


def context_pool(locations, verse_length):
    starts = [offset for _, _, _, offset in locations]
    by_runo = {i: [offset for _, _, _, offset in rows]
               for i, rows in itertools.groupby(locations, key=lambda row: row[0])}
    for body, length in enumerate(LENGTHS[:-1], 1):
        offsets = by_runo[body]
        following_runo = starts[bisect.bisect_right(starts, offsets[-1])]
        eligible_offsets = [offset for offset in offsets if offset + length < following_runo]
        assert eligible_offsets and eligible_offsets[-1] + length <= verse_length
        yield eligible_offsets


def prepare(utc):
    frozen = load(BULK / "freeze.json")
    if frozen["inputs"] != input_pins() or frozen["protocol_sha256"] != protocol_pin():
        raise ValueError("Source or code freeze changed")
    bank = checked_load(BULK / "bank.json.gz", frozen["bank"])
    outside = checked_load(BULK / "outside.json.gz", frozen["outside"])
    verse, locations, _ = index_book()
    context = list(context_pool(locations, len(verse)))
    menu = verified_menu("FI30")
    targets = [*sample_target(bank, "in"), *sample_target(outside, "out")]
    rng(SEED, "layout").shuffle(targets)
    packets, answers = [], []
    for i, (membership, prefix, origin) in enumerate(targets):
        seed = SEED + 1 + i
        choose_context = rng(seed, "context")
        offsets = [choose_context.choice(choices) for choices in context] + [origin[2]]
        bodies = [verse[offset:offset + length] for offset, length in zip(offsets, LENGTHS)]
        assert bodies[-1][:WIDTH] == prefix and tuple(map(len, bodies)) == LENGTHS
        schedule_idx = rng(seed, "schedule").randrange(len(menu))
        a, b, depth = menu[schedule_idx]
        rankbook = {c: (a * idx + b) % SIZE for idx, c in enumerate(ALPHABET)}
        deck = list(range(SIZE))
        rng(seed, "deck").shuffle(deck)
        glyphs = [model.encrypt(body, deck, depth, rankbook)[0] for body in bodies]
        assert all(x != y for row in glyphs for x, y in zip(row, row[1:]))
        packets.append({
            "id": i, "cribs": [row[:KNOWN] for row in bodies[:-1]],
            "calibration": [row[:KNOWN] for row in glyphs[:-1]], "target": glyphs[-1][:WIDTH],
        })
        answers.append({
            "id": i, "membership": membership, "source": origin, "context_offsets": offsets[:-1],
            "schedule": schedule_idx, "deck": deck, "bodies": bodies, "glyphs": glyphs,
        })
    save(BULK / "packets.json.gz", packets)
    save(BULK / "answers.json.gz", answers)
    save(BULK / "prepare.json", {
        "utc": utc, "packets": file_pin(BULK / "packets.json.gz"),
        "answers": file_pin(BULK / "answers.json.gz"), "freeze": file_pin(BULK / "freeze.json"),
        "menu_count": len(menu), "context_pool_counts": list(map(len, context)),
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "prepare"))
    parser.add_argument("--utc", required=True)
    args = parser.parse_args()
    {"freeze": freeze, "prepare": prepare}[args.stage](args.utc)
