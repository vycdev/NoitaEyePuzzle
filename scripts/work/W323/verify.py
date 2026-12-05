"""Independent unpruned sorted-block oracle and native digit replay for W323."""
import csv
import hashlib
import itertools
import json
import re
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path
from random import Random

from conditional import ConditionalShuffle

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W323"
DERIVED = ROOT / "data/derived"
PANEL_KEYS = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
PANEL_NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
GROUPS = (("E1", "W1", "E2"), ("W2",), ("E3", "E4", "W4", "E5"), ("W3",))
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"


def oracle(word, width):
    starts = range(0, len(word), width)
    normalized = [sorted(word[start:start + width]) for start in starts]
    if normalized.count(normalized[0]) != len(normalized):
        return "unequal"
    first = word[:width]
    if all(word[start:start + width] == first for start in starts):
        return "literal"
    return "reordered"


def direct(word):
    return [(width, oracle(word, width)) for width in range(len(word) // 2, 0, -1)
            if len(word) % width == 0]


def qualified_short_strings():
    from screen import census

    totals = {}
    for q, max_length in ((2, 12), (3, 9)):
        stats = defaultdict(int)
        for length in range(max_length + 1):
            for word in itertools.product(range(q), repeat=length):
                stats["words"] += 1
                expected = direct(word)
                got = census(word)[2]
                assert [width for width, _ in expected] == [row["width"] for row in got]
                stats["widths"] += len(expected)
                for (width, outcome), row in zip(expected, got):
                    if outcome == "unequal":
                        assert row["status"] in ("gcd", "block_mismatch")
                    else:
                        assert outcome == row["status"]
                        stats[outcome] += 1
        totals[f"alphabet{q}"] = dict(stats)
    return totals


def read_physical_bodies():
    """Reconstruct geometry from the delimited native stream, with no stored ranks."""
    payload = json.loads((DERIVED / "messages.json").read_text())
    assert payload["row_delimiter"] == 5
    with (DERIVED / "trigrams.csv").open(newline="") as handle:
        csv_rows = defaultdict(list)
        for item in csv.DictReader(handle):
            csv_rows[item["message"]].append(item)
    bodies = {}
    audit = {}
    for panel, key in zip(PANEL_NAMES, PANEL_KEYS):
        record = payload["messages"][key]
        lines = record["rendered_stream"].split("5")
        assert lines.pop() == ""
        assert len(lines) % 2 == 0
        assert [list(map(int, row)) for row in lines] == record["rows"]

        values = []
        all_cells = set()
        row_pairs = 0
        for upper in range(0, len(lines), 2):
            lower = upper + 1
            row_pairs += 1
            pair = {}
            for column in range(max(len(lines[upper]), len(lines[lower]))):
                tile, col = divmod(column, 3)
                for row in (upper, lower):
                    if column >= len(lines[row]):
                        continue
                    down = col == 2 or (row == lower and col == 1)
                    if down:
                        slot = {(lower, 2): 0, (lower, 1): 1, (upper, 2): 2}[row, col]
                    else:
                        slot = {(upper, 0): 0, (upper, 1): 1, (lower, 0): 2}[row, col]
                    digit = lines[row][column]
                    assert digit in "01234"
                    pair.setdefault((tile, down), {})[slot] = digit
                    all_cells.add((row, column))
            for (_, down), slots in sorted(pair.items()):
                assert sorted(slots) == [0, 1, 2]
                digits = "".join(slots[position] for position in range(3))
                value = int(digits, 5)
                index = len(values)
                values.append(value)
                companion = csv_rows[key][index]
                assert (companion["index"], companion["row_pair"], companion["type"],
                        companion["digits_base5"], companion["value"]) == (
                            str(index), str(upper // 2), "down" if down else "up", digits, str(value))
        assert len(values) == len(csv_rows[key]) and values == record["values"]
        assert len(all_cells) == 3 * len(values) == sum(map(len, lines))
        bodies[panel] = values[1:]
        audit[panel] = {"digits": len(all_cells), "raw_cells": len(values), "row_pairs": row_pairs,
                        "first_kept_glyph": values[1]}
    return bodies, audit


def annotated_eye_spans(bodies):
    spans = {}
    for panel, word in bodies.items():
        spans[f"{panel}:body"] = (panel, 0, len(word))
        spans[f"{panel}:suffix24"] = (panel, 24, len(word))
    in_table = False
    for line in ATLAS.read_text().splitlines():
        if line == "## Passage table":
            in_table = True
        elif in_table and line.startswith("## "):
            break
        if not in_table or not line.startswith("| P"):
            continue
        _, name, coordinates, _, length, *_ = [cell.strip() for cell in line.split("|")]
        for side, leg in zip("ab", coordinates.split(" / ")):
            panel, interval = leg.split(" ")
            lo, hi = map(int, re.findall(r"\d+", interval))
            assert 0 <= lo < hi <= len(bodies[panel]) and hi - lo == int(length)
            spans[name + side] = panel, lo, hi
    assert {name for name in spans if ":" not in name} == {
        f"P{number:02}{side}" for number in range(1, 19) for side in "ab"
    }
    return spans


def verify_menu(word, rows):
    actual = direct(word)
    assert [row["width"] for row in rows] == [width for width, _ in actual]
    labels = set(word)
    for (width, outcome), row in zip(actual, rows):
        k = len(word) // width
        assert row["k"] == k
        exact = outcome != "unequal"
        possible = all(word.count(symbol) % k == 0 for symbol in labels)
        expected = "block_mismatch" if possible else "gcd"
        if exact:
            assert possible
            expected = outcome
            blocks = row["blocks"]
            assert list(itertools.chain.from_iterable(blocks)) == list(word)
            assert len(blocks) == k and all(len(block) == width for block in blocks)
            assert all(sorted(block) == sorted(blocks[0]) for block in blocks)
        elif possible:
            target = sorted(label for label in labels for _ in range(word.count(label) // k))
            bad = [i for i in range(k) if sorted(word[i * width:(i + 1) * width]) != target]
            assert bad and bad == row["mismatching_blocks"]
        assert row["status"] == expected
    return actual


def verify_offsets(word, offsets):
    assert len(offsets) == len(word)
    for start, expected in enumerate(offsets):
        rotated = word[start:] + word[:start]
        got = [[width, kind] for width, kind in direct(rotated) if kind != "unequal"]
        assert got == expected


def verifynull(word, bank, seed, method):
    assert bank["draws"] == 399 and bank["seed"] == seed
    assert bank["sampler"] == method
    rng = Random(seed)
    source = sorted(word)
    dist = defaultdict(int)
    width_counts = defaultdict(int)
    attempts = 0
    identities = 0
    sampler = ConditionalShuffle(word) if method == "conditioned" else None
    for _ in range(bank["draws"]):
        if sampler is not None:
            sample, count = sampler.draw(rng)
            attempts += count
        else:
            for _ in range(100_000):
                sample = source[:]
                rng.shuffle(sample)
                attempts += 1
                if all(a != b for a, b in zip(sample[1:], sample)):
                    break
            else:
                raise TimeoutError("no valid shuffle during replay")
        assert sorted(sample) == source and all(a != b for a, b in zip(sample[1:], sample))
        identities += sample == word
        literal, reordered = 0, 0
        for width, state in direct(sample):
            if state == "literal":
                literal += 1
            elif state == "reordered":
                reordered += 1
            else:
                continue
            width_counts[width, state] += 1
        dist[literal, reordered] += 1
    assert attempts == bank["proposals"] and identities == bank["identity_draws"]
    assert dict(dist) == {(l, r): count for l, r, count in bank["scores"]}
    assert dict(width_counts) == {(width, kind): count
                                  for width, kind, count in bank["width_frequencies"]}


def verify_plants():
    controls = json.loads((RESULTS / "plants.json").read_text())
    assert {(row["k"], row["width"]) for row in controls} == set(
        itertools.product((2, 3, 4, 5, 6, 8), (5, 7, 12, 19))
    )
    tests = 0
    offsets = 0
    for row in controls:
        pos, near = row["positive"], row["near"]
        k, width = row["k"], row["width"]
        i, j = row["exchange"]
        assert i < width and j >= (k - 1) * width and pos[i] != pos[j]
        assert [a for a in range(len(pos)) if pos[a] != near[a]] == [i, j]
        assert near[i] == pos[j] and near[j] == pos[i]
        assert sorted(near) == sorted(pos)
        for name, word in (("positive", pos), ("near", near)):
            assert all(a != b for a, b in zip(word, word[1:] + word[:1]))
            replay = verify_menu(word, row[f"{name}_menu"])
            actual = {w for w, kind in replay if kind == "reordered"}
            assert all(kind != "literal" for _, kind in replay)
            expect = {w for w in range(width, len(word), width) if len(word) % w == 0}
            assert actual == (expect if name == "positive" else set())
            verify_offsets(word, row[f"{name}_offsets"])
            tests += len(replay)
            offsets += len(word)
        verifynull(pos, row["null"], f"W323|plant-null|{k}|{width}", "conditioned")
    return {"pairs": len(controls), "widths": tests, "offsets": offsets,
            "shuffle_draws": 399 * len(controls)}


def verify_eyes():
    receipt = json.loads((RESULTS / "eye.json").read_text())
    for name, sha in receipt["sha256"].items():
        assert name in {"data/derived/trigrams.csv", str(ATLAS.relative_to(ROOT))}
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == sha
    bodies, digit_audit = read_physical_bodies()
    spans = annotated_eye_spans(bodies)
    assert spans.keys() == receipt["spans"].keys()
    pair_matches = {(a, b) for a, b in itertools.combinations(PANEL_NAMES, 2)
                    if bodies[a][:9] == bodies[b][:9]}
    assert pair_matches == {pair for group in GROUPS for pair in itertools.combinations(group, 2)}
    tests = 0
    body_menus = {}
    for name, (panel, lo, hi) in spans.items():
        word = bodies[panel][lo:hi]
        row = receipt["spans"][name]
        assert (panel, lo, hi) == (row["panel"], row["lo"], row["hi"])
        counts = [word.count(glyph) for glyph in sorted(set(word))]
        assert row["histogram"] == [[glyph, word.count(glyph)] for glyph in sorted(set(word))]
        g = max(divisor for divisor in range(1, min(counts) + 1)
                if all(count % divisor == 0 for count in counts))
        assert row["gcd"] == g
        direct_menu = verify_menu(word, row["menu"])
        tests += len(direct_menu)
        score = sum(kind == "reordered" for _, kind in direct_menu)
        verifynull(word, row["null"], f"W323|eye-null|{name}", "shuffle_rejection")
        ge = sum(count for _, r, count in row["null"]["scores"] if r >= score)
        assert row["null_ge_observed"] == ge and row["tail_numerator"] == ge + 1
        assert row["bonferroni_numerator"] == min(400, 54 * (ge + 1))
        if any(kind != "unequal" for _, kind in direct_menu):
            verify_offsets(word, row["offsets"])
        else:
            assert row["offsets"] is None
        if name.endswith(":body"):
            body_menus[panel] = {
                "length": {w for w, _ in direct_menu},
                "gcd": {w for w, _ in direct_menu if g % (len(word) // w) == 0},
                "balanced": {w for w, kind in direct_menu if kind != "unequal"},
                "reordered": {w for w, kind in direct_menu if kind == "reordered"},
            }
    assert len(receipt["body_intersections"]) == 5
    for panels, row in zip((PANEL_NAMES, *GROUPS), receipt["body_intersections"]):
        assert tuple(row["panels"]) == panels
        for kind in ("length", "gcd", "balanced", "reordered"):
            expected = sorted(w for w in body_menus[panels[0]][kind]
                              if all(w in body_menus[panel][kind] for panel in panels[1:]))
            assert row[kind] == expected
    return {"spans": len(spans), "widths": tests, "shuffle_draws": len(spans) * 399,
            "digit_audit": digit_audit}


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def main():
    start = utc()
    t0 = time.perf_counter()
    if sys.argv[1:] == ["--tiny"]:
        data = {"tiny": qualified_short_strings()}
        output = "tiny.json"
    elif not sys.argv[1:]:
        data = {"plants": verify_plants(), "eyes": verify_eyes(),
                "sha256_json": hashlib.sha256((DERIVED / "messages.json").read_bytes()).hexdigest()}
        output = "replay.json"
    else:
        raise SystemExit("use --tiny for synthetic-only qualification or no arguments for replay")
    data.update(utc_start=start, utc_end=utc(), seconds=time.perf_counter() - t0)
    (RESULTS / output).write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps(data))


if __name__ == "__main__":
    main()
