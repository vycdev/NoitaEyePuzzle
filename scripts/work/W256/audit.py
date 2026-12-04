"""Independent source reconstruction and complete small-deck checks."""

import itertools
import re
import unicodedata
from collections import Counter
from functools import lru_cache

from prose import ALPHABET, GRIMM, ROOT, TREE_ORDER, WIDTH, model, pools, stream
import engine
import force
import oracle
from stress import verify_origins


def anchored(seed, wire, size, deepest):
    """Shuffle the non-anchor glyphs independently within each panel."""
    renamed, mappings = [], []
    for panel, (row, fork) in enumerate(zip(wire, deepest)):
        free = sorted(set(range(size)) - set(row[:fork + 1]))
        order = free.copy()
        stream(seed, f"anchored-deck:{panel}").shuffle(order)
        permutation = list(range(size))
        for glyph, replacement in zip(free, order):
            permutation[glyph] = replacement
        renamed.append([permutation[glyph] for glyph in row])
        mappings.append(permutation)
    return renamed, mappings


def reencrypt(plaintext, deck, schedule):
    """Verify full paths using direct index transport on the physical deck."""
    a, b, depth = schedule
    size = len(deck)
    rank_map = [(a * p + b) % size for p in range(size)]
    tape = deck[:]
    wire = []
    for p in plaintext:
        read = rank_map[p]
        card = tape[read]
        wire.append(card)
        unseated = tape[:read] + tape[read + 1:]
        tape = unseated[:depth] + [card] + unseated[depth:]
    return wire


@lru_cache(maxsize=1)
def independent_paragraphs():
    """Track chapter boundaries in source line order without splitting story blocks."""
    lines = (ROOT / GRIMM).read_text(encoding="utf-8-sig").splitlines()
    story = 0
    skip_title = False
    current = []
    output = []

    def flush():
        if not current:
            return
        block = " ".join(current)
        mapped = unicodedata.normalize("NFC", block).upper()
        text = " ".join(re.sub("[^" + ALPHABET + "]", " ", mapped).split())
        if text:
            output.append(text)
        current.clear()

    for line in lines:
        trimmed = line.strip()
        if trimmed.startswith("End of Project Gutenberg's") or trimmed.startswith("*** END OF"):
            break
        if line == f"{story + 1}.":
            flush()
            story += 1
            skip_title = True
            continue
        if not story:
            continue
        if not trimmed:
            if skip_title and current:
                current.clear()
                skip_title = False
            else:
                flush()
        elif not re.fullmatch(r"[IVXLCDM]+\.", trimmed):
            current.append(trimmed)
    assert story == 50 and not current
    return tuple(output)


@lru_cache(maxsize=1)
def word_starts(early):
    return tuple(
        (paragraph, offset)
        for paragraph, text in enumerate(early, 1)
        for offset in range(len(text))
        if text[offset] != " " and (offset == 0 or text[offset - 1] == " ")
    )


def reconstruct_tail_library(early, stub, correct):
    buckets = [{} for _ in range(3)]
    counts = [0, 0, 0]
    for paragraph, offset in word_starts(early):
        row = early[paragraph - 1]
        found = row[offset:offset + len(correct)]
        if len(found) != len(correct) or found == correct:
            continue
        for width in range(3):
            if width and (offset < width or row[offset - width:offset] != stub[-width:]):
                continue
            buckets[width].setdefault(found, (paragraph, offset, width))
            counts[width] += 1
    width = max((i for i, count in enumerate(counts) if count), default=None)
    return (buckets[width], width, counts[width]) if width is not None else ({}, None, 0)


def verify_bank(bank, answers):
    early, late, verse, metadata = pools()
    complete = independent_paragraphs()
    cut = metadata["early_paragraphs"]
    assert complete[:cut] == early.chunks and complete[cut:] == late.chunks
    total = sum(map(len, complete))
    position = 0
    alternatives = []
    for i, row in enumerate(complete[:-1], 1):
        position += len(row)
        alternatives.append((abs(total - 2 * position), i))
    assert cut == min(alternatives)[1]
    truth_id = answers["labels"].index("truth")
    lengths = model.LENGTHS
    late_rows = verify_origins(
        complete, model.TREE, lengths, answers["origins"][truth_id], cut + 1, len(complete)
    )
    assert late_rows == answers["bodies"]
    truth = [row[:WIDTH] for row in late_rows]
    assert truth == bank[truth_id]
    assert Counter(answers["labels"]) == {"truth": 1, "joint": 15, "early_prose": 8, "verse": 8}

    selected = []
    for panel in TREE_ORDER:
        start = model.FORKS[panel]
        row = truth[panel]
        boundary = next(
            (cell for cell in range(start + 1, WIDTH) if row[cell - 1:cell] == " " and row[cell] != " "),
            None,
        )
        if boundary is None:
            continue
        candidates, context, count = reconstruct_tail_library(early.chunks, row[:boundary], row[boundary:])
        if candidates:
            selected.append((panel, boundary, context, count, candidates))
        if len(selected) == 2:
            break

    for (panel, boundary, context, count, candidates), expected in zip(selected, answers["source"]["branches"]):
        assert expected == dict(panel=panel, boundary=boundary, context=context,
                                offsets=count, distinct=len(candidates))
    assert len(selected) == 2
    assert len(selected[0][-1]) * len(selected[1][-1]) == answers["source"]["joint_population"]
    assert len({tuple(entry) for entry in bank}) == 32
    for candidate, label, origins in zip(bank, answers["labels"], answers["origins"]):
        model.check_tree(candidate, clipped=True)
        if label == "joint":
            changed = {i for i, (row, planted) in enumerate(zip(candidate, truth)) if row != planted}
            assert changed == {row[0] for row in selected}
            for (panel, boundary, _, _, candidates), origin in zip(selected, origins):
                assert candidate[panel][:boundary] == truth[panel][:boundary]
                assert candidates[candidate[panel][boundary:]] == tuple(origin)
        elif label in {"early_prose", "verse"}:
            chunks = early.chunks if label == "early_prose" else verse.chunks
            rows = verify_origins(chunks, model.TREE, (WIDTH,) * len(truth), origins, 1, len(chunks))
            assert candidate == rows


def verify_extension(args, decks, counts):
    cribs, following, schedule, _, _, readers = args
    status, forecasts, learned, _ = force.verified(*args)
    viable = 0
    for deck in decks:
        decoded = [oracle.decode_toy(row, extra, schedule, deck, readers)
                   for row, extra in zip(cribs, following)]
        counts["withheld_deck_trials"] += 1
        if all(len(row) == len(extra) for row, extra in zip(decoded, following)):
            assert status in {"complete", "stalled"}
            assert all(deck[slot] == glyph for glyph, slot in learned)
            for forecast, actual in zip(forecasts, decoded):
                assert forecast == actual[:len(forecast)]
                counts["forecast_cells_replayed"] += len(forecast)
            viable += 1
    if status == "complete":
        assert viable
    counts["viable_continuation_keys"] += viable


def toys():
    size, readers, width, panels = 5, 3, 4, 3
    keys = list(itertools.permutations(range(size)))
    menu = oracle.menu(size, readers)
    counts = Counter()
    for seed in range(256800, 256824):
        rng = stream(seed, "tiny")
        deck, schedule = rng.choice(keys), rng.choice(menu)
        root = tuple(rng.randrange(readers) for _ in range(2))
        bodies = [root + (p,) + tuple(rng.randrange(readers) for _ in range(9)) for p in range(panels)]
        wire = [reencrypt(row, list(deck), schedule) for row in bodies]
        control, _ = anchored(seed, wire, size, [2] * panels)
        truth = tuple(row[:width] for row in bodies)
        edited = tuple(
            row[:-1] + ((row[-1] + 1) % readers,) if panel < 2 else row
            for panel, row in enumerate(truth)
        )
        bank = [truth, edited]
        while len(bank) < 4:
            prefix = tuple(rng.randrange(readers) for _ in range(2))
            forks = rng.sample(range(readers), panels)
            alternate = tuple(prefix + (p, rng.randrange(readers)) for p in forks)
            if alternate not in bank:
                bank.append(alternate)

        for rows in (wire, control):
            prefix, following = [row[:width] for row in rows], [row[width:] for row in rows]
            fits = engine.census(bank, prefix, menu, size, readers)
            for member, cribs in enumerate(bank):
                for i, setting in enumerate(menu):
                    by_panel = [
                        {key for key in keys if oracle.trace(row, key, setting)[0] == observed}
                        for row, observed in zip(cribs, prefix)
                    ]
                    joint = set.intersection(*by_panel)
                    counts["panel_complete_deck_trials"] += len(keys) * panels
                    counts["shared_complete_deck_checks"] += len(keys)
                    counts["candidate_schedule_decisions"] += 1
                    assert (i in fits["shared"][member]) == bool(joint)
                    assert (i in fits["separate"][member]) == all(by_panel)
                    if joint:
                        args = engine.forecast_args(cribs, prefix, following, setting, size, readers)
                        verify_extension(args, joint, counts)
                    if all(by_panel):
                        for panel, matching in enumerate(by_panel):
                            args = engine.forecast_args(
                                [cribs[panel]], [prefix[panel]], [following[panel]], setting, size, readers
                            )
                            verify_extension(args, matching, counts)
            counts["wires"] += 1
        counts["packets"] += 1
    return counts
