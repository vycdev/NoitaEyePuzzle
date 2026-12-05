"""Check the supplied c=p-k variant under the four fixed source address units."""

import argparse
from time import perf_counter

import replay
import supplement
import trial


TITLE = "### Follow-up — Subtract the key in the forward equation\n"


def frozen_state():
    text = trial.NOTE.read_text(encoding="utf-8")
    rules = text.split(TITLE, 1)[1].split("\n## ", 1)[0].strip()
    return {
        "rules_sha256": trial.digest(rules.encode()),
        "pins": [
            trial.pin(path) for path in [
                trial.ROOT / "scripts/work/W389/signed.py",
                trial.RESULT / "origins.json", trial.RESULT / "supplement_freeze.json",
            ]
        ],
    }


def signed_forward(text, rows, frame, chart, source, offsets):
    """Encrypt in orientation strips with the original, positive key letters."""
    slots = replay.slots_from_rows(rows)
    native = [frame] + [None] * len(text)
    for indices, start in zip(replay.groups(slots[1:]).values(), offsets):
        used = source[start:start + len(indices)]
        for i, key in zip(indices, used):
            char_rank = replay.PALETTE.index(text[i])
            native[i + 1] = chart[(char_rank - replay.LETTERS.index(key)) % 83]
    copy = [[None] * len(row) for row in rows]
    for (_, coordinates), value in zip(slots, native):
        for (r, c), digit in zip(coordinates, replay.unpack(value)):
            copy[r][c] = digit
    return copy, native


def all_declarations(origins):
    for kind in ("zero_based_letter", *origins["anchor_locations"]):
        for edition in trial.SOURCE:
            offsets = trial.OFFSETS
            if kind != "zero_based_letter":
                offsets = tuple(row["index"] for row in origins["anchor_locations"][kind][edition])
            for pair in (offsets, offsets[::-1]):
                yield kind, edition, pair


def decode(packets, inverse, reflected, offsets):
    return tuple(
        trial.decode(values[1:], sides[1:], inverse, reflected, offsets, "add")[0]
        for values, sides, _ in packets
    )


def verify(packets, texts, chart, source, offsets):
    checked = 0
    for text, (values, _, rows) in zip(texts, packets):
        generated, reranked = signed_forward(text, rows, values[0], chart, source, offsets)
        assert generated == rows and values == reranked
        checked += len(text)
    return checked


def qualify(books, negatives, menu):
    chart = list(range(83))
    inverse = dict(enumerate(chart))
    cells = 0
    for index, (_, edition, offsets) in enumerate(menu, start=1):
        for language in books:
            expected, packets, _ = zip(*[
                trial.plant_panel(negatives[edition], offsets, "add", 200 + index, language, panel, size)
                for panel, size in zip(trial.NAMES, trial.LENGTHS)
            ])
            matches = [
                number for number, (_, lang, pair) in enumerate(menu, start=1)
                if decode(packets, inverse, negatives[lang], pair) == expected
            ]
            assert matches == [index]
            cells += verify(packets, expected, chart, books[edition], offsets)
    return cells


def run():
    books, _, _ = trial.load_sources()
    negatives = {
        language: "".join(trial.ALPHABET[-trial.CHAR_RANKS[char] % 83] for char in book)
        for language, book in books.items()
    }
    menu = list(all_declarations(supplement.receipt("origins")))
    assert len(set(menu)) == 16
    planted_cells = qualify(books, negatives, menu)
    registered, packets, chart = trial.read_eye()
    primary = supplement.receipt("primary")
    assert list(map(trial.pin, (trial.CSV_PATH, trial.JSON_PATH))) == primary["inputs"]
    assert replay.verify_carriers(trial.CSV_PATH, registered) == (1036, 3108)
    inverse = {glyph: rank for rank, glyph in enumerate(chart)}
    tables = {
        lang: trial.likelihood_table([trial.CHAR_RANKS[c] for c in book]) for lang, book in books.items()
    }
    metadata, distinct = [], {}
    checked = 0
    for index, (unit, language, offsets) in enumerate(menu, start=1):
        texts = decode(packets, inverse, negatives[language], offsets)
        checked += verify(packets, texts, chart, books[language], offsets)
        row = {
            "declaration": index, "unit": unit, **trial.setting((language, offsets, "c=p-k")),
            "leading_character": texts[0][0], **trial.metrics(texts, tables),
        }
        metadata.append(row)
        distinct.setdefault(texts, []).append(index)
    transcripts = []
    for suffix, kind in enumerate(dict.fromkeys(row[0] for row in menu), start=1):
        index_set = {n for n, setting in enumerate(menu, start=1) if setting[0] == kind}
        slate = [
            (f"Subtract-key declarations {indices}", texts)
            for texts, indices in distinct.items() if indices[0] in index_set
        ]
        if slate:
            transcripts.append(trial.render_packets(trial.RESULT / f"signed_{suffix}_outputs.txt", slate))
    assert sum(len(indices) for indices in distinct.values()) == len(metadata)
    return {
        "synthetic_packets": 2 * len(menu), "synthetic_body_cells": planted_cells,
        "distinct_actual": len(distinct), "replayed_eye_body_cells": checked,
        "transcripts": transcripts, "menu": metadata,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "run"))
    stage = parser.parse_args().stage
    start = perf_counter()
    trial.verify_freeze()
    assert supplement.receipt("supplement_freeze") == supplement.frozen_state()
    if stage == "freeze":
        print(trial.write_json("signed_freeze.json", frozen_state()))
        return
    assert supplement.receipt("signed_freeze") == frozen_state()
    out = run()
    out["wall_seconds"] = perf_counter() - start
    print(trial.write_json("signed.json", out))


if __name__ == "__main__":
    main()
