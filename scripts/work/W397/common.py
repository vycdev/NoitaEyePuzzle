"""Fixed W397 sampling, pinned W372 components, and task-local paths."""

from bisect import bisect_right
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NOTE = ROOT / "notes/work/WORK_W397.md"
OUT = ROOT / "results/work/W397"
BULK = ROOT / "generated/work_W397/scratch"
SOURCE_PINS = {
    "EN": "e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017",
    "FI": "23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631",
}
ROOT_SEED = 20261205397

sys.path.insert(0, str(ROOT / "scripts/work/W372"))
import model

# W372's model adds W060 to the import path for its shared constants.
sys.path.insert(0, str(ROOT / "scripts/work/W372"))
import replay
import selector as w372_selector
import samples


def rng_for(*parts):
    return random.Random(int(model.digest(model.dumps(["W397", ROOT_SEED, *parts])), 16))


def checked_books():
    for language, path in model.SOURCES.items():
        assert model.pin(path)["sha256"] == SOURCE_PINS[language]
    books = samples.load_books()
    assert books == samples.audit_books()
    counts = samples.counts_for(books)
    assert counts == replay.recount(books)
    return books, counts


class Starts:
    """Give every start of the right length one index, across all runos."""

    def __init__(self, runos, band):
        self.bodies = {n: runos[n] for n in band}
        self.totals = {}
        for length in model.LENGTHS:
            limits = [0]
            for body in self.bodies.values():
                limits.append(limits[-1] + max(0, len(body) - length + 1))
            self.totals[length] = limits
        self.numbers = tuple(self.bodies)

    def draw(self, length, used, rng):
        limits = self.totals[length]
        for attempt in range(1, model.START_DRAWS + 1):
            index = rng.randrange(limits[-1])
            runo_index = bisect_right(limits, index) - 1
            number = self.numbers[runo_index]
            start = index - limits[runo_index]
            end = start + length
            if all(number != n or end <= lo or start >= hi for n, lo, hi in used):
                return [number, start, end], list(self.bodies[number][start:end]), attempt
        raise samples.Exhausted(f"No nonoverlapping natural draw for length {length}")


def plant(starts, seed, base=None):
    if base is None:
        base = rng_for(*seed, "base-key").choice(model.BASE_KEYS)
    rng = rng_for(*seed, "natural")
    for proposal in range(1, model.PACKET_DRAWS + 1):
        windows, plain, attempts = [], [], []
        for length in model.LENGTHS:
            window, body, draws = starts.draw(length, windows, rng)
            windows.append(window)
            plain.append(body)
            attempts.append(draws)
        heads = tuple(body[0] for body in plain)
        if len(set(heads)) < 3:
            continue
        wire = [model.encrypt(body, (*base, head)) for body, head in zip(plain, heads)]
        if samples.full(wire):
            model.packet_shape(wire)
            return {"key": [*base, *heads], "plain": plain, "wire": wire,
                    "windows": windows, "band": list(starts.numbers), "proposal": proposal,
                    "accepted_window_draws": attempts}
    raise samples.Exhausted("Distinct natural heads or full-palette proposal cap")


def check_plant(row, runos, language, used=None):
    assert tuple(row["key"][:3]) in model.BASE_KEYS
    assert len(set(row["key"][3:])) >= 3
    assert len(row["windows"]) == len(row["plain"]) == len(model.LENGTHS)
    assert 1 <= row["proposal"] <= model.PACKET_DRAWS
    assert len(row["accepted_window_draws"]) == len(model.LENGTHS)
    assert all(1 <= n <= model.START_DRAWS for n in row["accepted_window_draws"])
    if used is None:
        used = []
    actual = []
    for (number, lo, hi), length in zip(row["windows"], model.LENGTHS):
        assert number in row["band"] and 0 <= lo < hi <= len(runos[number])
        assert hi - lo == length
        assert all(number != n or hi <= start or lo >= end for n, start, end in used)
        used.append((number, lo, hi))
        actual.append(list(runos[number][lo:hi]))
    assert actual == row["plain"]
    assert row["key"][3:] == [body[0] for body in actual]
    assert all(max(body) < model.PALETTES[language] for body in actual)
    forward(row["wire"], actual, row["key"])


def forward(wire, text, key):
    """Literal chart lists give independent forward witnesses for every body."""
    assert tuple(key[:3]) in model.BASE_KEYS
    assert len(key) == 3 + len(model.LENGTHS)
    assert all(0 <= rank < len(model.ALPHABET) for body in text for rank in body)
    assert [body[0] for body in text] == list(key[3:])
    charts = replay.charts_for(model.RADIX)
    assert [replay.emit(body, (*key[:3], h), charts=charts)
            for body, h in zip(text, key[3:])] == wire
