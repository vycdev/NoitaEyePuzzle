#!/usr/bin/env python3
"""Replay W095's fixed clauses and same-chart transfers with whole-menu controls."""

from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter
import unicodedata

ROOT = Path(__file__).resolve().parents[3]
for directory in ("scripts", "scripts/work/W001", "scripts/work/W014", "scripts/work/W053"):
    sys.path.insert(0, str(ROOT / directory))

from corpus import triangles
from replay_hermetic_cribs import compare_pairs
from replay_rank_template import BODY_NAMES, CSV_NAMES, injective, load_eyes
from stock_name_crib import fit

NOTE = ROOT / "notes/work/WORK_W095.md"
OUT = ROOT / "results/work/W095/screen.json"
STARTS = (0, 1, 4, 8, 19, 23, 24)
ARMS = ("spaced", "joined")
SEED = 20261203095
N_SHUFFLES = 199
GAME = {
    "game-loon": "KESKIKESÄN KUIKKA LENTELI SUON YLLÄ",
    "game-eggs": "VESILINTU MUNI KOLME MUNAA",
}
BOOKS = {
    "Crawford": (
        "english_pg5186",
        ("RUNE I.", "RUNE II."),
        {
            "duck": ("Ere a beauteous duck descending,",),
            "nest": (
                "Raised her shoulders out of water,",
                "Raised her knees above the ocean,",
                "That the duck might build her dwelling,",
            ),
            "eggs": (
                "Six, the golden eggs she lays there,",
                "Then a seventh, an egg of iron;",
            ),
        },
    ),
    "Finnish": (
        "finnish_pg7000",
        ("Ensimmäinen runo", "Toinen runo"),
        {
            "duck": ("Tuli sotka, suora lintu;",),
            "nest": (
                "nosti polvea merestä,",
                "lapaluuta lainehesta",
                "sotkalle pesän sijaksi,",
            ),
            "eggs": (
                "kuusi kultaista munoa,",
                "rautamunan seitsemännen.",
            ),
        },
    ),
}


@dataclass(frozen=True)
class Unit:
    name: str
    group: str
    text: str


@dataclass(frozen=True)
class Window:
    unit: Unit
    arm: str
    text: str
    body: str
    start: int
    glyphs: tuple

    @property
    def split(self):
        return 2 * len(self.text) // 3

    @property
    def key(self):
        return self.unit.name, self.arm, self.body, self.start


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def normalize(text):
    return unicodedata.normalize("NFC", unicodedata.normalize("NFC", text).upper())


def load_sources():
    units = [Unit(name, "game", normalize(quote)) for name, quote in GAME.items()]
    provenance = {}
    for edition, (suffix, markers, snippets) in BOOKS.items():
        path = ROOT / f"data/reference_texts/kalevala_{suffix}.txt"
        raw = path.read_bytes()
        lines = [line.strip() for line in raw.decode("utf-8-sig").splitlines()]
        head, end = (lines.index(marker) for marker in markers)
        for label, snippet in snippets.items():
            n = len(snippet)
            positions = [i for i in range(head + 1, end - n + 1) if tuple(lines[i:i+n]) == snippet]
            assert len(positions) == 1, (edition, label, positions)
            name = f"{edition}-{label}"
            letters = "".join(c for c in normalize(" ".join(snippet)) if c.isalpha() or c == " ")
            units.append(Unit(name, edition, letters))
            first_line = positions[0] + 1
            provenance[name] = {
                "path": str(path.relative_to(ROOT)), "sha256": sha256(raw).hexdigest(),
                "lines_1_based": list(range(first_line, first_line + n)), "verbatim_lines": snippet,
            }
    assert len(units) == 8
    return units, provenance


def shuffle_units(units, rng):
    shuffled = []
    for unit in units:
        letters = list(unit.text.replace(" ", ""))
        rng.shuffle(letters)
        order = iter(letters)
        text = "".join(char if char == " " else next(order) for char in unit.text)
        assert Counter(text) == Counter(unit.text)
        shuffled.append(Unit(unit.name, unit.group, text))
    return shuffled


def forms(unit):
    return zip(ARMS, (unit.text, unit.text.replace(" ", "")))


def local(window):
    text, glyphs, split = window.text, window.glyphs, window.split
    chart = fit(text[:split], glyphs[:split])
    seen = set(text[:split])
    eligible = [i for i in range(split, len(text)) if text[i] != " " and text[i] in seen]
    eligible_spaces = [i for i in range(split, len(text)) if text[i] == " " and " " in seen]
    if chart is None:
        return None, None, eligible, None, eligible_spaces, None
    correct = [i for i in eligible if chart[text[i]] == glyphs[i]]
    correct_spaces = [i for i in eligible_spaces if chart[" "] == glyphs[i]]
    full = fit(text[split:], glyphs[split:], chart)
    if full is not None:
        reverse = {glyph: char for char, glyph in full.items()}
        assert tuple(full[char] for char in text) == glyphs
        assert "".join(reverse[glyph] for glyph in glyphs) == text
    return chart, full, eligible, correct, eligible_spaces, correct_spaces


def replay_local(window, outcome):
    """Check symbol relations and suffix predictions without constructing a chart."""
    chart, full, eligible, correct, eligible_spaces, correct_spaces = outcome
    text, glyphs, split = window.text, window.glyphs, window.split
    pairs = list(zip(text, glyphs))
    prefix = set(pairs[:split])
    assert injective(prefix) == (chart is not None)
    assert injective(set(pairs)) == (full is not None)
    repeated = [(i, text.index(char)) for i, char in enumerate(text) if i >= split]
    expected = [i for i, first in repeated if first < split and text[i] != " "]
    spaces = [i for i, first in repeated if first < split and text[i] == " "]
    assert eligible == expected and eligible_spaces == spaces
    if chart is not None:
        assert correct == [i for i, first in repeated if i in expected and glyphs[i] == glyphs[first]]
        assert correct_spaces == [i for i, first in repeated if i in spaces and glyphs[i] == glyphs[first]]


def transfer(origin, target, outcome):
    chart, full = outcome[:2]
    predictions = [(char, glyph) for char, glyph in zip(target.text, target.glyphs)
                   if char != " " and char in chart]
    predicted = bool(predictions) and all(chart[char] == glyph for char, glyph in predictions)
    shared = fit(target.text, target.glyphs, full) is not None
    prefix_covers_all = all(char in chart for char in target.text)

    # Independent route using the union of the exact equations and first occurrences.
    equations = set(zip(origin.text, origin.glyphs)) | set(zip(target.text, target.glyphs))
    assert shared == injective(equations)
    first_positions = [origin.text.find(char) for char in target.text]
    letter_pairs = [(i, j) for i, j in enumerate(first_positions)
                    if 0 <= j < origin.split and target.text[i] != " "]
    assert predicted == (bool(letter_pairs)
                         and all(target.glyphs[i] == origin.glyphs[j] for i, j in letter_pairs))
    assert prefix_covers_all == all(0 <= j < origin.split for j in first_positions)
    return predicted and shared, len(predictions), prefix_covers_all


def qualifier(outcome):
    _, full, eligible, correct, _, _ = outcome
    return full is not None and len(eligible) >= 3 and eligible == correct


def screen(bodies, units, detailed=False):
    totals = Counter()
    by_form = {}
    accepted, details = [], []
    for unit in units:
        for arm, text in forms(unit):
            subtotal = by_form[f"{unit.name}/{arm}"] = Counter()
            for body, start in product(bodies, STARTS):
                subtotal["nominal"] += 1
                glyphs = bodies[body][start:start+len(text)]
                if len(glyphs) != len(text):
                    subtotal["overhang"] += 1
                    continue
                window = Window(unit, arm, text, body, start, glyphs)
                outcome = local(window)
                replay_local(window, outcome)
                chart, full, eligible, correct, spaces, space_correct = outcome
                subtotal["valid"] += 1
                subtotal["training_fits"] += chart is not None
                subtotal["exact"] += full is not None
                subtotal["qualifying_origins"] += qualifier(outcome)
                if full is not None:
                    accepted.append((window, outcome))
                if detailed:
                    conflict = compare_pairs(text, glyphs)
                    assert (conflict["disagreements"] == 0) == (full is not None)
                    details.append({
                        "row": window.key, "glyphs": glyphs, "split": window.split,
                        "training_fit": chart is not None, "exact": full is not None,
                        "eligible_letters": eligible, "correct_letters": correct,
                        "eligible_spaces": spaces, "correct_spaces": space_correct,
                        **conflict,
                    })
            totals.update(subtotal)
    transfers = []
    considered = 0
    for origin, outcome in accepted:
        if not qualifier(outcome):
            continue
        for target, _ in accepted:
            if (origin.body == target.body or origin.arm != target.arm
                    or origin.unit.group != target.unit.group):
                continue
            considered += 1
            passes, predictions, full = transfer(origin, target, outcome)
            if passes:
                transfers.append({
                    "origin": origin.key, "destination": target.key,
                    "prefix_letter_predictions": predictions, "prefix_covers_destination": full,
                })
    totals["transfer_comparisons"] = considered
    totals["transfers"] = len(transfers)
    return dict(totals), by_form, details, transfers


def controls(units):
    rng = random.Random(SEED + 1)
    results = []
    for unit in units:
        for arm, text in forms(unit):
            letters = sorted(set(text))
            draws = rng.sample(range(83), 2 * len(letters) + 1)
            key = dict(zip(letters, draws[:len(letters)]))
            other = dict(zip(letters, draws[len(letters):-1]))
            glyphs = tuple(key[char] for char in text)
            window = Window(unit, arm, text, "E1", 0, glyphs)
            outcome = local(window)
            replay_local(window, outcome)
            assert outcome[1] == key and outcome[2] == outcome[3] and outcome[4] == outcome[5]
            assert compare_pairs(text, glyphs)["disagreements"] == 0
            same = Window(unit, arm, text, "W1", 4, glyphs)
            different = Window(unit, arm, text, "E2", 8, tuple(other[char] for char in text))
            for destination in (same, different):
                replay_local(destination, local(destination))
                assert local(destination)[1] is not None
            assert transfer(window, same, outcome)[0]
            assert not transfer(window, different, outcome)[0]

            counts = Counter(text)
            right = next(i for i, char in enumerate(text) if char != " " and counts[char] == 2
                         and text.index(char) < i)
            left = text.index(text[right])
            damaged = list(glyphs)
            damaged[right] = draws[-1]
            negative = Window(unit, arm, text, "E1", 0, tuple(damaged))
            wrong = local(negative)
            replay_local(negative, wrong)
            witness = compare_pairs(text, damaged)
            assert wrong[1] is None and witness["disagreements"] == 1
            assert witness["first_conflict"] == [left, right]
            results.append({
                "form": (unit.name, arm), "length": len(text), "split": window.split,
                "heldout_letters": outcome[2], "heldout_spaces": outcome[4],
                "origin_eligible": qualifier(outcome), "single_split": [left, right],
                "same_chart_compatible": True, "disjoint_chart_compatible": False,
            })

    unique = Unit("reverse-conflict", "fixture", "ABCD")
    reversed_conflict = Window(unique, "joined", unique.text, "E1", 0, (0, 1, 2, 1))
    outcome = local(reversed_conflict)
    replay_local(reversed_conflict, outcome)
    result = compare_pairs(unique.text, reversed_conflict.glyphs)
    assert outcome[1] is None and result["distinct_char_repeated_glyph"] == result["disagreements"] == 1
    assert result["first_conflict"] == [1, 3]
    assert all(row["origin_eligible"] for row in results if row["form"][0].startswith("game-"))
    return {"forms": results, "reverse_conflict": result}


def load_panels():
    json_path, csv_path = (ROOT / "data/derived" / name for name in ("messages.json", "trigrams.csv"))
    raw_json, raw_csv = json_path.read_bytes(), csv_path.read_bytes()
    messages = json.loads(raw_json)["messages"]
    bodies = load_eyes(raw_csv)
    for name, csv_name in zip(BODY_NAMES, CSV_NAMES):
        panel = messages[csv_name]
        rebuilt = triangles(panel["rows"])
        assert rebuilt == panel["trigrams"]
        assert [row["value"] for row in rebuilt] == panel["values"]
        assert tuple(panel["values"][1:]) == bodies[name]
    return bodies, {path.name: sha256(raw).hexdigest()
                    for path, raw in ((json_path, raw_json), (csv_path, raw_csv))}


def score_packet(bodies, units, detailed=False):
    return {
        label: screen(bodies, [unit for unit in units if (unit.group == "game") == game], detailed)
        for label, game in (("primary", True), ("contrast", False))
    }


def main():
    start_time, started = perf_counter(), utc()
    units, sources = load_sources()
    planted = controls(units)
    if sys.argv[1:] == ["--controls"]:
        print(json.dumps(planted, ensure_ascii=False))
        return
    assert not sys.argv[1:]
    protocol = NOTE.read_text(encoding="utf-8").split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("\n## ", 1)[0].strip()
    protocol = sha256(protocol.encode()).hexdigest()
    bodies, eye_hashes = load_panels()
    observed = score_packet(bodies, units, detailed=True)
    rng = random.Random(SEED)
    null_draws = []
    for _ in range(N_SHUFFLES):
        shuffled = shuffle_units(units, rng)
        scored = score_packet(bodies, shuffled)
        null_draws.append({
            "joined_sources": {unit.name: unit.text.replace(" ", "") for unit in shuffled},
            **{menu: value[0] for menu, value in scored.items()},
        })
    menus = {}
    for menu, (totals, by_form, details, transfers) in observed.items():
        count = totals["transfers"]
        ge = sum(draw[menu]["transfers"] >= count for draw in null_draws)
        menus[menu] = {
            "totals": totals, "by_form": by_form, "valid_rows": details, "transfers": transfers,
            "inclusive_tail": {"at_least_observed": ge, "numerator": 1 + ge, "denominator": 200},
        }
    receipt = {
        "started_utc": started, "finished_utc": utc(),
        "elapsed_seconds_before_write": perf_counter() - start_time,
        "protocol_sha256": protocol, "script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "stated_inputs_sha256": eye_hashes, "body_lengths": {k: len(v) for k, v in bodies.items()},
        "source_units": [unit.__dict__ for unit in units], "book_provenance": sources,
        "settings": {"starts": STARTS, "arms": ARMS, "seed": SEED, "null_draws": N_SHUFFLES},
        "controls": planted, "menus": menus, "null_draws": null_draws,
    }
    OUT.write_text(json.dumps(receipt, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({
        "started_utc": started, "finished_utc": receipt["finished_utc"],
        "elapsed_seconds": receipt["elapsed_seconds_before_write"],
        "receipt_bytes": OUT.stat().st_size,
        "observed": {key: obj["totals"] for key, obj in menus.items()},
    }, indent=2))


if __name__ == "__main__":
    main()
