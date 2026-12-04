"""Grade sealed calls and replay each observed coordinate and alternative."""

import re
import time
import unicodedata
from collections import Counter, defaultdict

from literal import apply, encrypt, literal_swap, witness
from setup_w266 import (ARMS, BOUNDARY, CAPS, CORPORA, EXCESSES, PREFIX, RESULTS,
                        ROOT, SITES, SOURCE_WIDTH, STARTS, WARM, WORK,
                        chart_table, load, no_doubles, record, save, utc)


def independent_book(language):
    text = (ROOT / CORPORA[language]).read_text(encoding="utf-8-sig")
    text = text.split("*** START OF THE PROJECT GUTENBERG EBOOK ", 1)[1]
    text = text.split("*** END OF THE PROJECT GUTENBERG EBOOK ", 1)[0].split("\n", 1)[1]
    lines = unicodedata.normalize("NFC", unicodedata.normalize("NFC", text).upper()).splitlines()
    heading = re.compile(r"RUNE [IVXL]+\." if language == "EN" else r" +[A-ZÅÄÖ]+ RUNO")
    sections = defaultdict(list)
    rune, skip = 0, False
    for line in lines:
        if line == "EPILOGUE" and language == "EN":
            break
        if heading.fullmatch(line.rstrip()):
            rune += 1
            skip = language == "EN"
            continue
        if rune == 0:
            continue
        tokens = re.findall(r"[A-ZÅÄÖ]+", line)
        if not tokens:
            continue
        if skip:
            skip = False
        else:
            sections[rune].extend(tokens)
    assert rune == 50
    books = {}
    for rune, tokens in sections.items():
        offset, origins = 0, {}
        for word in tokens:
            origins[offset] = word
            offset += len(word)
        books[rune] = ("".join(tokens), origins)
    return books


def signature(seq):
    return tuple(seq.index(x) for x in seq)


def literal_source(source, book):
    text, words = book[source["rune"]]
    at = source["start"]
    assert text[at:at + SOURCE_WIDTH] == source["text"]
    assert 26 <= source["rune"] <= 50
    return words


def first_crib(text, at, words):
    for coord, word in words.items():
        j = coord - at
        if j < 6 or not 6 <= len(word) <= 10:
            continue
        end = j + len(word)
        if end + 6 > len(text) or end + 1 > PREFIX:
            continue
        if set(range(j - 6, end + 6)) & set(range(BOUNDARY, BOUNDARY + 6)):
            continue
        occurrences = sum(text[start:start + len(word)] == word for start in range(len(text)))
        if occurrences == 1:
            return j, word
    raise AssertionError("no eligible whole-token crib")


def packet_replay(packet, answer, book):
    arm, source, edits = (answer[key] for key in ("arm", "source", "edits"))
    text = source["text"]
    a_chart, shared = map(chart_table, answer["charts"])
    labels = set(range(3 * len(packet["alphabet"])))
    slots = {(letter, p) for letter in packet["alphabet"] for p in range(3)}
    assert a_chart != shared
    for table in (a_chart, shared):
        assert set(table) == slots and set(table.values()) == labels
    words = literal_source(source, book)
    j, word = first_crib(text, source["start"], words)
    assert (j, word) == (answer["crib_at"], packet["word"])
    variant = apply(text, edits)
    offset = j
    for site, kind, _ in edits:
        offset += (BOUNDARY + site < j) * ((kind == "insertion") - (kind == "deletion"))
    assert [coord - start for coord, start in zip(packet["crib_cells"], packet["offsets"])] == [j, offset, j]
    other = text
    b_chart = shared
    context = slice(j - 6, j + len(word) + 6)
    if arm == "donor":
        donor = answer["donor"]
        donor_words = literal_source(donor, book)
        other = donor["text"]
        assert source["rune"] != donor["rune"] and text != other and not edits
        assert donor_words[donor["start"] + j] == word
        assert other.find(word) == other.rfind(word) == j
        assert signature(text[context]) == signature(other[context])
    if arm == "swap":
        x, y = answer["swap"]
        b_chart = {slot: y if g == x else x if g == y else g for slot, g in shared.items()}
        c = encrypt(text, shared)
        fixed = set(c[:BOUNDARY] + c[j:j + len(word)])
        assert {x, y}.isdisjoint(fixed) and {x, y} & set(c[BOUNDARY:PREFIX]) and not edits
    encoded = [encrypt(text, a_chart), encrypt(variant, b_chart), encrypt(other, shared)]
    density = answer["density"]
    assert BOUNDARY - WARM - len(set(encoded[0][WARM:BOUNDARY])) in EXCESSES[density]
    assert packet["offsets"] == [x - WARM for x in (*STARTS[density], 12)]
    assert [len(row) for row in packet["registered"]] == [PREFIX, PREFIX, SOURCE_WIDTH]
    for leg in range(3):
        before, after = answer["carriers"][leg]
        frame = before + encoded[leg] + after
        assert frame == answer["bodies"][leg] and len(frame) == 74 and no_doubles(frame)
        at = packet["offsets"][leg]
        assert len(before) == at
        assert frame[at:at + len(packet["registered"][leg])] == packet["registered"][leg]
    front_a, tail_a = answer["carriers"][0]
    front_c, tail_c = answer["carriers"][2]
    assert all(x != y for x, y in zip(reversed(front_a), reversed(front_c)))
    assert all(x != y for x, y in zip(tail_a, tail_c))
    return encoded


def independent_call(rows):
    candidates = {tuple(tuple(op) for op in row["script"]): row["status"] for row in rows
                  if row["status"] == "viable" or row["status"] in CAPS}
    if len(candidates) != 1:
        return None
    script, status = next(iter(candidates.items()))
    return list(script[0]) if len(script) == 1 and status == "viable" else None


def proposed_call(row):
    two, three, swap = (row[stage] for stage in ("two", "three", "swap"))
    assert independent_call(two) == row["two_call"]
    shared = independent_call(three)
    assert shared == row["shared_call"]
    clean = next(r for r in two if not r["script"])
    assert row["guards"]["clean_ab_excluded"] == (clean["status"] not in CAPS | {"viable"})
    assert row["guards"]["swap_excluded"] == (swap["status"] not in CAPS | {"viable"})
    call = shared if all(row["guards"].values()) else None
    assert row["call"] == call
    return call


def check_case(packet, answer, row, encoded, totals):
    for key, count in (("two", 2), ("three", 3)):
        for fit in row[key]:
            if fit["status"] == "viable":
                assert [edit[:2] for edit in fit["witness"]["edits"]] == fit["script"]
                totals["replayed_registered_cells"] += witness(
                    packet, fit["witness"], count, SOURCE_WIDTH, BOUNDARY, SITES)
                totals["witnesses_" + key] += 1
    a, b, c = packet["registered"]
    at_a, at_b, at_c = [q - start for q, start in zip(packet["crib_cells"], packet["offsets"])]
    pairs = literal_swap(a, b, c, at_b, at_c, packet["word"], BOUNDARY,
                         3 * len(packet["alphabet"]))
    if "pair" in row["swap"]:
        assert pairs == [row["swap"]["pair"]]
    else:
        assert not pairs
    if row["swap"]["status"] == "viable":
        totals["replayed_registered_cells"] += witness(
            packet, row["swap"]["witness"], 3, SOURCE_WIDTH, BOUNDARY, SITES, row["swap"]["pair"])
        totals["witnesses_swap"] += 1
    if answer["arm"] == "swap":
        assert pairs == [answer["swap"]] and row["swap"]["status"] in CAPS | {"viable"}
    if answer["arm"] == "donor":
        assert row["two"][0]["status"] in CAPS | {"viable"}
        totals["donor_partition_differs_from_clean_c"] += signature(encoded[2]) != signature(encoded[0])
        totals["donor_core_partition_differs"] += signature(encoded[2][:BOUNDARY]) != signature(encoded[0][:BOUNDARY])

    target = [e[:2] for e in answer["edits"]]
    if answer["arm"] == "plant":
        for key in ("two", "three"):
            original, = [fit for fit in row[key] if fit["script"] == target]
            assert original["status"] == "viable" or original["status"] in CAPS
    call = proposed_call(row)
    if call:
        # A distinct equality pattern or different absolute crib offsets is a
        # direct contradiction for every unchanged A/B explanation.
        assert row["two"][0]["status"] in {"chart_conflict", "crib_letter_conflict",
                                          "phase_inconsistent", "letter_exhausted"}
        if signature(a) != signature(b) or at_a != at_b:
            totals["calls_with_direct_clean_ab_conflict"] += 1
        else:
            totals["calls_needing_clean_ab_residue_replay"] += 1
        assert not pairs or row["swap"]["status"] not in CAPS | {"viable"}
        totals["calls_checked_for_both_alternatives"] += 1


def main():
    start, clock = utc(), time.perf_counter()
    inputs, seal = (load(RESULTS / f"{name}.json") for name in ("inputs", "seal"))
    assert seal["packets"] == inputs["observations"] == record(WORK / "packets.json")
    assert seal["decisions"] == record(WORK / "decisions.json")
    assert inputs["answers"] == record(WORK / "answers.json")
    packets, calls, truth = (load(WORK / f"{name}.json") for name in ("packets", "decisions", "answers"))
    books = {lang: independent_book(lang) for lang in CORPORA}
    grades, cases, spans, source_sets, arm_counts = {}, {}, defaultdict(set), defaultdict(dict), Counter()
    summary = defaultdict(Counter)
    totals = Counter()
    for ident, packet in packets.items():
        answer, row = truth[ident], calls[ident]
        lang, arm = answer["language"], answer["arm"]
        encoded = packet_replay(packet, answer, books[lang])
        check_case(packet, answer, row, encoded, totals)
        totals["physical_cells"] += sum(map(len, answer["bodies"]))
        totals["initial_pack_count"] += 1
        source = answer["source"]
        source_ref = source["rune"], source["start"]
        assert arm not in source_sets[lang][source_ref] if source_ref in source_sets[lang] else True
        source_sets[lang].setdefault(source_ref, {})[arm] = ident
        for location in (source, answer["donor"]):
            if location is not None:
                spans[lang, location["rune"]].add(location["start"])
        model = answer["edits"][0] if arm == "plant" else None
        if model:
            arm_counts[lang, model[1], answer["density"], model[0]] += 1
        expected = model[:2] if model is not None else None
        subtype = model[1] if model else arm
        cases[ident] = {"language": lang, "arm": arm, "expected": expected,
                        "two": row["two_call"], "shared": row["shared_call"], "guarded": row["call"],
                        "caps": {stage: sum(fit["status"] in CAPS for fit in row[stage])
                                 for stage in ("two", "three")},
                        "swap_status": row["swap"]["status"], "cpu_seconds": row["cpu_seconds"]}
        for stage, call in (("two", row["two_call"]), ("shared", row["shared_call"]),
                            ("guarded", row["call"])):
            slot = summary[lang, subtype, stage]
            slot["cases"] += 1
            slot["exact"] += call is not None and call == expected
            slot["kind_only"] += (call is not None and expected is not None
                                  and call[1] == expected[1] and call != expected)
            slot["false"] += call is not None and call != expected
    assert len(arm_counts) == 48 and set(arm_counts.values()) == {1}
    totals["distinct_source_and_donor_spans"] = sum(map(len, spans.values()))
    for interval in spans.values():
        ordered = sorted(interval)
        assert all(y >= x + SOURCE_WIDTH for x, y in zip(ordered, ordered[1:]))
    for lang in CORPORA:
        for paired in source_sets[lang].values():
            assert {"plant", "swap"} <= set(paired)
            assert len({truth[i]["source"]["text"] for i in paired.values()}) == 1
            assert len({tuple(packets[i]["registered"][0]) for i in paired.values()}) == 1
            if "donor" in paired:
                assert packets[paired["plant"]]["registered"][2] == packets[paired["swap"]]["registered"][2]
        data = {stage: {arm: dict(summary[lang, arm, stage])
                        for arm in ("substitution", "insertion", "deletion", "donor", "swap")}
                for stage in ("two", "shared", "guarded")}
        totals_by_stage = {stage: sum(data[stage][kind]["exact"]
                                     for kind in ("substitution", "insertion", "deletion"))
                           for stage in data}
        donors = sum("donor" in v for v in source_sets[lang].values())
        gain = totals_by_stage["guarded"] - totals_by_stage["two"]
        passed = (donors == 24 and totals_by_stage["guarded"] >= 18 and gain >= 6
                  and all(data["guarded"][arm]["false"] <= 2 for arm in ("donor", "swap")))
        grades[lang] = {"counts": data, "exact_totals": totals_by_stage, "gain": gain,
                        "eligible_donors": donors, "qualified": donors == 24, "passed": passed}
    result = {"grades": grades, "checks": totals, "cases": cases,
              "start_utc": start, "end_utc": utc(), "seconds": time.perf_counter() - clock}
    save(RESULTS / "grades.json", result)
    print({key: result[key] for key in ("grades", "checks", "seconds")})


if __name__ == "__main__":
    main()
