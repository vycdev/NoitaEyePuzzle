"""W070's predeclared two-stage verse geometry screen (standard library only)."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import accumulate, combinations, product
import json
from pathlib import Path
import random
import re
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
RESULTS = ROOT / "results/work/W070"
FORMULA = "SANANVIRKKOINOINNIMESI"
BODY_ORDER = {name: index for index, name in enumerate("E1 W1 E2 W2 E3 W3 E4 W4 E5".split())}
WINDOW_RADIUS = 6
WIDTHS = (25, 34)
SEED = 700003070
N_NULL = 199


def normalize(line):
    return re.sub(r"[^A-ZÄÖ]", "", unicodedata.normalize("NFC", line).upper())


@dataclass(frozen=True)
class Window:
    lines: tuple[str, ...]
    anchor: int
    file_rows: tuple[int, ...] = ()

    @property
    def starts(self):
        starts = tuple(accumulate(map(len, self.lines), initial=0))
        return tuple(start - starts[self.anchor] for start in starts)


def runo_three(path, limit):
    """Stop as soon as the last requested formula has six following lines."""
    section = False
    verse = []
    anchors = []
    with path.open(encoding="utf-8-sig") as source:
        for row, raw in enumerate(source, 1):
            heading = raw.strip().casefold()
            if heading == "kolmas runo":
                if section:
                    raise ValueError("duplicate runo 3 heading")
                section = True
                continue
            if not section:
                continue
            if heading == "neljäs runo":
                break
            if not heading:
                continue
            if not raw.startswith("  ") or raw.startswith("   "):
                raise ValueError(f"unrecognized material in runo 3 at line {row}")
            normalized = normalize(raw)
            if not normalized:
                continue
            if normalized == FORMULA:
                anchors.append(len(verse))
            verse.append((row, normalized))
            if len(anchors) >= limit and len(verse) == anchors[limit - 1] + WINDOW_RADIUS + 1:
                break
    if len(anchors) < limit:
        raise ValueError(f"only {len(anchors)} exact formulas before end of runo 3")
    result = []
    for anchor in anchors[:limit]:
        start = max(0, anchor - WINDOW_RADIUS)
        stop = anchor + WINDOW_RADIUS + 1
        file_rows, lines = zip(*verse[start:stop])
        result.append(Window(lines, anchor - start, file_rows))
    return result


def make_catalog(window, widths=WIDTHS):
    starts = window.starts
    catalog = defaultdict(list)
    for start in range(len(window.lines)):
        for end in range(start + 1, len(window.lines) + 1):
            width = starts[end] - starts[start]
            if width > widths[1]:
                break
            if width >= widths[0]:
                catalog[window.lines[start:end]].append((start, end))
    return catalog


def gap_blocks(starts, gap, width):
    start, stop = gap
    return [
        (line, line + count)
        for line in range(start, stop)
        for count in (1, 2)
        if line + count <= stop and starts[line + count] - starts[line] == width
    ]


def compare(first, second, widths=WIDTHS):
    first_catalog, second_catalog = make_catalog(first, widths), make_catalog(second, widths)
    first_starts, second_starts = first.starts, second.starts
    shared = first_catalog.keys() & second_catalog.keys()
    islands = sorted(
        (one, two)
        for text in shared
        for one, two in product(first_catalog[text], second_catalog[text])
    )
    ordered = []
    witnesses = []
    for early, late in combinations(islands, 2):
        if early[0][1] > late[0][0] or early[1][1] > late[1][0]:
            continue
        early_offset = second_starts[early[1][0]] - first_starts[early[0][0]]
        late_offset = second_starts[late[1][0]] - first_starts[late[0][0]]
        change = late_offset - early_offset
        ordered.append({"early": early, "late": late, "change": change})
        if not change:
            continue
        side = 1 if change > 0 else 0
        starts = second_starts if side else first_starts
        blocks = gap_blocks(starts, (early[side][1], late[side][0]), abs(change))
        if blocks:
            witnesses.append({
                "early": early,
                "late": late,
                "offsets": [early_offset, late_offset],
                "change": change,
                "longer_side": side,
                "length_blocks": blocks,
            })
    return {
        "eligible": [sum(map(len, catalog.values())) for catalog in (first_catalog, second_catalog)],
        "islands": islands,
        "ordered": ordered,
        "witnesses": witnesses,
        "changes": sorted({row["change"] for row in witnesses}),
    }


def shuffle_window(window, rng):
    before = list(window.lines[:window.anchor])
    after = list(window.lines[window.anchor + 1:])
    rng.shuffle(before)
    rng.shuffle(after)
    return Window(tuple(before + [window.lines[window.anchor]] + after), window.anchor)


ATLAS_ROW = re.compile(
    r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\)"
    r" \| (-?\d+) \| (\d+) \|",
    re.MULTILINE,
)


def atlas_rows(path):
    rows = []
    for row in ATLAS_ROW.finditer(path.read_text(encoding="utf-8")):
        name, first, l0, r0, second, l1, r1, offset, width = row.groups()
        a, b = (int(l0), int(r0)), (int(l1), int(r1))
        if b[0] - a[0] != int(offset) or a[1] - a[0] != b[1] - b[0] or a[1] - a[0] != int(width):
            raise ValueError(f"malformed atlas row {name}")
        if not WIDTHS[0] <= int(width) <= WIDTHS[1]:
            raise ValueError(f"atlas row {name} has width outside {WIDTHS}")
        if BODY_ORDER[first] > BODY_ORDER[second]:
            first, second, a, b = second, first, b, a
        rows.append((name, (first, second), a, b))
    if {row[0] for row in rows} != {f"P{i:02d}" for i in range(1, 19)} or len(rows) != 18:
        raise ValueError("expected exactly 18 atlas interval rows")
    return rows


def atlas_transitions(rows):
    transitions = []
    for a, b in combinations(sorted(rows, key=lambda row: row[2:]), 2):
        if a[1] != b[1] or a[2][1] > b[2][0] or a[3][1] > b[3][0]:
            continue
        d0, d1 = a[3][0] - a[2][0], b[3][0] - b[2][0]
        transitions.append({
            "bodies": a[1], "early": a[0], "late": b[0], "offsets": [d0, d1], "change": d1 - d0,
        })
    return transitions


def positive_control():
    early = ("VAKAVANHAVÄINÄMÖINEN", "TIETÄJÄVAINEN")
    late = ("LÄKSILAULAMAAN", "SANOVANSAATTELEMAAN")
    filler = "TUULINOSTIKANNELTA"
    first = Window((FORMULA,) + early + late, 0)
    second = Window((FORMULA,) + early + (filler,) + late, 0)
    ahead, behind = compare(first, second), compare(second, first)
    if ahead["changes"] != [len(filler)] or behind["changes"] != [-len(filler)]:
        raise ValueError("hand-planted line insertion was not recovered in both directions")
    corrupted = Window(second.lines[:-1] + ("X" + second.lines[-1][1:],), 0)
    if compare(first, corrupted)["changes"]:
        raise ValueError("one-letter damage incorrectly retained the hand-plant")
    return {"filler": filler, "forward": ahead, "reverse": behind, "corrupt": compare(first, corrupted)}


def window_records(windows):
    return [
        {"anchor_index": window.anchor, "file_rows": window.file_rows, "lines": window.lines}
        for window in windows
    ]


def write_json(path, value):
    with path.open("x", encoding="utf-8") as file:
        json.dump(value, file, ensure_ascii=False, indent=2)
        file.write("\n")


def train(utc):
    started = time.monotonic()
    control = positive_control()
    windows = runo_three(SOURCE, 2)
    result = compare(*windows)
    write_json(RESULTS / "TRAIN_SEAL.json", {
        "utc_from_date": utc,
        "source": str(SOURCE.relative_to(ROOT)),
        "conditions": {"formula": FORMULA, "runo": 3, "radius": WINDOW_RADIUS, "widths": WIDTHS},
        "script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "windows": window_records(windows),
        "training": result,
        "positive": control,
        "seconds_before_write": time.monotonic() - started,
    })
    print(json.dumps({"training_candidates": len(result["islands"]), "sealed_changes": result["changes"]}))


def score(utc):
    started = time.monotonic()
    train_path = RESULTS / "TRAIN_SEAL.json"
    frozen_bytes = train_path.read_bytes()
    sealed = json.loads(frozen_bytes)
    if sha256(Path(__file__).read_bytes()).hexdigest() != sealed["script_sha256"]:
        raise ValueError("source changed between training and scoring")
    windows = runo_three(SOURCE, 3)
    current_training = json.loads(json.dumps(window_records(windows[:2])))
    if current_training != sealed["windows"]:
        raise ValueError("training windows changed between stages")
    held = compare(windows[0], windows[2])
    held_changes = set(sealed["training"]["changes"]) & set(held["changes"])
    rows = atlas_rows(ATLAS)
    transitions = atlas_transitions(rows)
    matched = [row for row in transitions if row["change"] in held_changes]
    rng = random.Random(SEED)
    null_scores = []
    null_replay_pairs = []
    for _ in range(N_NULL):
        shuffled = [shuffle_window(window, rng) for window in windows]
        training = compare(shuffled[0], shuffled[1])
        test = compare(shuffled[0], shuffled[2])
        deltas = set(training["changes"]) & set(test["changes"])
        null_scores.append(sum(row["change"] in deltas for row in transitions))
        null_replay_pairs.append(sum(row["change"] in deltas for row in test["witnesses"]))
    tail = (1 + sum(score >= len(matched) for score in null_scores)) / (N_NULL + 1)
    result = {
        "utc_from_date": utc,
        "training_seal_sha256": sha256(frozen_bytes).hexdigest(),
        "held_out_window": window_records(windows[2:])[0],
        "held_out": held,
        "held_out_replays": [row for row in held["witnesses"] if row["change"] in held_changes],
        "replayed_changes": sorted(held_changes),
        "atlas_interval_count": len(rows),
        "atlas_transitions": transitions,
        "atlas_matches": matched,
        "null_seed": SEED,
        "null_atlas_scores": dict(Counter(null_scores)),
        "null_held_out_replays": dict(Counter(null_replay_pairs)),
        "inclusive_tail": tail,
        "lead": bool(held_changes and matched and tail <= .05),
        "seconds_before_write": time.monotonic() - started,
    }
    write_json(RESULTS / "PRIMARY.json", result)
    print(json.dumps({key: value for key, value in result.items() if key != "held_out_window"}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("self-check", "train", "score"))
    parser.add_argument("--utc")
    args = parser.parse_args()
    if args.stage == "self-check":
        print(json.dumps(positive_control()))
    else:
        if not args.utc:
            parser.error("--utc from date -u is required")
        {"train": train, "score": score}[args.stage](args.utc)
