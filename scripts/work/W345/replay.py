"""Independent physical reconstruction and positional-equality replay for W345."""

import itertools
import json
from pathlib import Path
import random
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[3]
PHYSICAL = ROOT / "data/derived/messages.json"
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, triangles


def source(raw):
    lines = raw.decode("utf-8-sig").splitlines()
    start = next(i for i, line in enumerate(lines) if line.strip() == "Ensimmäinen runo")
    end = next(i for i in range(start + 1, len(lines)) if lines[i].strip() == "Toinen runo")
    stanza = (
        "munasen alainen puoli",
        "alaiseksi maaemäksi,",
        "munasen yläinen puoli",
        "yläiseksi taivahaksi;",
    )
    locations = []
    for line in stanza:
        candidates = [i for i in range(start, end) if lines[i].strip() == line]
        assert len(candidates) == 1
        locations.append(candidates[0])
    assert locations == list(range(locations[0], locations[0] + 4))
    return (
        tuple(tuple("".join(c for c in unicodedata.normalize("NFC", word.upper())
                             if c.isalpha()) for word in lines[i].split()) for i in locations),
        tuple(i + 1 for i in locations),
    )


def normalize(words, arm):
    output = []
    for line in words:
        normalized = []
        for word in line:
            reduced = [
                letter for i, letter in enumerate(word)
                if arm == "exact" or i == 0 or letter != word[i - 1]
            ]
            normalized.append("".join(reduced))
        output.append(tuple(normalized))
    return tuple(output)


def physical_panels(physical_raw, csv_raw):
    # The canonical implementation verifies that every physical eye is used exactly once.
    data = json.loads(physical_raw)["messages"]
    result, csv_expected = {}, ["message,index,row_pair,type,digits_base5,value"]
    for name in NAMES:
        body = data[name]
        cells = triangles(body["rows"])
        assert cells == body["trigrams"]
        values = tuple(record["value"] for record in cells)
        assert values == tuple(body["values"]) and values[1] == 66
        row_starts = {}
        for record in cells:
            pair = record["row_pair"]
            index = record["index"]
            row_starts.setdefault(pair, index - 1)
            digits = "".join(str(digit) for digit in record["digits"])
            csv_expected.append(f"{name},{index},{pair},{record['type']},{digits},{values[index]}")
        result[name] = (values[1:], tuple(row_starts.values()))
    assert csv_expected == csv_raw.decode("utf-8").splitlines()
    return result


def same_partition(letters, symbols):
    assert len(letters) == len(symbols)
    return all((a == b) == (x == y) for (a, x), (b, y) in
               itertools.combinations(zip(letters, symbols), 2))


def source_nulls(words, count):
    rng = random.Random(2026120534599)
    for _ in range(count):
        result = []
        for i, line in enumerate(words):
            tokens = []
            for word in line:
                text = list(word)
                if i % 2:
                    for high in range(len(text) - 1, 0, -1):
                        low = rng.randrange(high + 1)
                        text[low], text[high] = text[high], text[low]
                tokens.append("".join(text))
            result.append(tuple(tokens))
        yield tuple(result)


def compare(panels, words, charts, observed):
    expected_settings = set(itertools.product(
        ("exact", "collapsed"), ("earth-east", "earth-west"), ("contiguous", "next-row")
    ))
    assert len(observed) == len(expected_settings)
    for result in observed:
        arm, assignment, placement = result["setting"]
        expected_settings.remove((arm, assignment, placement))
        source_lines = normalize(words, arm)
        layout, adjective_slices = [], []
        for side in ("east", "west"):
            earth = (side == "east") == (assignment == "earth-east")
            line = 0 if earth else 2
            head_words = source_lines[line]
            head = "".join(head_words)
            tail = "".join(source_lines[line + 1])
            panel = side + "1"
            stop = len(head) + 1
            start_tail = stop
            if placement == "next-row":
                start_tail = min((i for i in panels[panel].row_starts if i > len(head)), default=-1)
            layout.extend(((panel, "train", 1, head), (panel, "continuation", start_tail, tail),
                           (side + "2", "held_head", 1, head), (side + "3", "held_head", 1, head)))
            a = len(head_words[0])
            adjective_slices.extend((None, None, range(a, a + len(head_words[1])),
                                      range(a, a + len(head_words[1]))))
        tapes = []
        for (panel, role, start, text), actual in zip(layout, result["spans"]):
            values = panels[panel].values
            positions = range(start, start + len(text))
            tape = tuple(values[i] for i in positions) if start >= 1 and positions[-1] < len(values) else None
            assert actual == {"panel": panel, "role": role, "start": start, "text": text, "tape": tape}
            tapes.append(tape)
        assert len(tapes) == len(result["spans"]) == 8

        heads = (0, 4)
        head_fits = all(tapes[i] is not None for i in heads)
        head_letters = "".join(layout[i][3] for i in heads)
        head_symbols = tuple(itertools.chain.from_iterable(tapes[i] for i in heads)) if head_fits else ()
        trained = head_fits and same_partition(head_letters, head_symbols)
        trained_sequence = list(zip(head_letters, head_symbols)) if trained else []
        independently_frozen = dict(trained_sequence) if trained else None
        assert trained == result["trained"] and independently_frozen == charts[(arm, assignment)]

        eligible = all(tape is not None for tape in tapes)
        joint = False
        held = []
        if eligible and trained:
            for (panel, role, start, text), tape, adjective in zip(layout, tapes, adjective_slices):
                if role == "train":
                    continue
                predictions = []
                prediction_by_offset = {}
                for i, (letter, actual) in enumerate(zip(text, tape)):
                    expected = next((symbol for name, symbol in trained_sequence if name == letter), None)
                    if expected is not None:
                        predictions.append([start + i, letter, expected, actual])
                        prediction_by_offset[i] = expected
                held.append({"panel": panel, "role": role,
                             "correct": sum(expected == actual for _, _, expected, actual in predictions),
                             "predictions": predictions,
                             "adjective_exact": None if adjective is None else
                             all(prediction_by_offset.get(i) == tape[i] for i in adjective)})
            letters = "".join(item[3] for item in layout)
            symbols = tuple(itertools.chain.from_iterable(tapes))
            joint = same_partition(letters, symbols)
        qualifies = joint and all(
            row["predictions"] and row["correct"] == len(row["predictions"])
            and (row["correct"] >= 6 if row["role"] == "continuation" else row["adjective_exact"])
            for row in held
        )
        assert (eligible, joint, held, qualifies) == (
            result["eligible"], result["joint"], result["held"], result["qualifies"]
        )
    assert not expected_settings
