"""Replay the published Noita comparisons and the two historical generators."""

from itertools import groupby, product
from hashlib import sha256
from pathlib import Path
from random import Random
from time import process_time
from unittest.mock import patch
from collections import defaultdict
import csv
import json
import shutil
import subprocess

import el1774_run as old
import nj1775_run as noadj
from cz1759_model import prefix_lengths
from el1774_model import Practice
from fm1577_common import LENGTHS, decrypt, encrypt
from ft1578_runtime import ROOT, awake, pin, read, utc, write
from hi1827_model import NAMES, FIRST, opening_splits
from ra1941_model import A, CONFIGS, N, key
from ra1941_sources import OUT, books, public_book

TRIGRAMS = Path("data/derived/trigrams.csv")
FRAME = Path("results/commtrim_1761_20261125/PROTOCOL.json")
FOCUS = ((0, 1, 24, 55), (6, 8, 20, 42), (6, 7, 20, 24), (7, 8, 20, 22))
SHIFTS = ((0, 1, 57, 77, 2), (6, 8, 56, 89, 1))
SQUARE = ((6, 7, 59, 76, 2), (6, 8, 56, 89, 1))


def check_clock():
    start = read(OUT / "START.json")
    elapsed = awake() - start["start_awake"]
    if not 0 <= elapsed < start["hard_awake_seconds"]:
        raise TimeoutError(f"Step 1941 awake time {elapsed:.3f}s")
    return round(elapsed, 3)


def checkpoint(stage, **fields):
    payload = dict(utc=utc(), awake_seconds=check_clock(), cpu_seconds=round(process_time(), 3),
                   **fields)
    write(OUT / f"{stage}.json", payload)
    print(stage, payload.get("status"), payload["awake_seconds"], flush=True)
    return payload


def glyphs():
    blob = subprocess.check_output(["git", "show", f"HEAD:{TRIGRAMS}"], cwd=ROOT,
                                   timeout=30)
    rows = {name: [] for name in NAMES}
    for row in csv.DictReader(blob.decode().splitlines()):
        index, glyph = int(row["index"]), int(row["value"])
        body = rows[row["message"]]
        assert index == len(body) and glyph == int(row["digits_base5"], 5) and 0 <= glyph < N
        body.append(glyph)
    assert tuple(row[0] for row in rows.values()) == FIRST
    bodies = [row[1:] for row in rows.values()]
    assert tuple(map(len, bodies)) == LENGTHS
    return bodies, dict(path=str(TRIGRAMS), bytes=len(blob), sha256=sha256(blob).hexdigest())


def bins(seq, begin):
    result = [[0, 0] for _ in range(4)]
    for t, equal in enumerate(seq[begin:], begin):
        out = result[min(t // 20, 3)]
        out[0] += equal
        out[1] += 1
    return result


def add_bins(profiles):
    return [[sum(v) for v in zip(*column, strict=True)]
            for column in zip(*profiles, strict=True)]


def glyph_map(bodies, spec):
    i, j, first, last, offset = spec
    cells = list(zip(bodies[i][first:last], bodies[j][first + offset:last + offset],
                     strict=True))
    forward = dict(cells)
    reverse = {y: x for x, y in cells}
    return forward if len(forward) == len(reverse) == len(set(cells)) else None


def survival_charts(bodies, frame):
    """Compare exclusive spans of successive charts on the same diagonal."""
    groups = defaultdict(list)
    for i, first, j, second, length in frame["planted_windows"]:
        groups[i, j, second - first].append((i, j, first, first + length, second - first))
    groups[0, 1, 2].extend((SHIFTS[0], (0, 1, 69, 86, 2)))
    transitions = []
    for group in groups.values():
        chain = sorted(group)
        for left, right in zip(chain, chain[1:]):
            exclusive_left = (*left[:3], min(left[3], right[2]), left[4])
            exclusive_right = (*right[:2], max(right[2], left[3]), *right[3:])
            before = glyph_map(bodies, exclusive_left)
            after = glyph_map(bodies, exclusive_right)
            overlap = before.keys() & after.keys()
            transitions.append(dict(left=exclusive_left, right=exclusive_right, defined=len(overlap),
                                    same=sum(before[x] == after[x] for x in overlap)))
    assert len(transitions) == 7
    return transitions


def observations():
    bodies, source = glyphs()
    pairs = prefix_lengths(bodies)
    frame = read(ROOT / FRAME)["framing"]
    assert list(map(list, pairs)) == frame["opening_pairs"]
    rows = []
    for i, j, fork in pairs:
        eq = [x == y for x, y in zip(bodies[i], bodies[j])]
        rows.append(dict(pair=[i, j], fork=fork, unrelated=not (j <= 2 or i >= 6),
                         raw=bins(eq, 0), post_opening=bins(eq, fork)))
    assert len(rows) == 36 and sum(r["unrelated"] for r in rows) == 30
    patterns = []
    for i, j, first, last in FOCUS:
        states = "".join("S" if bodies[i][t] == bodies[j][t] else "D"
                         for t in range(first, last))
        patterns.append(dict(pair=[i, j], start=first, stop=last, DS=states,
                             mask=sum((s == "S") << k for k, s in enumerate(states)),
                             literal_run_lengths=[len(list(run)) for state, run in groupby(states)
                                                  if state == "S"]))
    shifts = []
    for spec in SHIFTS:
        mapping = glyph_map(bodies, spec)
        assert mapping is not None
        shifts.append(dict(span=spec, defined=len(mapping), fixed=sum(x == y for x, y in mapping.items())))
    two, one = (glyph_map(bodies, spec) for spec in SQUARE)
    assert two is not None and one is not None
    square = [(x, y, one[one[x]]) for x, y in sorted(two.items()) if x in one and one[x] in one]
    resumptions = survival_charts(bodies, frame)
    return dict(source=source, pairs=rows, patterns=patterns, shifts=shifts,
                all_raw=add_bins([r["raw"] for r in rows]),
                all_post_opening=add_bins([r["post_opening"] for r in rows]),
                unrelated_post_opening=add_bins([r["post_opening"] for r in rows if r["unrelated"]]),
                square=dict(spans=SQUARE, defined=len(square), same=sum(y == z for _, y, z in square)),
                survival=dict(rule="Successive committed 1761 charts on the same pair/diagonal plus the two longest maximal E1/W1 +2 runs. Remove any shared aligned coordinates before comparing images.",
                              original_planner_counts=[12, 25, 7],
                              defined=sum(r["defined"] for r in resumptions),
                              same=sum(r["same"] for r in resumptions), transitions=resumptions),
                tree=opening_splits(bodies, pairs), lengths=LENGTHS)


def historical_replays():
    frame = read(ROOT / FRAME)["framing"]
    published = books(1774)
    practice = Practice(frame, {spec["id"]: public_book(spec) for spec in published.values()})
    encoded = []
    first = None
    for language, ordinal in product(old.LANGUAGES, range(old.COUNT["pilot"])):
        label = f"pilot/{language}/{ordinal}"
        book = published[f"{language}{ordinal % 2}"]
        source_seed = old.seed(f"{label}/text")
        text, offsets = practice.source(book, source_seed)
        if first is None:
            first = text
        for law, layout in product(old.LAWS, old.LAYOUTS):
            with patch.object(old, "tick", check_clock):
                info = old.draw(practice, text, label, law, layout)
            item = dict(language=language, ordinal=ordinal, book=book["id"], text_seed=source_seed,
                        text_sha256=old.rows_digest(text), offsets=offsets, **info)
            encoded.append(json.dumps(item, sort_keys=True, separators=(",", ":")) + "\n")
    payload = "".join(encoded).encode()
    archived = read(old.OUT / "STAGE1.json")["scores"]
    assert len(payload) == archived["bytes"] and sha256(payload).hexdigest() == archived["sha256"]
    label = "control/en/0/L1249/no-adjacent"
    expected = next(row for row in read(noadj.OUT / "STAGE0.json")["controls"] if row["label"] == label)
    bank_seed = noadj.seed("control/en/0/L1249/no-adjacent/bank")
    move_seed = noadj.seed("control/en/0/L1249/no-adjacent/key")
    sites = noadj.bank("no-adjacent", bank_seed)
    stats, cipher = noadj.practice_draw(practice, first, "L1249", sites, move_seed, audit=True)
    actual = dict(label=label, ciphertext_sha256=old.rows_digest(cipher), **stats)
    assert actual == expected, (actual, expected)
    return {"1774": dict(records=len(encoded), log_bytes=len(payload), sha256=archived["sha256"]),
            "1775": dict(bank_seed=bank_seed, key_seed=move_seed, **actual)}


def confirm_roundtrips():
    accepted = {}
    for k, name in enumerate(CONFIGS):
        rng = Random(1941000 + k)
        for i in range(10):
            check_clock()
            reset, rows, readers = key(name, rng.getrandbits(64), rng.getrandbits(64))
            plain = [[rng.randrange(A) for _ in range(25 + 7 * i)]]
            assert sorted(reset) == list(range(N))
            assert all(sorted(row) == list(range(N)) for row in rows)
            cipher = encrypt(plain, reset, rows, readers)
            recovered = decrypt(cipher, reset, rows, readers)
            assert recovered == plain and cipher == encrypt(recovered, reset, rows, readers)
            deck = reset.copy()
            expected = []
            for a in plain[0]:
                expected.append(deck[readers[a]])
                advanced = deck[1:] + deck[:1]
                deck = [advanced[src] for src in rows[a]]
            assert expected == cipher[0]
        accepted[name] = 10
    return accepted


def unequal_state_control():
    readers = [0, 2, 4]
    reset = list(range(9))
    swap = [1, 0, *range(2, 9)]
    rows = [reset, swap, reset]
    plain = [[0, 2, 2, 2, 2], [1, 2, 2, 2, 2]]
    glyphs = encrypt(plain, reset, rows, readers)
    states = [[reset[(old + 1) % 9] for old in rows[letter]] for letter in (0, 1)]
    assert states[0] != states[1]
    assert glyphs[0][0] != glyphs[1][0] and glyphs[0][1:] == glyphs[1][1:]
    return dict(readers=readers, moves=rows, texts=plain, glyphs=glyphs,
                states_after_first_read_and_move=states)


def run():
    checkpoint("STAGE0_START", status="RUNNING", free_bytes=shutil.disk_usage(ROOT).free,
               scope=[str(TRIGRAMS), str(FRAME), "1774 and 1775 historical protocol/validation receipts",
                      "four exact public 1774 editions", "listed calibration notes and queue 0c"])
    observed = observations()
    checkpoint("STAGE0", status="PASS", observations=observed,
               generator_replays=historical_replays(), roundtrips=confirm_roundtrips(),
               unequal_state_control=unequal_state_control(),
               related_steps=[1274, 1774, 1775, 1827, 1897, 1899],
               eye_key_fits=0)


if __name__ == "__main__":
    run()
