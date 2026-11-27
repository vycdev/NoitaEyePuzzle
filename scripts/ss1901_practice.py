"""Local practice generation for shared W4 move-row recovery."""

from collections import Counter
from dataclasses import replace
from unittest.mock import patch

import cc1886_run
import ce1888_practice
import es1884_rebuild
import nr1897_run
from ce1888_practice import project, split_found
from ce1888_score import charts_for
from cp1876_allocate import allocate
from es1884_load import LENGTHS, digest, pin, read
from es1884_practice import merged, source_books
from fm1577_common import decrypt, encrypt, legal
from fs1883_geometry import forks
from fs1883_sources import make_pair, rng
from rs1899_run import ALPHABET, FOLD, draw_key
from el1774_model import universal_no_double
from ss1901_clock import OUT, WORK, check, event, receipt

SEED = "ss1901/v1"
PARENT = OUT.parent / "rowshare_1899_20261127"


def geometry():
    # This adapter reads only the coordinate templates, without rebuilding an Eye packet.
    return nr1897_run.geometry()


def stage0():
    event("stage0_start", intake_awake_cap_seconds=1200)
    with patch.multiple(nr1897_run, check=lambda: check(1200),
                        write=lambda name, obj: receipt("1899_REPLAY", obj),
                        checkpoint=lambda *args, **kwargs: None):
        nr1897_run.stage1()
    expected = read(PARENT / "rs1899_STAGE0.json")
    for field in ("historical_replay", "ledger"):
        del expected[field]
    assert read(OUT / "ss1901_1899_REPLAY.json") == expected
    decks = practice("intake", 2, ("R4",), lambda: check(1200))
    receipt("STAGE0", dict(exact_repeat=False, fresh=[d["meta"] for d in decks],
                           replay_messages=12, fresh_messages=9 * len(decks),
                           comparisons="ss1901_LEDGER.md", eye_glyph_reads=0))
    check(1200)
    event("stage0_complete", complete=True, fresh_messages=9 * len(decks))


def practice(phase, per_language, families, guard=check, prior=()):
    pairs, raw, windows, released = geometry()
    with patch.object(es1884_rebuild, "WORK", WORK):
        native = es1884_rebuild.Detectors()
    decks = []
    earlier = {} if phase == "intake" else read(PARENT / "rs1899_PILOT.json")["reserved"]
    with (patch.object(ce1888_practice, "ALPHABET", ALPHABET),
          patch.object(cc1886_run, "ALPHABET", ALPHABET)):
        for book, audit, _ in source_books(pairs):
            language = audit["language"]
            reserved = list(earlier.get(language, ()))
            reserved.extend(span for d in prior if d["language"] == language for span in d["reserved"])
            book = replace(book, text=book.text.translate(FOLD),
                           forbidden=tuple(merged([*book.forbidden, *reserved])))
            for i in range(per_language):
                discarded = []
                own_ranges = []
                for attempt in range(6):
                    guard()
                    label = f"{SEED}/{phase}/{language}/{i}/source/{attempt}"
                    sources, used = make_pair(book, label, pairs)
                    passage = book.draw(rng(f"{label}/split-passage"), cc1886_run.LAST - cc1886_run.FIRST, used)
                    book = replace(book, forbidden=tuple(merged([*book.forbidden, *used])))
                    own_ranges.extend(used)
                    form = ("FORM", "QUOTE")[i % 2]
                    text, _, edited, changed = project(sources[form][0], passage, label, raw)
                    assert forks(text) == pairs and tuple(map(len, text)) == LENGTHS
                    plain = [[ALPHABET.index(x) for x in line] for line in text]
                    arms = {}
                    meta = dict(language=language, index=i, phase=phase, seed=label, source=audit["raw"],
                                edition=audit["book"], reserved=own_ranges, form=form, edits=edited,
                                projection_changes=changed, arms={}, discarded=discarded)
                    for family in families:
                        counts = Counter()
                        for k in range(96):
                            guard()
                            key_seed = f"{label}/{family}/key/{k}"
                            key, classes, proposals = draw_key(family, key_seed)
                            q, moves, readers = key
                            counts["draws"] += 1
                            counts["proposals"] += proposals
                            if len({tuple(row) for row in moves}) != len(set(classes)):
                                counts["collision"] += 1
                                continue
                            assert sorted(q) == list(range(83)) and len(set(readers)) == len(ALPHABET)
                            assert all((site + 1) % 83 not in readers for site in readers)
                            assert all(legal(row, x, readers, "W4", 83)
                                       and universal_no_double(row, x, readers) for x, row in enumerate(moves))
                            rows = encrypt(plain, *key)
                            assert forks(rows) == pairs
                            if charts_for(rows, windows, released) is None:
                                counts["chart"] += 1
                                continue
                            if not split_found(native, rows):
                                counts["split"] += 1
                                continue
                            assert decrypt(rows, *key) == plain
                            assert all(a != b for row in rows for a, b in zip(row, row[1:]))
                            arms[family] = dict(rows=rows, readers=readers, reset=q, moves=moves)
                            meta["arms"][family] = dict(key_seed=key_seed, counts=counts,
                                                        glyph_sha256=digest(rows),
                                                        class_sizes=sorted(Counter(classes).values()))
                            break
                        else:
                            discarded.append(dict(seed=label, family=family, counts=counts))
                            break
                    else:
                        decks.append(dict(meta=meta, plain=plain, arms=arms))
                        break
                else:
                    raise RuntimeError(f"Practice geometry exhausted for {phase} {language} deck {i}")
    return decks


def supply_cuts(lengths, shape, quota):
    if shape == "spread":
        _, _, windows, _ = geometry()
        names = ("i", "s", "j", "t", "n")
        return tuple(allocate(lengths, [tuple(w[k] for k in names) for w in windows], quota)[1])
    if shape == "shortest":
        cuts = [0] * len(lengths)
        for i in sorted(range(len(lengths)), key=lambda j: (lengths[j], j)):
            cuts[i] = min(lengths[i], quota)
            quota -= cuts[i]
        assert quota == 0
        return tuple(cuts)
    if shape == "opening":
        pairs, _, _, _ = geometry()
        cuts = [max(t for a, b, t in pairs if i in (a, b)) + 1 for i in range(len(lengths))]
        while sum(cuts) < quota:
            i = min(range(len(lengths)), key=lambda j: (cuts[j], j))
            cuts[i] += 1
        return tuple(cuts)
    assert shape == "none" and quota == 0
    return (0,) * len(lengths)


def shuffle_rows(rows, cuts, label):
    """Scramble each tail, retaining all crib glyphs, the opening tree and counts."""
    gen = rng(f"{label}/glyph-shuffle")
    pairs = forks(rows)
    output = []
    for i, row in enumerate(rows):
        fork = max(t for a, b, t in pairs if i in (a, b))
        start = max(cuts[i], fork + 1)
        head, tail = row[:start], row[start:]
        candidate = tail[:]
        if len(set(tail)) > 1:
            for _ in range(4096):
                gen.shuffle(candidate)
                probe = head + candidate
                if candidate != tail and all(a != b for a, b in zip(probe, probe[1:])):
                    break
            else:
                raise RuntimeError("No matched no-double glyph shuffle found")
        assert Counter(candidate) == Counter(tail)
        output.append(head + candidate)
    assert forks(output) == pairs and output != rows
    return output


def packet(deck, family, shape, quota, *, shuffle=False, withheld=False):
    arm = deck["arms"][family]
    rows = arm["rows"]
    cuts = supply_cuts(tuple(map(len, rows)), shape, quota)
    if shuffle:
        rows = shuffle_rows(rows, cuts, deck["meta"]["seed"] + "/" + shape + f"/{quota}")
    crib = [line[:cut] + [None] * (len(line) - cut) for line, cut in zip(deck["plain"], cuts, strict=True)]
    return dict(n=83, a=len(ALPHABET), groups=6 if family == "R6" else 4,
                readers=None if withheld else arm["readers"], rows=rows, crib=crib), cuts


def inherited_pins():
    chart = OUT.parent / "chartcheck_1886_20261127"
    paths = [chart / "EYE_SUPPLY_R.json", chart / "RECIPE_R.json", PARENT / "rs1899_PROTOCOL.md",
             PARENT / "rs1899_STAGE0.json", PARENT / "rs1899_STAGE1.json", PARENT / "rs1899_PILOT.json",
             OUT.parent / "narrowrule_1897_20261127/nr1897_CHOICE.json"]
    return [pin(path) for path in paths]
