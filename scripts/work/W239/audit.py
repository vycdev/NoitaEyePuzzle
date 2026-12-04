"""Literal pupil-cell contradiction certificates and source null audit."""

import itertools
import json
from collections import Counter

from replay import physical_replay
from screen import JSON, NAMES, RESULTS, ROOT_WORD, digest, literal_words, load_csv, write_json


EXACT_FILES = ("main.json", "across_words.json")


def equal_positions(sequence):
    return {
        (left, right) for left, right in itertools.combinations(range(len(sequence)), 2)
        if sequence[left] == sequence[right]
    }


def audit_null_sources(original, reports):
    primary, across = (report["nulls"] for report in reports)
    assert len(primary) == len(across) == 399
    literal_adjacencies = tuple(
        {(left, right) for left, right in equal_positions("".join(quote)) if right - left == 1}
        for quote in original
    )
    signatures = set()
    for first, second in zip(primary, across):
        assert first["source"] == second["source"]
        two_lines = tuple(tuple(words) for words in first["source"])
        signatures.add(two_lines)
        for kind, (source, shuffled) in enumerate(zip(original, two_lines)):
            assert len(source) == len(shuffled)
            for i, (word, alternative) in enumerate(zip(source, shuffled)):
                fixed = 4 if i == ROOT_WORD[kind] else 0
                assert word[:fixed] == alternative[:fixed]
                assert Counter(word[fixed:]) == Counter(alternative[fixed:])
                assert all(left != right for left, right in zip(alternative, alternative[1:]))
            ordered = "".join(shuffled)
            actual_adjacencies = {(a, b) for a, b in equal_positions(ordered) if b - a == 1}
            assert actual_adjacencies == literal_adjacencies[kind]
        a, b = map("".join, two_lines)
        assert sum(letter in set(a) for letter in b) == 18
    return {"audited": len(primary), "distinct": len(signatures)}


def certificate(body_data, site, word, bad_pair):
    panel_id, start = site
    key = NAMES[panel_id]
    details = []
    for index in bad_pair:
        raw = start + index + 1
        cell = body_data[key]["trigrams"][raw]
        assert cell["index"] == raw
        details.append({
            "source_offset": index, "letter": word[index], "body_offset": raw - 1,
            "value": cell["value"], "raw_offset": raw, "row_pair": cell["row_pair"],
            "pupils": cell["coordinates"],
        })
    x, y = details
    label = "repeated-letter split" if x["letter"] == y["letter"] else "different-letters collision"
    return {"body": key, "start": start, "kind": label, "cells": details}


def attest(panels, body_data, report):
    expected, = report["eye"]
    normalized = next(iter(report["modes"].values()))
    details = []
    for quote_id, quote in enumerate(normalized):
        word = quote["letters"]
        same_letters = equal_positions(word)
        checked = 0
        contradictions = []
        verified_solo = []
        for panel_id, panel in enumerate(panels):
            for start in panel.starts:
                glyphs = panel.values[start:start + len(word)]
                if len(glyphs) != len(word):
                    continue
                checked += 1
                where = (panel_id, start)
                mismatch = same_letters.symmetric_difference(equal_positions(glyphs))
                if mismatch:
                    witness = (3, 4) if (3, 4) in mismatch and word[3:5] == "SS" else min(mismatch)
                    contradictions.append(certificate(body_data, where, word, witness))
                else:
                    verified_solo.append([panel_id, start])
        assert checked == len(expected["menu"][quote_id])
        assert verified_solo == expected["solos"][quote_id]
        details.append({
            "quote": quote_id,
            "examined": checked,
            "exact": verified_solo,
            "witness_kinds": dict(Counter(x["kind"] for x in contradictions)),
            "first_word_break_witnesses": sum([x["source_offset"] for x in row["cells"]] == [3, 4]
                                              and row["kind"] == "repeated-letter split" for row in contradictions),
            "contradictions": contradictions,
        })
    return details


def main():
    original, _ = literal_words()
    reports = [json.loads((RESULTS / name).read_text(encoding="utf-8")) for name in EXACT_FILES]
    panels, csv_rows = load_csv()
    physical_replay(panels, csv_rows)
    body_data = json.loads(JSON.read_text(encoding="utf-8"))["messages"]
    audit = {report["stage"]: attest(panels, body_data, report) for report in reports}
    nulls = audit_null_sources(original, reports)
    write_json("certificates.json", {
        "reports": {name: digest(RESULTS / name) for name in EXACT_FILES},
        "null_sources": nulls,
        "certificates": audit,
    })
    print(json.dumps({
        "audited_nulls": nulls,
        "placements": {mode: [p["examined"] for p in evidence] for mode, evidence in audit.items()},
        "word_break_witnesses": audit["main"][0]["first_word_break_witnesses"],
    }))


if __name__ == "__main__":
    main()
