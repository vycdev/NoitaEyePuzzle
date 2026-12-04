"""Independently verify atlas coordinates, equality constraints, and forecasts."""
from collections import defaultdict
from itertools import combinations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
MESSAGES = ROOT / "data/derived/messages.json"
SOURCES = (
    "mi si nun ma nal le saat toi työn ti tuo ne lan jo ke hen".split(),
    "se mi nun ma nal le saat toi työn ti tuo ne lan jo ke hen".split(),
)


def atlas_legs():
    table = ATLAS.read_text(encoding="utf-8").split("## Passage table")[1].split(
        "## Context termination table"
    )[0]
    entries = []
    for line in table.splitlines():
        if not line.startswith("| P"):
            continue
        _, identifier, bodies, difference, width, *_ = [field.strip() for field in line.split("|")]
        assert identifier == "P%02d" % (len(entries) + 1)
        pair = []
        for field in bodies.split(" / "):
            name, interval = field.split()
            lo, hi = map(int, interval.strip("[)").split(","))
            assert hi - lo == int(width)
            pair.append((name, lo))
        assert pair[1][1] - pair[0][1] == int(difference)
        entries.append(tuple(pair))
    assert len(entries) == 18
    return entries


def physical_bodies():
    """Sort pupil contributions by triangle ID and digit lane."""
    messages = json.loads(MESSAGES.read_text(encoding="utf-8"))["messages"]
    bodies = {}
    lane_by_row_and_col = (
        ((0, 0), (0, 1), (1, 2)),  # Upper row
        ((0, 2), (1, 1), (1, 0)),  # Lower row
    )
    for name, message in messages.items():
        name = name[0].upper() + name[-1]
        grouped = defaultdict(dict)
        for row, orientations in enumerate(message["rows"]):
            pair, row_side = divmod(row, 2)
            for column, pupil in enumerate(orientations):
                block, within_block = divmod(column, 3)
                kind, lane = lane_by_row_and_col[row_side][within_block]
                assert lane not in grouped[pair, block, kind]
                grouped[pair, block, kind][lane] = ((row, column), pupil)
        decoded = []
        for key in sorted(grouped):
            lanes = grouped[key]
            assert set(lanes) == {0, 1, 2}
            coordinates, digits = zip(*(lanes[index] for index in range(3)))
            base_five = "".join(map(str, digits))
            rank = int(base_five, 5)
            stored = message["trigrams"][len(decoded)]
            assert stored["coordinates"] == [list(pair) for pair in coordinates]
            assert stored["digits"] == list(digits) and stored["value"] == rank
            decoded.append((coordinates, base_five, rank))
        assert [cell[-1] for cell in decoded] == message["values"]
        bodies[name] = tuple(decoded[1:])
    return bodies


def token_at(setting, leg, offset):
    return SOURCES[setting.assignment ^ leg][offset]


def coordinates(setting, windows, leg, offset):
    panel, start = setting.legs[leg]
    raw = windows[panel, start][offset]
    chart = raw if setting.law == "raw" else (raw + 83 - (start + offset) % 83) % 83
    return token_at(setting, leg, offset), chart


def first_obstruction(cells):
    """Compare every pair of occurrences, without constructing a chart."""
    for k, (leg, offset, token, rank) in enumerate(cells):
        forward = [(other_leg, other_offset)
                   for other_leg, other_offset, other_token, other_rank in cells[:k]
                   if other_token == token and other_rank != rank]
        inverse = [(other_leg, other_offset)
                   for other_leg, other_offset, other_token, other_rank in cells[:k]
                   if other_token != token and other_rank == rank]
        if forward:
            return "forward", forward[0], (leg, offset)
        if inverse:
            return "inverse", inverse[0], (leg, offset)
    return None


def grade(setting, windows):
    cells = tuple(
        tuple((leg, offset, *coordinates(setting, windows, leg, offset))
              for offset in range(16))
        for leg in range(2)
    )
    first, second = cells
    head = first[:8] + second[:8]
    conflict = first_obstruction(head)
    if conflict:
        return "head", conflict, ()
    supplied = head + first[8:12]
    conflict = first_obstruction(supplied)
    if conflict:
        return "supply", conflict, ()
    predictions = tuple(
        (1, index, token, earlier_rank, rank)
        for _, index, token, rank in second[8:]
        for _, _, earlier, earlier_rank in supplied if earlier == token
    )
    conflict = first_obstruction(supplied + second[8:] + first[12:])
    if conflict:
        return "destination", conflict, predictions

    for leg, group in enumerate(cells):
        panel, start = setting.legs[leg]
        for _, offset, token, rank in group:
            assert SOURCES[setting.assignment ^ leg][offset] == token
            inverse_rank = (rank + start + offset) % 83 if setting.law == "minus_index" else rank
            assert inverse_rank == windows[panel, start][offset]
    return "exact", None, predictions


def matching(pairs):
    return max(
        size for size in range(5)
        if any(len({body for edge in combo for body in edge}) == 2 * size
               for combo in combinations(pairs, size))
    )


def verify_plant(setting, windows, charts, target):
    for leg, chart in enumerate(charts):
        assert len(chart) == len(set(chart.values())) == 17
        for offset in range(16):
            token, chart_key = coordinates(setting, windows, leg, offset)
            assert chart[token] == chart_key
    if target is not None:
        assert {token for token in charts[0] if charts[0][token] != charts[1][token]} == {
            SOURCES[0][target + 8]
        }


def verify_shuffle(observed, shuffled):
    assert observed.keys() == shuffled.keys()
    for window, after in zip(observed.values(), shuffled.values()):
        assert window[:8] == after[:8] and sorted(window[8:]) == sorted(after[8:])


def eye_record(setting, result, physical):
    stage, conflict, predictions = result
    windows = {(panel, start): tuple(trigram[-1] for trigram in physical[panel][start:start + 16])
               for panel, start in setting.legs}

    def cell(leg, offset, token, chart_rank):
        panel, start = setting.legs[leg]
        points, base_five, rank = physical[panel][start + offset]
        reverse_rank = (chart_rank + start + offset) % 83 if setting.law == "minus_index" else chart_rank
        return {
            "panel": panel, "body_index": start + offset, "trigram_index": start + offset + 1,
            "token": token, "chart_rank": chart_rank, "observed_rank": rank,
            "predicted_rank": reverse_rank, "pupils": points, "digits": base_five,
        }

    witnesses = []
    for leg, offset, token, expected, seen in predictions:
        replayed = cell(leg, offset, token, seen)
        assert replayed["predicted_rank"] == replayed["observed_rank"]
        witnesses.append(cell(leg, offset, token, expected))
    obstruction = None
    if conflict:
        kind, previous, current = conflict
        earlier, later = [cell(leg, offset, *coordinates(setting, windows, leg, offset))
                          for leg, offset in (previous, current)]
        assert all(entry["observed_rank"] == entry["predicted_rank"] for entry in (earlier, later))
        assert (earlier["token"] == later["token"]) == (kind == "forward")
        assert (earlier["chart_rank"] == later["chart_rank"]) == (kind == "inverse")
        obstruction = {"kind": kind, "earlier": earlier, "later": later}
    if stage == "exact":
        source_by_position = {
            (leg, offset): token for leg in range(2)
            for offset, token in enumerate(SOURCES[setting.assignment ^ leg])
        }
        for leg in range(2):
            for offset, token in enumerate(SOURCES[setting.assignment ^ leg]):
                anchor = next(position for position, unit in source_by_position.items() if unit == token)
                chart_rank = coordinates(setting, windows, *anchor)[1]
                reemitted = cell(leg, offset, token, chart_rank)
                high, rest = divmod(reemitted["predicted_rank"], 25)
                middle, low = divmod(rest, 5)
                assert f"{high}{middle}{low}" == reemitted["digits"]

    return {"passage": setting.passage, "legs": setting.legs,
            "displacement": setting.displacement, "assignment": setting.assignment,
            "law": setting.law, "stage": stage, "first_conflict": obstruction,
            "forecast": witnesses}
