"""Synthetic controls for W091 framing and the frozen literal gear replay."""

import csv
from copy import deepcopy
from io import StringIO
import json

from framing import LENGTHS, NAMES, extract_geometry, packet_from_inputs, require, verify_replay


def digits(value):
    return [value // 25, value // 5 % 5, value % 5]


def fixture_panel(values):
    rows = []
    for start in range(0, len(values), 14):
        tile_values = values[start:start + 14]
        top, bottom = [], []
        for index, value in enumerate(tile_values):
            a, b, c = digits(value)
            if index % 2 == 0:
                top.extend((a, b))
                bottom.append(c)
            else:
                bottom.extend((b, a))
                top.append(c)
        rows.extend((top, bottom))
    return {"rows": rows, "values": values,
            "rendered_stream": "".join("".join(map(str, row)) + "5" for row in rows)}


def require_rejection(check, fragment):
    try:
        check()
    except ValueError as error:
        require(fragment in str(error), f"Wrong rejection: {error}")
    else:
        raise ValueError(f"Failed to reject control: {fragment}")


def run_controls(replay):
    require(extract_geometry(["012", "340", "24", "3"]) == [8, 22, 73], "Literal orientation fixture differs")
    # This chart has gaps but still includes the conventional body-leading value.
    chart = [value for value in range(125) if value % 3 != 1]
    ranks = [[chart.index(66)] + [(i + 11 * body) % 83 for i in range(length - 1)]
             for body, length in enumerate(LENGTHS)]
    raw = [[124 - i] + [chart[rank] for rank in body] for i, body in enumerate(ranks)]
    messages = {name: fixture_panel(row) for name, row in zip(NAMES, raw)}
    stream = StringIO(newline="")
    writer = csv.writer(stream)
    writer.writerow(["message", "index", "digits_base5", "value"])
    for name in reversed(NAMES):
        for index, value in reversed(list(enumerate(messages[name]["values"]))):
            writer.writerow([name, index, "".join(map(str, digits(value))), value])
    packet, got_chart, observed, panels = packet_from_inputs(
        stream.getvalue().encode(), json.dumps({"row_delimiter": 5, "messages": messages}).encode())
    require(packet["ciphertext"] == ranks and got_chart == chart and observed == raw, "Synthetic packet differs")

    for phase in range(17):
        key = phase, 41, 29
        inverse = pow(key[1], -1, 83)
        encoded = []
        for expected in ranks:
            offset = 0
            text = []
            for position, rank in enumerate(expected):
                text.append(replay.CHART[inverse * (rank - key[2] - offset) % 83])
                offset += replay.STEPS[(phase + position) % 17]
            encoded.append(replay.encode("".join(text), key))
        require(encoded == ranks, f"Streaming control differs at phase {phase}")
        verify_replay(encoded, chart, raw, panels)

    changed_rank = deepcopy(ranks)
    changed_rank[0][0] = (changed_rank[0][0] + 1) % 83
    require_rejection(lambda: verify_replay(changed_rank, chart, raw, panels), "encoded values disagree")
    changed_glyph = deepcopy(panels)
    changed_glyph[0]["rows"][0][0] = (changed_glyph[0]["rows"][0][0] + 1) % 5
    require_rejection(lambda: verify_replay(ranks, chart, raw, changed_glyph), "reconstructed physical rows differ")
    require_rejection(lambda: verify_replay([body[1:] for body in ranks], chart, raw, panels), "wrong body lengths")
    return {"literal_orientation_values": 3, "gear_phases": 17, "replayed_fixture_bodies": 153,
            "rejected_corruptions": ["changed rank", "changed physical glyph", "extra trim"]}
