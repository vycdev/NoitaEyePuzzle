"""Recheck novel placements and every sparse-crib ambiguity certificate."""

from collections import Counter, defaultdict
from itertools import accumulate

import followup_replay
import prepare
import source_audit as independent

GENERATED = prepare.GENERATED
RESULTS = prepare.RESULTS


def occupied_before(edition):
    busy = defaultdict(list)
    cohorts = (("primary", "seal.json"), ("open", "open_seal.json"), ("menu", "menu_seal.json"),
               ("prediction", "prediction_seal.json"), ("alphabet", "alphabet_seal.json"))
    for cohort, seal in cohorts:
        if cohort == "alphabet" and edition != "EN":
            continue
        _, data = followup_replay.checked(cohort, edition, seal)
        for packet in data["packets"]:
            if packet.get("arm", "units") != "units":
                continue
            for window in packet["windows"]:
                rune, start, stop, _, _ = window["location"]
                assert independent.disjoint(rune, start, stop, busy)
                busy[rune].append((start, stop))
    return busy


def novelty(edition):
    public, answer = followup_replay.checked("novel", edition, "novel_seal.json")
    text = (prepare.ROOT / prepare.CORPUS[edition]).read_text(encoding="utf-8-sig")
    verse = prepare.independent_verse(edition, text)
    if edition == "EN":
        verse, alphabet = followup_replay.full_alphabet_verse(text, verse)
    else:
        alphabet = prepare.ALPHABET[edition]
    units = followup_replay.independent_full_inventory(verse, alphabet)
    assert units == public["units"] == answer["units"]
    _, catalog = independent.independent_menu(verse, units)
    menus = [("".join(parts), loc, parts) for loc, parts in catalog]
    busy = occupied_before(edition)
    tested = known = 0
    censuses = []
    for packet in answer["packets"]:
        if packet["arm"] != "units":
            continue
        random = independent.seeded("primary", edition, packet["case"], "source")
        texts = []
        for i, window in enumerate(packet["windows"]):
            admissible = []
            forbidden = {t[j:j + 8] for t in texts for j in range(len(t) - 7)}
            for source, loc, pieces in menus:
                rune, start, stop, _, _ = loc
                if not independent.disjoint(rune, start, stop, busy):
                    continue
                if i < 6 or not any(source[j:j + 8] in forbidden for j in range(len(source) - 7)):
                    admissible.append((source, loc, pieces))
            if i >= 6:
                censuses.append(len(admissible))
                tested += 1
            sequence, loc, pieces = admissible[random.randrange(len(admissible))]
            assert loc == window["location"] and pieces == window["blocks"]
            rune, start, stop, _, _ = loc
            busy[rune].append((start, stop))
            texts.append(sequence)
            known += 1
    assert censuses == public["selection_counts"]
    return dict(known_locations=known, disjoint_holdouts=tested,
                eligibility=[min(censuses), max(censuses)])


def ambiguity():
    summary = prepare.read(RESULTS / "ambiguity.json")
    path = GENERATED / "ambiguity_witnesses.json"
    assert prepare.sha(path.read_bytes()) == summary["witness_sha"]
    contents = prepare.read(path)
    report = {}
    for edition, proofs in contents["editions"].items():
        book = prepare.read(GENERATED / f"open_{edition}_input.json")
        cases = {packet["case"]: packet for packet in book["packets"] if packet["arm"] == "units"}
        checked = Counter()
        for proof in proofs:
            packet = cases[proof["case"]]
            windows = packet["windows"]
            actual = []
            for sample in proof["samples"]:
                chart = sample["chart"]
                assert len(chart) == len(set(chart)) == 83
                assert all(1 <= len(unit) <= 3 and set(unit) <= set(prepare.ALPHABET[edition]) for unit in chart)
                for window in windows[:2]:
                    assert "".join(chart[g] for g in window["glyphs"]) == window["source"]
                contexts = []
                for window in windows[6:]:
                    names = [chart[glyph] for glyph in window["glyphs"]]
                    letters = "".join(names)
                    assert len(letters) == window["length"]
                    offsets = list(accumulate(map(len, names), initial=0))
                    parsed = [letters[a:b] for a, b in zip(offsets, offsets[1:])]
                    assert [chart.index(unit) for unit in parsed] == window["glyphs"]
                    contexts += [letters[start:start + 8] for start in offsets[:-1]]
                assert contexts == sample["contexts"]
                actual.append(contexts)
                checked["full_charts"] += 1
            for evidence in proof["evidence"]:
                position = evidence["anchor"]
                selected = [actual[witness][position] for witness in evidence["witness"]]
                assert selected == evidence["value"]
                if evidence["reason"] == "short":
                    assert len(selected) == 1 and len(selected[0]) < 8
                else:
                    assert len(selected) == 2 and list(map(len, selected)) == [8, 8]
                    assert selected[0] != selected[1]
                checked["anchors"] += 1
            checked["packets"] += 1
        report[edition] = checked
    return report


def main():
    report = {edition: novelty(edition) for edition in prepare.ALPHABET}
    prepare.write(RESULTS / "closeout_replay.json", dict(time=prepare.utc(), novelty=report,
                                                        ambiguity=ambiguity()))


if __name__ == "__main__":
    main()
