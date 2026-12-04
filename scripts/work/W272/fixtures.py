"""Freeze independently sourced openings and build matched synthetic packets."""

import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts/work" / task) for task in ("W256", "W240")]

from prose import ALPHABET, CLIPPED, GRIMM, TREE_ORDER, WIDTH, model, prose_paragraphs, source
from audit import anchored, independent_paragraphs, reencrypt
from engine import action_menu, encode
from run import file_pin, load, save
from stress import verify_origins

BULK = ROOT / "generated/work_W272"
RESULT = ROOT / "results/work/W272"
NOTE = ROOT / "notes/work/WORK_W272.md"
BANK = BULK / "bank.sealed.json.gz"
PLAN = BULK / "present-indices.private.json"
SEEDS = range(272010, 272034)
TOYS = range(272800, 272824)
MASTER, BANK_SIZE, ATTEMPTS, CAP = 272000, 32, 128, 75.0
SIZE, READERS = model.SIZE, len(ALPHABET)
LENGTHS, HORIZONS = model.LENGTHS, (32, 40)
ARMS = ("present", "clone", "absent")


def stream(seed, role):
    return random.Random(f"W272:{seed}:{role}")


def menu():
    return action_menu("FI30")


@lru_cache(maxsize=1)
def partition():
    paragraphs, locations = prose_paragraphs()
    cumulative = [0]
    for paragraph in paragraphs:
        cumulative.append(cumulative[-1] + len(paragraph))
    mass = cumulative[-1]
    cuts = [0] + [
        min(range(1, len(paragraphs)), key=lambda i: (abs(4 * cumulative[i] - quarter * mass), i))
        for quarter in (1, 2, 3)
    ] + [len(paragraphs)]
    assert cuts == sorted(set(cuts))
    bins = [
        {"first": left + 1, "last": right, "characters": cumulative[right] - cumulative[left],
         "first_story_paragraph": locations[left], "last_story_paragraph": locations[right - 1]}
        for left, right in zip(cuts, cuts[1:])
    ]
    split = cuts[2]
    return (paragraphs, source.VerseHalf(paragraphs[:split], 1),
            source.VerseHalf(paragraphs[split:], split + 1), bins)


def frozen_bank():
    _, early, _, bins = partition()
    rng = stream(MASTER, "bank")
    entries, seen, attempts = [], set(), []
    for attempt in range(1, ATTEMPTS + 1):
        try:
            opening, origins = source.tree(early, rng, CLIPPED)
        except ValueError:
            attempts.append("source unavailable")
            continue
        if opening in seen:
            attempts.append("duplicate")
            continue
        seen.add(opening)
        entries.append({"opening": opening, "origins": origins, "attempt": attempt})
        attempts.append("included")
        if len(entries) == BANK_SIZE:
            break
    return {"entries": entries, "attempts": attempts, "bins": bins}


def select_indices():
    record = load(BANK)
    assert len(record["entries"]) == BANK_SIZE
    return stream(MASTER, "truth-index").sample(range(BANK_SIZE), len(SEEDS))


def suffixes(opening, pool, rng):
    bodies = list(opening)
    origins, sibling_letters = {}, set()
    for panel in TREE_ORDER:
        length = LENGTHS[panel] - WIDTH
        shared_through_24 = model.FORKS[panel] == WIDTH
        forbidden = sibling_letters if shared_through_24 else ()
        continuation, origin = pool.draw(opening[panel], length, rng, forbidden)
        bodies[panel] += continuation
        origins[str(panel)] = origin
        if shared_through_24:
            sibling_letters.add(continuation[0])
    model.check_tree(bodies)
    return bodies, origins


def draw_source(seed, role, bank, present_index):
    _, _, late, _ = partition()
    rng = stream(seed, f"{role}-source")
    seen = {tuple(entry["opening"]) for entry in bank}
    attempts = []
    for attempt in range(1, ATTEMPTS + 1):
        try:
            if role == "present":
                opening, starts = tuple(bank[present_index]["opening"]), None
            else:
                opening, starts = source.tree(late, rng, CLIPPED)
            if role == "absent" and opening in seen:
                attempts.append("duplicate")
                continue
            bodies, ends = suffixes(opening, late, rng)
        except ValueError:
            attempts.append("source unavailable")
            continue
        attempts.append("included")
        return {"bodies": bodies, "opening_origins": starts, "suffix_origins": ends,
                "index": present_index if role == "present" else None, "attempts": attempts}
    return {"attempts": attempts}


def plant(seed, role, record):
    deck = list(range(SIZE))
    stream(seed, f"{role}-deck").shuffle(deck)
    schedule = stream(seed, f"{role}-schedule").choice(menu())
    a, b, depth = schedule
    reads = {ch: (a * i + b) % SIZE for i, ch in enumerate(ALPHABET)}
    wire = [model.encrypt(body, deck, depth, reads)[0] for body in record["bodies"]]
    if role == "present":
        clone, maps = anchored(seed, wire, SIZE, model.FORKS)
        record["maps"] = maps
        record["clone"] = clone
    record.update(wire=wire, deck=deck, schedule=schedule)


def prepare(path, seed):
    bank, plan = load(BANK), load(PLAN)
    bank_pin = file_pin(BANK)
    assert plan["bank"] == bank_pin
    number = SEEDS.index(seed)
    records, wires = {}, {}
    for role in ("present", "absent"):
        record = draw_source(seed, role, bank["entries"], plan["indices"][number])
        records[role] = record
        if "bodies" in record:
            plant(seed, role, record)
            wires[role] = record["wire"]
            if role == "present":
                wires["clone"] = record["clone"]
    save(path / "answers.private.json.gz", records)
    save(path / "prefix.json.gz", {"bank": bank_pin, "wires": {
        role: [row[:WIDTH] for row in wire] for role, wire in wires.items()}})
    save(path / "hold.json.gz", {role: [row[WIDTH:HORIZONS[-1]] for row in wire]
                                   for role, wire in wires.items()})


@lru_cache(maxsize=1024)
def matching_fragments(first, last, context, length, forbidden, word_start):
    """Independent ordered offset list, built by advancing literal substring hits."""
    paragraphs = independent_paragraphs()
    choices = []
    for i in range(first - 1, last):
        row = paragraphs[i]
        if context:
            positions = []
            hit = row.find(context)
            while hit >= 0:
                positions.append(hit + len(context))
                hit = row.find(context, hit + 1)
        else:
            positions = range(len(row))
        choices.extend((i + 1, j) for j in positions if j + length <= len(row) and row[j] not in forbidden
                       and (not word_start or (row[j] != " " and (j == 0 or row[j - 1] == " "))))
    return tuple(choices)


def check_origin(prefix, length, origin, first, last, forbidden=(), word_start=False):
    paragraph, offset, width = origin
    for w in range(min(2, len(prefix)), -1, -1):
        options = matching_fragments(first, last, prefix[-w:] if w else "", length,
                                     tuple(sorted(forbidden)), word_start)
        if options:
            assert w == width and (paragraph, offset) in options
            return independent_paragraphs()[paragraph - 1][offset:offset + length]
    raise AssertionError("Recorded origin has no supporting fragment")


def verify_opening(opening, origins, first, last):
    """Rebuild each tree edge at the independently checked maximal context."""
    rows = verify_origins(independent_paragraphs(), model.TREE, CLIPPED, origins, first, last)
    assert list(opening) == rows
    edges = iter(origins)

    def visit(node, prefix, forbidden):
        leaf = isinstance(node, int)
        stop = CLIPPED[node] if leaf else node[0]
        if stop == len(prefix):
            return None
        start, end, *origin = next(edges)
        assert (start, end) == (len(prefix), stop)
        segment = check_origin(prefix, end - start, origin, first, last, forbidden, not prefix)
        if not leaf:
            sibling_letters = set()
            for child in node[1]:
                letter = visit(child, prefix + segment, sibling_letters)
                if letter is not None:
                    sibling_letters.add(letter)
        return segment[0]

    visit(model.TREE, "", ())
    assert next(edges, None) is None


def verify_bank(record):
    paragraphs, _, _, bins = partition()
    assert bins == record["bins"]
    assert independent_paragraphs() == paragraphs
    grams = [sum(map(len, paragraphs[:i])) for i in range(1, len(paragraphs))]
    total = sum(map(len, paragraphs))
    for quarter in (1, 2, 3):
        cut = min(enumerate(grams, 1), key=lambda row: (abs(row[1] - total * quarter / 4), row[0]))[0]
        assert cut == bins[quarter - 1]["last"]
    assert len({tuple(entry["opening"]) for entry in record["entries"]}) == BANK_SIZE
    for entry in record["entries"]:
        verify_opening(entry["opening"], entry["origins"], 1, bins[1]["last"])


def audit_plant(record, bank, arm, prefix, extra):
    code = encode(record["bodies"], ALPHABET)
    opening = [row[:WIDTH] for row in record["bodies"]]
    model.check_tree(record["bodies"])
    schedule = tuple(record["schedule"])
    assert schedule in menu()
    a, b, depth = schedule
    mirror = SIZE - a, SIZE - 1 - b, SIZE - 1 - depth
    first, last = bank["bins"][2]["first"], bank["bins"][-1]["last"]
    if arm != "clone":
        if arm == "present":
            assert opening == bank["entries"][record["index"]]["opening"]
        else:
            assert all(opening != entry["opening"] for entry in bank["entries"])
            if record["opening_origins"] is not None:
                verify_opening(opening, record["opening_origins"], first, last)
        sibling_letters = set()
        for panel in TREE_ORDER:
            shared = model.FORKS[panel] == WIDTH
            forbidden = sibling_letters if shared else ()
            tail = check_origin(opening[panel], LENGTHS[panel] - WIDTH, record["suffix_origins"][str(panel)],
                                first, last, forbidden)
            assert record["bodies"][panel] == opening[panel] + tail
            if shared:
                sibling_letters.add(tail[0])
    paths = record["clone"] if arm == "clone" else record["wire"]
    model.check_tree(paths)
    assert [row[:WIDTH] for row in paths] == prefix
    assert [row[WIDTH:HORIZONS[-1]] for row in paths] == extra
    for panel, (text, wire) in enumerate(zip(code, paths)):
        deck = record["deck"]
        if arm == "clone":
            rename = record["maps"][panel]
            plant_wire = record["wire"][panel]
            assert all(rename[g] == g for g in plant_wire[:model.FORKS[panel] + 1])
            assert [rename[g] for g in plant_wire] == wire
            deck = [rename[g] for g in deck]
        assert sorted(deck) == list(range(SIZE))
        assert reencrypt(text, deck, schedule) == reencrypt(text, deck[::-1], mirror) == wire
        assert all(g != h for g, h in zip(wire, wire[1:]))
    return code
