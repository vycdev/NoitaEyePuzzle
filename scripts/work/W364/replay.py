"""Rebuild physical trigrams and certify W364 by equality comparisons."""

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
JSON_INPUT = ROOT / "data/derived/messages.json"
ORDER = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
# The only equal unordered pairs are slots (1, 6) and (2, 7).
SLOTS = (0, 1, 2, 3, 4, 5, 1, 2)


def physical_bodies():
    messages = json.loads(JSON_INPUT.read_text(encoding="utf-8"))["messages"]
    bodies = []
    for engine_id, panel in enumerate(ORDER):
        long_name = {"E": "east", "W": "west"}[panel[0]] + panel[1]
        message = messages[long_name]
        assert message["engine_id"] == engine_id
        rows = message["rendered_stream"].split("5")
        assert rows.pop() == ""
        assert len(rows) % 2 == 0
        assert [list(map(int, row)) for row in rows] == message["rows"]
        replayed = []
        for row in range(0, len(rows), 2):
            top, bottom = rows[row:row + 2]
            for col in range(0, max(len(top), len(bottom)), 3):
                shapes = (
                    ("up", ((row, col), (row, col + 1), (row + 1, col))),
                    ("down", ((row + 1, col + 2), (row + 1, col + 1), (row, col + 2))),
                )
                for direction, points in shapes:
                    digits = [rows[r][c] for r, c in points if c < len(rows[r])]
                    if not digits:
                        continue
                    assert len(digits) == 3 and set(digits) <= set("01234")
                    expected = message["trigrams"][len(replayed)]
                    value = int("".join(digits), 5)
                    assert expected["type"] == direction and expected["value"] == value
                    assert expected["coordinates"] == list(map(list, points))
                    assert expected["digits"] == list(map(int, digits))
                    replayed.append(value)
        assert replayed == message["values"]
        assert replayed[1] == 66 and len(replayed) >= 58
        bodies.append(tuple(replayed[1:]))
    return tuple(bodies)


def location(panel, offset):
    round_no, slot = divmod(offset, 8)
    return {"panel": ORDER[panel], "round": round_no, "slot": slot,
            "body_cell": offset + 1, "raw_index": offset + 2}


def paired_values(panels, offsets, shifted):
    return [
        (SLOTS[offset % 8], shifted[panel][offset], location(panel, offset))
        for panel in panels for offset in offsets
    ]


def pair_conflict(cells):
    """Return the earliest prefix contradicted by any explicit equality pair."""
    for i, (letter, rank, here) in enumerate(cells):
        previous = cells[:i]
        for earlier_letter, earlier_rank, before in previous:
            if letter == earlier_letter and rank != earlier_rank:
                return {"kind": "forward", "prior": before, "current": here}
        for earlier_letter, earlier_rank, before in previous:
            if letter != earlier_letter and rank == earlier_rank:
                return {"kind": "inverse", "prior": before, "current": here}
    return None


def forecast_conflict(shifted, panel, first_offset, anchor):
    for offset in range(first_offset, 56):
        slot = SLOTS[offset % 8]
        if shifted[panel][offset] != shifted[anchor][slot]:
            return {"kind": "forward", "prior": location(anchor, slot),
                    "current": location(panel, offset)}
    return None


def replay_setting(shifted, scope):
    training = {}
    if scope == "common":
        first = pair_conflict(paired_values(range(3), range(16), shifted))
        if first:
            return [], first, None, {}
    else:
        for panel in range(9):
            training[panel] = pair_conflict(paired_values((panel,), range(16), shifted))

    forecast, accepted = {}, []
    for panel in range(9):
        failed = training.get(panel)
        missed = None
        if not failed:
            anchor = 0 if scope == "common" else panel
            offset = 0 if scope == "common" and panel >= 3 else 16
            missed = forecast_conflict(shifted, panel, offset, anchor)
            if not missed:
                accepted.append(ORDER[panel])
        forecast[ORDER[panel]] = {"training": failed, "forecast": missed}
    first_training = next((w for w in training.values() if w), None)
    first_forecast = next((r["forecast"] for r in forecast.values() if r["forecast"]), None)
    return accepted, first_training, first_forecast, forecast


def verify(bodies, labels, computed):
    """Verify every setting, including failure stages and specific witnesses."""
    unshifted = [tuple(labels.index(glyph) for glyph in body[1:57]) for body in bodies]
    word_conflicts = []
    for panel in range(9):
        for offset in range(0, 56, 8):
            word = paired_values((panel,), range(offset, offset + 8), unshifted)
            word_conflicts.append({
                "start": location(panel, offset), "unshifted_ranks": unshifted[panel][offset:offset + 8],
                "first_conflict": pair_conflict(word),
            })
    for slope in (0, 1, 9):
        shifted = [
            tuple((rank + (83 - slope) * (i // 8)) % 83 for i, rank in enumerate(body))
            for body in unshifted
        ]
        for scope in ("common", "local"):
            record = computed[slope, scope]
            independently = replay_setting(shifted, scope)
            saved = tuple(record[key] for key in ("predicted_columns", "first_training_conflict",
                                                   "first_forecast_conflict", "columns"))
            assert independently == saved, (slope, scope, independently, saved)
    return word_conflicts
