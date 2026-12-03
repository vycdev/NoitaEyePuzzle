"""Replay the source placements, cipher, edits and calls without either scorer."""

import re
import time
import unicodedata
from collections import Counter, defaultdict
from itertools import combinations

from common import (
    ALPHABET, ARMS, CARRIER, CONTINUATION, CORE, CORPORA, EXCESSES, GENERATED, HALO,
    HERE, OUTER, RESULTS, SOURCE_WIDTH, STARTS, WARM, load, record, save, utc,
)


def book_index(language):
    lines = (HERE.parents[2] / CORPORA[language]).read_text(encoding="utf-8-sig").splitlines()
    lo, = [i for i, line in enumerate(lines) if line.startswith("*** START OF THE PROJECT GUTENBERG EBOOK ")]
    hi, = [i for i, line in enumerate(lines) if line.startswith("*** END OF THE PROJECT GUTENBERG EBOOK ")]
    verse = {}
    rune = 0
    title_next = False
    for raw in lines[lo + 1:hi]:
        line = unicodedata.normalize("NFC", unicodedata.normalize("NFC", raw).upper()).rstrip()
        if language == "EN":
            is_heading = re.fullmatch(r"RUNE [IVXL]+\.", line)
            if line == "EPILOGUE":
                break
        else:
            is_heading = re.fullmatch(r"(?:  |    )[" + ALPHABET + r"]+ RUNO", line)
        if is_heading:
            rune += 1
            verse[rune] = []
            title_next = language == "EN"
        elif rune:
            letters = "".join(symbol for symbol in line if symbol in ALPHABET)
            if letters and title_next:
                title_next = False
            elif letters:
                verse[rune].append(letters)
    assert rune == 50
    return {i: "".join(lines) for i, lines in verse.items()}


def literal_encrypt(text, chart):
    symbols = [ALPHABET.index(letter) for letter in "AA" + text]
    return [chart[letter, (symbols[i + 1] + 2 * symbols[i]) % 3] for i, letter in enumerate(text)]


def coordinates(kind, site, extent):
    """Walk the physical coordinates and consume the gap before pairing."""
    i = j = 0
    rows = []
    consumed = kind == "none"
    while max(i, j) < extent:
        if not consumed and i == j == site:
            i += int(kind in ("substitution", "deletion"))
            j += int(kind in ("substitution", "insertion"))
            consumed = True
        else:
            rows.append((i, j))
            i += 1
            j += 1
    return rows


def equal_partitions(rows):
    """One-to-one mapping iff both sides have the same partition."""
    return all((a == p) == (b == q) for (a, b), (p, q) in combinations(rows, 2))


def replay_score(packet, width, wanted):
    a, b = packet["bodies"]
    start_a, start_b = packet["starts"]
    end_a, end_b = start_a + CORE, start_b + CORE
    core = list(zip(a[start_a:end_a], b[start_b:end_b]))
    core_set = set(core)
    assert equal_partitions(core)
    expected_menu = [("none", None)] + [(kind, site) for kind in ARMS[:3] for site in range(HALO)]
    assert [(row["kind"], row["site"]) for row in wanted["rows"]] == expected_menu
    types = set()
    for (kind, at), row in zip(expected_menu, wanted["rows"]):
        pairs = coordinates(kind, at, HALO + width)
        edges = [(a[end_a + i], b[end_b + j]) for i, j in pairs]
        inner = [edge for (i, j), edge in zip(pairs, edges) if i < HALO and j < HALO]
        if not equal_partitions(core + inner):
            status, predictions = "inner_conflict", []
        elif not equal_partitions(core + edges):
            status, predictions = "outer_conflict", []
        else:
            predictions = [[end_a + i, end_b + j, x, y] for (i, j), (x, y) in zip(pairs, edges)
                           if min(i, j) >= HALO and (x, y) in core_set]
            status = "supported" if len({tuple(edge[2:]) for edge in predictions}) >= 2 else "too_few"
        assert (status, predictions) == (row["status"], row["arrows"])
        if status == "supported":
            types.add(kind)
    assert sorted(types) == wanted["types"]
    assert (next(iter(types)) if len(types) == 1 else None) == wanted["call"]


def source_key(language, excerpt):
    return language, excerpt["rune"], excerpt["offset"]


def verify_excerpt(language, excerpt, book, excerpts):
    lang, rune, offset = source_key(language, excerpt)
    assert 26 <= rune <= 50 and offset >= 0
    assert book[rune][offset:offset + SOURCE_WIDTH] == excerpt["text"]
    assert len(excerpt["text"]) == SOURCE_WIDTH
    if (lang, rune, offset) in excerpts:
        assert excerpts[lang, rune, offset] == excerpt["text"]
    excerpts[lang, rune, offset] = excerpt["text"]


def replay_case(packet, answer, oracle, book, excerpts):
    arm, language, density = answer["arm"], answer["language"], answer["density"]
    text = answer["source"]["text"]
    verify_excerpt(language, answer["source"], book, excerpts)
    alphabet = set("".join(book.values()))
    charts = [{(letter, phase): glyph for letter, phase, glyph in entries} for entries in answer["charts"]]
    assert all(set(table) == {(x, phase) for x in alphabet for phase in range(3)} for table in charts)
    assert all(set(table.values()) == set(range(3 * len(alphabet))) for table in charts)
    mapped_a, mapped_b = [literal_encrypt(text, table) for table in charts]
    end = WARM + CORE
    start_a, start_b = packet["starts"]
    assert (start_a, start_b) == tuple(answer["starts"]) == STARTS[density]
    assert CORE - len(set(mapped_a[WARM:end])) in EXCESSES[density]
    assert all((a == p) == (b == q) for (a, b), (p, q) in combinations(zip(mapped_a, mapped_b), 2))
    stage_a = list(range(SOURCE_WIDTH))
    stage_b = []
    made_b = []
    at = answer["site"]
    if arm == "unrelated":
        verify_excerpt(language, answer["donor"], book, excerpts)
        assert answer["donor"]["rune"] != answer["source"]["rune"]
        graft = literal_encrypt(answer["donor"]["text"], charts[1])
    else:
        assert answer["donor"] is None
    for i, glyph in enumerate(mapped_b):
        if at is not None and i == end + at:
            assert arm in ARMS[:3]
            if arm in ("insertion", "substitution"):
                edit_glyph = answer["edit_glyph"]
                assert edit_glyph != glyph and edit_glyph in charts[1].values()
                stage_b.append(None)
                made_b.append(edit_glyph)
            if arm != "insertion":
                continue
        if arm == "unrelated" and i >= end:
            stage_b.append(None)
            made_b.append(graft[i])
        else:
            stage_b.append(i)
            made_b.append(glyph)
    rebuilt_origins = []
    for name, glyphs, logical, start, actual in zip(
            ("first", "second"), (mapped_a, made_b), (stage_a, stage_b), (start_a, start_b),
            packet["bodies"]):
        before, after = answer[name + "_carriers"]
        rebuilt = before + glyphs + after
        assert rebuilt == actual and len(rebuilt) == SOURCE_WIDTH + CARRIER
        assert all(x != y for x, y in zip(rebuilt, rebuilt[1:]))
        assert len(before) + WARM == start
        assert all(x in range(3 * len(alphabet)) for x in before + after)
        origins = [None] * len(before) + logical + [None] * len(after)
        assert origins == answer[name + "_origins"]
        rebuilt_origins.append(origins[start + CORE:start + CORE + CONTINUATION])
    if arm == "unrelated":
        assert oracle is None
        return 0
    core = set(zip(mapped_a[WARM:end], mapped_b[WARM:end]))
    maps_checked = 0
    for width in OUTER:
        extent = HALO + width
        other = "none" if arm == "clean" else arm
        trace = coordinates(other, at, extent)
        observed = []
        a_body, b_body = packet["bodies"]
        for i, j in trace:
            assert rebuilt_origins[0][i] == rebuilt_origins[1][j] is not None
            left = a_body[start_a + CORE + i]
            right = b_body[start_b + CORE + j]
            if min(i, j) >= HALO and (left, right) in core:
                observed.append((left, right))
        assert oracle[str(width)] == {"occurrences": len(observed), "distinct": len(set(observed))}
        maps_checked += len(trace)
    return maps_checked


def verify_inventory(packets, truth, excerpts):
    sources_by_edition = defaultdict(list)
    for (language, rune, offset), text in excerpts.items():
        sources_by_edition[language].append((rune, offset, text))
    for rows in sources_by_edition.values():
        rows.sort()
        assert len({text for _, _, text in rows}) == len(rows)
        assert all(u != v or i + SOURCE_WIDTH <= j for (u, i, _), (v, j, _) in zip(rows, rows[1:]))
    groups = defaultdict(dict)
    for ident, answer in truth.items():
        key = source_key(answer["language"], answer["source"])
        arm = answer["arm"]
        assert arm not in groups[key]
        groups[key][arm] = ident
    assert len(groups) == 144
    matched = 0
    for roles in groups.values():
        planted = set(roles) & set(ARMS[:3])
        assert len(planted) == 1
        original, = planted
        if len(roles) > 1:
            assert set(roles) == {original, "clean", "unrelated"}
            group_packets = [packets[ident] for ident in roles.values()]
            assert all(p["starts"] == group_packets[0]["starts"] for p in group_packets)
            for side, start in enumerate(group_packets[0]["starts"]):
                assert all(p["bodies"][side][start:start + CORE]
                           == group_packets[0]["bodies"][side][start:start + CORE] for p in group_packets)
            matched += 1
    assert matched == 48
    return len(excerpts), matched


def main():
    start_utc, started = utc(), time.perf_counter()
    inputs = load(RESULTS / "inputs.json")
    seal = load(RESULTS / "seal.json")
    for name, receipt in (("packets", inputs), ("answers", inputs), ("oracle", inputs), ("predictions", seal)):
        assert record(GENERATED / f"{name}.json") == receipt[name]
    assert seal["packets"] == inputs["packets"]
    for item in inputs["code"]:
        assert record(HERE.parents[2] / item["path"]) == item
    for path, item in inputs["sources"].items():
        raw = record(HERE.parents[2] / path)
        assert raw["bytes"] == item["bytes"] and raw["sha256"] == item["sha256"]
    packets, truth, oracle, predictions = [load(GENERATED / f"{name}.json")
                                           for name in ("packets", "answers", "oracle", "predictions")]
    assert packets.keys() == truth.keys() == oracle.keys() == predictions.keys()
    books = {lang: book_index(lang) for lang in CORPORA}
    tallies = defaultdict(Counter)
    excerpts = {}
    true_pairs = 0
    cases = {}
    site_counts = Counter()
    for ident, packet in packets.items():
        answer = truth[ident]
        language, density, arm = (answer[key] for key in ("language", "density", "arm"))
        site_counts[language, density, arm, answer["site"]] += 1
        true_pairs += replay_case(packet, answer, oracle[ident], books[language], excerpts)
        calls = {}
        for width in OUTER:
            key = str(width)
            observed = predictions[ident][key]
            replay_score(packet, width, observed)
            tally = tallies[key, language, density, arm]
            tally["assigned"] += 1
            call = observed["call"]
            tally["call_" + (call or ("ambiguous" if observed["types"] else "silent"))] += 1
            if arm in ARMS[:3]:
                true_rows = [r for r in observed["rows"] if (r["kind"], r["site"]) == (arm, answer["site"])]
                true_row, = true_rows
                assert true_row["status"] in ("supported", "too_few")
                opportunity = oracle[ident][key]["distinct"] >= 2
                assert opportunity == (true_row["status"] == "supported")
                assert call != arm or opportunity
                tally["oracle_opportunity"] += opportunity
                tally["correct"] += call == arm
                tally["wrong_edit"] += call in ARMS[:3] and call != arm
                tally["site_unique_correct"] += call == arm and [
                    r["site"] for r in observed["rows"] if r["status"] == "supported"
                ] == [answer["site"]]
            elif arm == "clean":
                tally["oracle_opportunity"] += oracle[ident][key]["distinct"] >= 2
            calls[key] = {"call": call, "types": observed["types"],
                          "survivors": [[r["kind"], r["site"]] for r in observed["rows"]
                                        if r["status"] == "supported"]}
        cases[ident] = {"language": language, "stratum": density, "arm": arm, "site": answer["site"],
                        "source": [answer["source"]["rune"], answer["source"]["offset"]],
                        "oracle": oracle[ident], "calls": calls}
    assert all(n == (3 if arm in ARMS[:3] else 12) for (_, _, arm, _), n in site_counts.items())
    excerpts_count, matched_count = verify_inventory(packets, truth, excerpts)
    assert excerpts_count == 192
    totals = defaultdict(Counter)
    for (width, _, _, arm), tally in tallies.items():
        totals[width, arm].update(tally)
    assert all(sum((width, lang, density, arm) in tallies for lang in CORPORA for density in STARTS) == 4
               for width in map(str, OUTER) for arm in ARMS)
    assert all(tally["assigned"] == 48 for tally in totals.values())
    edit_calls = {arm: sum(totals["16", arm]["call_" + call] for call in ARMS[:3]) for arm in ARMS[3:]}
    qualified = all(totals["16", arm]["correct"] >= 36 for arm in ARMS[:3]) and max(edit_calls.values()) <= 2
    output = {
        "qualified": qualified, "control_edit_calls_16": edit_calls,
        "totals": {str(width): {arm: totals[str(width), arm] for arm in ARMS} for width in OUTER},
        "strata": {" ".join(key): value for key, value in tallies.items()},
        "replay": {"cases": len(packets), "physical_glyphs": len(packets) * 2 * (SOURCE_WIDTH + CARRIER),
                   "candidate_checks": len(packets) * len(OUTER) * 25, "true_outer_pairs": true_pairs,
                   "distinct_nonoverlapping_excerpts": excerpts_count, "exact_matched_core_triplets": matched_count},
        "cases": cases, "code": record(HERE / "replay.py"), "start_utc": start_utc, "end_utc": utc(),
        "seconds": time.perf_counter() - started,
    }
    save(RESULTS / "grades.json", output)
    print({k: output[k] for k in ("qualified", "control_edit_calls_16", "totals", "replay", "seconds")})


if __name__ == "__main__":
    main()
