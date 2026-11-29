"""Recount the committed nine-message glyph transcription and check framing."""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "data/derived/trigrams.csv"
JSON_PATH = ROOT / "data/derived/messages.json"
ORDER = tuple(
    f"{side}{number}" for number in range(1, 6) for side in ("east", "west")
    if (side, number) != ("west", 5)
)


def published_sheet():
    rows = {name: [] for name in ORDER}
    with CSV_PATH.open(newline="") as source:
        for row in csv.DictReader(source):
            series = rows[row["message"]]
            if int(row["index"]) != len(series):
                raise ValueError("Nonconsecutive glyph index")
            value = int(row["value"])
            if int(row["digits_base5"], 5) != value:
                raise ValueError("Base-five digits disagree with the glyph label")
            series.append(value)
    return rows


def bodies(sheet):
    return {name: row[1:] for name, row in sheet.items()}


def recount(sheet):
    body = bodies(sheet)
    return {
        "raw_lengths": {name: len(row) for name, row in sheet.items()},
        "body_lengths": {name: len(row) for name, row in body.items()},
        "frames": {name: row[0] for name, row in sheet.items()},
        "raw_cells": sum(map(len, sheet.values())),
        "body_cells": sum(map(len, body.values())),
        "distinct_raw_labels": len({glyph for row in sheet.values() for glyph in row}),
        "distinct_body_labels": len({glyph for row in body.values() for glyph in row}),
        "body_pair_count": sum(max(0, len(row) - 1) for row in body.values()),
        "body_repeat_count": sum(
            left == right for row in body.values() for left, right in zip(row, row[1:])
        ),
    }


def matches(summary, lengths, labels, repeats):
    return (
        list(summary["body_lengths"].values()) == lengths
        and summary["distinct_body_labels"] == labels
        and summary["body_repeat_count"] == repeats
    )


def main():
    positive = recount({"A": [0, 0, 1, 2], "B": [7, 2, 1]})
    negative = recount({"A": [0, 0, 0, 2], "B": [7, 2, 1]})
    assert matches(positive, [3, 2], 3, 0)
    assert not matches(negative, [3, 2], 3, 0)
    sheet = published_sheet()
    other = json.loads(JSON_PATH.read_text())["messages"]
    source_agrees = all(sheet[name] == other[name]["values"] for name in ORDER)
    result = recount(sheet)
    expected_lengths = [98, 102, 117, 101, 136, 123, 118, 119, 113]
    # The historical length vector and dimensions are graded individually.
    aligned = dict(
        lengths=list(result["body_lengths"].values()) == expected_lengths,
        nine_messages=len(sheet) == 9,
        body_cells=result["body_cells"] == 1027,
        body_labels=result["distinct_body_labels"] == 83,
        adjacent_pairs=result["body_pair_count"] == 1018,
        zero_doubles=result["body_repeat_count"] == 0,
        companion_table=source_agrees,
    )
    print(json.dumps({
        "synthetic": {"satisfying": positive, "violating": negative},
        "inputs": {
            str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (CSV_PATH, JSON_PATH)
        },
        "published": result,
        "expected_body_lengths": expected_lengths,
        "checks": aligned,
        "verdict": "AGREE" if all(aligned.values()) else "DISAGREE",
    }, indent=2))


if __name__ == "__main__":
    main()
