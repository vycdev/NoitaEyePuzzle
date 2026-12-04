"""Independent source, geometry and encoder checks for W304."""

import csv
import json
import re
import unicodedata
from functools import lru_cache


def source_rings(path):
    rows = [
        row for row in path.read_text(encoding="utf-8").splitlines()
        if row.startswith("| F2213-55 |")
    ]
    assert len(rows) == 1
    title_list = rows[0].split("in order: ", 1)[1].split(', with "Amulet of Yendor"', 1)[0]
    titles = [
        re.sub(r" \(\d+[^)]*\)$", "", title.strip("*"))
        for title in title_list.split(", ")
    ]
    assert len(titles) == 14
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ " + "".join(
        chr(code) for code in range(33, 127) if code not in range(65, 91)
    )[:53]
    rings = []
    for title in titles:
        clean = re.sub("[^A-Z]", "", unicodedata.normalize("NFC", title).upper())
        stream = clean + alphabet
        rings.append("".join(char for i, char in enumerate(stream) if stream.index(char) == i))
    return titles, alphabet, tuple(rings)


def physical_bodies(json_path, csv_path, names):
    saved = json.loads(json_path.read_text(encoding="utf-8"))["messages"]
    assert set(saved) == set(names)
    physical = {}
    for name in names:
        panel = saved[name]
        lines = panel["rendered_stream"].split("5")
        assert lines.pop() == ""
        assert [[int(digit) for digit in line] for line in lines] == panel["rows"]
        assert len(lines) % 2 == 0
        triples = []
        for upper, lower in zip(lines[::2], lines[1::2]):
            assert abs(len(upper) - len(lower)) <= 1
            for col in range(0, max(len(upper), len(lower)), 3):
                top, bottom = upper[col:col + 3], lower[col:col + 3]
                if len(top) == len(bottom) == 3:
                    triples.extend((top[:2] + bottom[0], bottom[:0:-1] + top[2]))
                else:
                    assert len(top) == 2 and len(bottom) == 1
                    triples.append(top + bottom)
        assert 3 * len(triples) == sum(map(len, lines))
        assert all(re.fullmatch("[0-4]{3}", digits) for digits in triples)
        assert ["".join(map(str, item["digits"])) for item in panel["trigrams"]] == triples
        assert panel["values"] == [int(digits, 5) for digits in triples]
        physical[name] = triples

    counts = dict.fromkeys(names, 0)
    with csv_path.open(encoding="utf-8", newline="") as stream:
        for entry in csv.DictReader(stream):
            name, index = entry["message"], int(entry["index"])
            assert index == counts[name]
            assert physical[name][index] == entry["digits_base5"]
            assert int(physical[name][index], 5) == int(entry["value"])
            counts[name] += 1
    assert all(counts[name] == len(physical[name]) for name in names)
    return {name: [int(triple, 5) for triple in triples] for name, triples in physical.items()}


@lru_cache(maxsize=None)
def rotation_map(ring, step):
    step %= len(ring)
    return dict(zip(ring, ring[step:] + ring[:step]))


def encoder(text, rings, sign, growing, indicator, alphabet, chart):
    chart_labels = dict(zip(alphabet, chart))
    output = [66] if indicator else []
    for start in range(0, len(text), 14):
        lap = start // 14 + 1 if growing else 1
        for stage, char in enumerate(text[start:start + 14]):
            moved = rotation_map(rings[stage], sign * lap)[char]
            output.append(chart_labels[moved])
    return output
