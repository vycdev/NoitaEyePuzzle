"""Verify the posted row/column strings and compare their canonical-anchor ceilings."""

import hashlib
import json
import re
import unicodedata
from itertools import zip_longest

from replay import ORDER, OUT, ROOT

PUBLIC = ROOT / "generated/work_W362"
WEST_REPLY = "3mqpcczwexs2k"
EAST_REPLY = "3mqpcczwgwc2k"
EAST_COLUMNS = "3mqpcczwju22k"
PUPIL_DIGITS = str.maketrans("•↑→↓←", "01234")


def thread_posts(thread):
    post = thread["post"]
    yield post["uri"].rsplit("/", 1)[-1], post
    for reply in thread.get("replies", []):
        yield from thread_posts(reply)


def read_posted_rows(text, prefix_empty=False):
    directions = re.findall(r"(?m)^[•↑→↓←]+$", text)
    digits = re.findall(r"(?m)^[0-4]+$", text)
    assert directions and [line.translate(PUPIL_DIGITS) for line in directions] == digits
    if prefix_empty:
        assert "(Nothing)" in text
        return ["", *digits]
    return digits


def raw_columns(strings):
    return ["".join(col) for col in zip_longest(*strings, fillvalue=".")]


def hex_values(columns):
    return [int(col.replace(".", "0"), 16) for col in columns]


def compare_to_eye(posted, replay, extracted):
    report = {}
    for side, strings in posted.items():
        names = [name for name in ORDER if name.startswith(side)]
        assert len(names) == len(strings)
        for name, text in zip(names, strings):
            certified = replay["strings"][name]
            row = extracted["panels"][name]
            assert row["output"] == certified
            down_matches = [anchor for anchor in row["down_tips"]
                            if anchor["index"] and anchor["value"] == row["marker"]]
            any_shape = len(row["later_match_indices"])
            report[name] = {
                "posted": text,
                "frozen": certified,
                "all_later_canonical_matches": any_shape,
                "later_down_tip_matches": len(down_matches),
                "real_fourths": len(certified),
                "posted_exceeds_any_shape_anchor_ceiling": len(text) > any_shape,
                "later_down_tip_without_fourth": [anchor["index"] for anchor in down_matches
                                                  if anchor["fourth"] is None],
                "position_differences": [
                    [position, source, answer]
                    for position, (source, answer) in enumerate(zip_longest(text, certified))
                    if source != answer
                ],
            }
    return report


def main():
    inputs = {path: (PUBLIC / path).read_bytes() for path in
              ("quiznos_thread.json", "quiznos_followup.json", "eyedrops_audit.txt")}
    posts = dict(thread_posts(json.loads(inputs["quiznos_thread.json"])["thread"]))
    followup = json.loads(inputs["quiznos_followup.json"])["thread"]["post"]
    west = posts[WEST_REPLY]["record"]["text"]
    east = posts[EAST_REPLY]["record"]["text"]
    east_columns_note = posts[EAST_COLUMNS]["record"]["text"]
    posted = {"east": read_posted_rows(east, prefix_empty=True), "west": read_posted_rows(west)}
    column_text = {side: raw_columns(rows) for side, rows in posted.items()}
    codepoints = {side: hex_values(cols) for side, cols in column_text.items()}

    written_west = re.search(r"vertically (\d{4}), (\d{4}), (\d{4})", west)
    assert [int(number, 16) for number in written_west.groups()] == codepoints["west"]
    assert all(chr(value) in west for value in codepoints["west"][:2])
    assert codepoints["west"][-1] == ord(unicodedata.lookup("END OF TRANSMISSION"))
    assert codepoints["west"][-1] != ord(unicodedata.lookup("END OF TEXT"))

    written_east = re.search(r"Vertical unicode again (\d{4})", east_columns_note)
    assert int(written_east[1], 16) == codepoints["east"][0]
    east_characters = [chr(value) for value in codepoints["east"]]
    assert east_characters[0] in east_columns_note
    assert "".join(east_characters[2:]) in east_columns_note
    assert east_characters[1] not in east_columns_note
    assert unicodedata.name(east_characters[1]) == "SYMBOL FOR END OF TRANSMISSION"

    replay = json.loads((OUT / "replay.json").read_text())
    extracted = json.loads((OUT / "extraction.json").read_text())
    report = compare_to_eye(posted, replay, extracted)
    output = {
        "inputs_sha256": {path: hashlib.sha256(data).hexdigest() for path, data in inputs.items()},
        "posts": {id_: {"uri": post["uri"], "cid": post["cid"]} for id_, post in posts.items()},
        "followup": {"uri": followup["uri"], "cid": followup["cid"]},
        "posted_rows": posted,
        "column_display": column_text,
        "zero_padded_hex_columns": {side: [col.replace(".", "0") for col in cols]
                                    for side, cols in column_text.items()},
        "codepoints": {side: [f"U+{value:04X}" for value in values]
                       for side, values in codepoints.items()},
        "west_named_control": "U+0004 END OF TRANSMISSION",
        "east_unmentioned_column": "U+2404 SYMBOL FOR END OF TRANSMISSION",
        "panels": {name: report[name] for name in ORDER},
    }
    (OUT / "source_audit.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: output[key] for key in
                      ("column_display", "codepoints", "west_named_control", "east_unmentioned_column")},
                     indent=2))
    for name in ORDER:
        panel = report[name]
        print(name, panel["frozen"] or "(empty)", panel["posted"] or "(empty)",
              panel["all_later_canonical_matches"],
              panel["later_down_tip_matches"], panel["real_fourths"])


if __name__ == "__main__":
    main()
