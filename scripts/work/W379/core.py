"""Corpus framing and shared-chart tests for two fixed formulas."""

from __future__ import annotations

import csv
import json
import sys
from itertools import product
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[3]
CSV = ROOT / "data/derived/trigrams.csv"
JSON = ROOT / "data/derived/messages.json"
OUT = ROOT / "results/work/W379"
NOTE = ROOT / "notes/work/WORK_W379.md"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
INVOCATION = "BISMILLAH"
QUOTE = "ABD ALLAH WA WALIYYUHU".replace(" ", "")
ARMS = ("interposition", "juxtaposition")


class Triangle(NamedTuple):
    row_pair: int
    direction: str
    digits: tuple[int, ...]
    value: int


class Cell(NamedTuple):
    panel: int
    index: int
    letter: str
    glyph: int


class Site(NamedTuple):
    left: tuple[Cell, ...]
    quote: tuple[Cell, ...]
    right: tuple[Cell, ...]

    def tape(self):
        return tuple(sorted(self.left + self.quote + self.right, key=lambda cell: cell.index))


class Forecast(NamedTuple):
    training: Cell
    target: Cell


class Result(NamedTuple):
    training_clash: tuple[Cell, Cell] | None
    forecasts: tuple[Forecast, ...]
    full_clash: tuple[Cell, Cell] | None
    exact: bool
    named: int

    @property
    def qualifies(self):
        return self.exact and self.named >= 4


def csv_rows():
    by_panel = {name: [] for name in NAMES}
    with CSV.open(encoding="utf-8", newline="") as stream:
        for record in csv.DictReader(stream):
            panel = by_panel[record["message"]]
            assert int(record["index"]) == len(panel)
            digits = tuple(map(int, record["digits_base5"]))
            assert len(digits) == 3 and all(0 <= digit < 5 for digit in digits)
            a, b, c = digits
            value = int(record["value"])
            assert 25*a + 5*b + c == value
            panel.append(Triangle(int(record["row_pair"]), record["type"], digits, value))
    return tuple(tuple(by_panel[name]) for name in NAMES)


def physical_rows():
    sys.path.insert(0, str(ROOT / "scripts"))
    from corpus import NAMES as corpus_names
    from corpus import triangles

    messages = json.loads(JSON.read_text(encoding="utf-8"))["messages"]
    assert tuple(corpus_names) == NAMES
    rebuilt, coordinates = [], []
    for name in corpus_names:
        message = messages[name]
        cells = triangles(message["rows"])
        assert cells == message["trigrams"]
        assert [row["value"] for row in cells] == message["values"]
        rebuilt.append(tuple(Triangle(row["row_pair"], row["type"], tuple(row["digits"]),
                                      row["value"]) for row in cells))
        coordinates.append(tuple(tuple(map(tuple, row["coordinates"])) for row in cells))
    return tuple(rebuilt), tuple(coordinates)


def csv_starts(rows):
    starts = []
    for panel in rows:
        body = panel[1:]
        seam = next((i for i in range(2, 25) if body[i - 1].row_pair != body[i].row_pair), None)
        starts.append((0, 1) if seam is None else (0, 1, seam))
    return tuple(starts)


def physical_starts(rows):
    starts = []
    for panel in rows:
        first_by_pair = {}
        for i, cell in enumerate(panel[1:]):
            first_by_pair.setdefault(cell.row_pair, i)
        early = [i for i in first_by_pair.values() if 2 <= i <= 24]
        starts.append(tuple([0, 1] + ([min(early)] if early else [])))
    return tuple(starts)


def body_values(rows):
    return tuple(tuple(cell.value for cell in panel[1:]) for panel in rows)


def load():
    raw = csv_rows()
    physical, coordinates = physical_rows()
    assert raw == physical
    starts = csv_starts(raw)
    replay_starts = physical_starts(physical)
    assert starts == replay_starts
    bodies = body_values(raw)
    replay = tuple(tuple(a*25 + b*5 + c for _, _, (a, b, c), _ in panel[1:])
                   for panel in physical)
    assert bodies == replay and tuple(map(len, bodies)) == LENGTHS
    return raw, coordinates, bodies, replay, starts, replay_starts


def cells(bodies, panel, positions, letters):
    positions = tuple(positions)
    assert len(positions) == len(letters)
    body = bodies[panel]
    return tuple(Cell(panel, position, letter, body[position])
                 for position, letter in zip(positions, letters))


def site(bodies, panel, start, invocation, quote, arm, split=3):
    left_start = start
    right_start = start + split + (len(quote) if arm == "interposition" else 0)
    quote_start = start + (split if arm == "interposition" else len(invocation))
    return Site(
        cells(bodies, panel, range(left_start, left_start + split), invocation[:split]),
        cells(bodies, panel, range(quote_start, quote_start + len(quote)), quote),
        cells(bodies, panel, range(right_start, right_start + len(invocation) - split),
              invocation[split:]),
    )


def replay_site(bodies, panel, start, invocation, quote, arm, split=3):
    segments = (("left", invocation[:split]), ("right", invocation[split:]))
    if arm == "interposition":
        segments = segments[:1] + (("quote", quote),) + segments[1:]
    else:
        segments += (("quote", quote),)
    rows = {"left": [], "quote": [], "right": []}
    index = start
    for part, letters in segments:
        for letter in letters:
            rows[part].append(Cell(panel, index, letter, bodies[panel][index]))
            index += 1
    return Site(tuple(rows["left"]), tuple(rows["quote"]), tuple(rows["right"]))


def fit(equations):
    """Test a partial bijection, retaining prior equations for a contradiction."""
    by_letter, by_glyph = {}, {}
    for j, current in enumerate(equations):
        earlier_letter = by_letter.setdefault(current.letter, j)
        earlier_glyph = by_glyph.setdefault(current.glyph, j)
        if earlier_letter != earlier_glyph:
            return (equations[min(earlier_letter, earlier_glyph)], current), None
    return None, {letter: equations[index] for letter, index in by_letter.items()}


def equality_clash(equations):
    """Compare the equality partition via the independent first-occurrence route."""
    plaintext = tuple(cell.letter for cell in equations)
    ciphertext = tuple(cell.glyph for cell in equations)
    for j, (letter, glyph) in enumerate(zip(plaintext, ciphertext)):
        first_by_letter = plaintext.index(letter)
        first_by_glyph = ciphertext.index(glyph)
        if first_by_letter != first_by_glyph:
            return equations[min(first_by_letter, first_by_glyph)], equations[j]
    return None


def evaluate(plain, companion):
    training = plain.left + companion.left + companion.quote
    held = plain.right + companion.right
    clash, chart = fit(training)
    if clash:
        return Result(clash, (), None, False, 0)
    forecasts = tuple(Forecast(chart[cell.letter], cell) for cell in held if cell.letter in chart)
    full_clash, full_chart = fit(training + held)
    if full_chart is not None:
        assert all(full_chart[cell.letter].glyph == cell.glyph for cell in plain.tape() + companion.tape())
    companion_panel = companion.right[0].panel
    named = {
        guess.target.letter for guess in forecasts
        if guess.target.panel == companion_panel and guess.target.letter != "~"
        and guess.training.glyph == guess.target.glyph
    }
    return Result(None, forecasts, full_clash, full_chart is not None, len(named))


def replay_evaluate(plain, companion):
    source = plain.left + companion.left + companion.quote
    conflict = equality_clash(source)
    if conflict:
        return Result(conflict, (), None, False, 0)
    before = tuple(cell.letter for cell in source)
    forecasts, named = [], set()
    for held in (plain.right, companion.right):
        for target in held:
            if target.letter not in before:
                continue
            origin = source[before.index(target.letter)]
            forecasts.append(Forecast(origin, target))
            if held is companion.right and target.letter != "~" and origin.glyph == target.glyph:
                named.add(target.letter)
    combined = source + plain.right + companion.right
    conflict = equality_clash(combined)
    if not conflict:
        text = tuple(cell.letter for cell in combined)
        for span in (plain.tape(), companion.tape()):
            encoded = tuple(combined[text.index(cell.letter)].glyph for cell in span)
            assert encoded == tuple(cell.glyph for cell in span)
    return Result(None, tuple(forecasts), conflict, conflict is None, len(named))


def placements(starts):
    for p, q in product(range(len(starts)), repeat=2):
        if p != q:
            for a, b in product(starts[p], starts[q]):
                yield p, a, q, b


def menu(bodies, replay, starts, replay_starts, invocation, quote, split=3):
    keys = list(placements(starts))
    assert keys == [(p, a, q, b)
                    for p, left in enumerate(replay_starts)
                    for q, right in enumerate(replay_starts) if p != q
                    for a in left for b in right]
    sites = {
        (p, start, arm): site(bodies, p, start, invocation, "" if arm == "plain" else quote, arm, split)
        for p, choices in enumerate(starts) for start in choices for arm in ("plain",) + ARMS
    }
    other_sites = {
        (p, start, arm): replay_site(replay, p, start, invocation,
                                     "" if arm == "plain" else quote, arm, split)
        for p, choices in enumerate(replay_starts) for start in choices for arm in ("plain",) + ARMS
    }
    assert sites == other_sites
    local = {}
    for key, span in sites.items():
        local[key] = fit(span.tape())[0]
        assert local[key] == equality_clash(other_sites[key].tape())
    outcomes = {}
    for arm in ARMS:
        for p, a, q, b in keys:
            trial = (arm, p, a, q, b)
            outcome = evaluate(sites[p, a, "plain"], sites[q, b, arm])
            assert outcome == replay_evaluate(other_sites[p, a, "plain"], other_sites[q, b, arm])
            outcomes[trial] = outcome
    return local, outcomes


def summary(local, outcomes):
    return {
        arm: {
            "local_fit": sum(key[-1] == arm and clash is None for key, clash in local.items()),
            "local_tested": sum(key[-1] == arm for key in local),
            "pairs_tested": sum(key[0] == arm for key in outcomes),
            "training_fit": sum(key[0] == arm and result.training_clash is None
                                for key, result in outcomes.items()),
            "full_fit": sum(key[0] == arm and result.exact for key, result in outcomes.items()),
            "qualified": sum(key[0] == arm and result.qualifies for key, result in outcomes.items()),
        }
        for arm in ("plain",) + ARMS
    }


def score(outcomes):
    return sum(result.qualifies for result in outcomes.values())


def eye_records(local, outcomes, coordinates):
    def describe(cell):
        return [PANELS[cell.panel], cell.index, cell.letter, cell.glyph,
                coordinates[cell.panel][cell.index + 1]]

    def clash_record(clash):
        return [describe(cell) for cell in clash] if clash else None

    return {
        "local": [{"arm": arm, "panel": PANELS[p], "start": s, "clash": clash_record(clash)}
                  for (p, s, arm), clash in local.items()],
        "pairs": [
            {"arm": arm, "plain": [PANELS[p], a], "companion": [PANELS[q], b],
             "training_clash": clash_record(result.training_clash),
             "full_clash": clash_record(result.full_clash),
             "forecasts": [[describe(f.training), describe(f.target)] for f in result.forecasts],
             "exact": result.exact, "named": result.named}
            for (arm, p, a, q, b), result in outcomes.items()
        ],
    }
