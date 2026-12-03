"""Rebuild the plants and independently replay all finite candidate sets."""

import random
import time
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from runpy import run_path

from design import (ARMS, BOUNDARY, BODY_WIDTH, CORPORA, EXCESSES, HERE161, OBSERVED,
                    RESULTS, ROOT, SOURCE_WIDTH, STAGES, STARTS, TYPES, WARM, WORK,
                    load, no_doubles, record, save, utc)

LITERAL = run_path(str(HERE161.parent / "W137/replay.py"))
ASSESS = run_path(str(HERE161 / "score.py"))["assess"]
ALPHABET = LITERAL["ALPHABET"]
ENCRYPT = LITERAL["literal_encrypt"]
RANK = {letter: i for i, letter in enumerate(ALPHABET)}


def chart_ids(alphabet):
    return {(char, phase): 3 * RANK[char] + phase for char in alphabet for phase in range(3)}


def materialize(text, edits, boundary=BOUNDARY):
    """Apply edits in original-coordinate order, with an explicit consumed index."""
    plan = {boundary + site: (kind, char) for site, kind, char in edits}
    out = []
    for i, char in enumerate(text):
        if i not in plan:
            out.append(char)
            continue
        kind, update = plan[i]
        if kind != "deletion":
            out.append(update)
        if kind == "insertion":
            out.append(char)
    return "".join(out)


def independent_menu(text, alphabet, boundary=BOUNDARY, sites=range(4)):
    eligible = [
        [(site, "deletion", None)]
        + [(site, "insertion", char) for char in alphabet]
        + [(site, "substitution", char) for char in alphabet if char != text[boundary + site]]
        for site in sites
    ]
    menu = {text: "none"}
    for choices in eligible:
        for edit in choices:
            menu.setdefault(materialize(text, [edit], boundary), edit[1])
    for left, right in combinations(eligible, 2):
        for edits in product(left, right):
            menu.setdefault(materialize(text, edits, boundary), "two_edits")
    return menu


def bijective(pairs):
    return len(pairs) == len({x for x, _ in pairs}) == len({y for _, y in pairs})


def complete(pairs, alphabet):
    table = dict(pairs)
    names = [(x, phase) for x in alphabet for phase in range(3)]
    unused = sorted(set(range(len(names))) - set(table.values()))
    return table | dict(zip((name for name in names if name not in table), unused))


def replay_model(variant, intact, alphabet, b, c):
    tags = {(x, phase): (x, phase) for x in alphabet for phase in range(3)}
    b_kinds, c_kinds = ENCRYPT(variant, tags), ENCRYPT(intact, tags)
    pairs = set(zip(b_kinds, b)) | set(zip(c_kinds, c))
    assert bijective(pairs) and no_doubles(b_kinds)
    chart = complete(pairs, alphabet)
    assert len(chart) == len(set(chart.values())) == 3 * len(alphabet)
    assert ENCRYPT(variant, chart)[:len(b)] == b
    assert ENCRYPT(intact, chart)[:len(c)] == c


def full_case(packet, answer, book, menu):
    text, alphabet = packet["intact"], packet["alphabet"]
    excerpt = answer["source"]
    rune, offset = excerpt["rune"], excerpt["offset"]
    assert 26 <= rune <= 50 and book[rune][offset:offset + SOURCE_WIDTH] == excerpt["text"] == text
    arm, density = answer["arm"], answer["density"]
    assert packet["starts"] == [*STARTS[density], 12]
    edits = answer["edits"]
    assert len(edits) == (0 if arm == "none" else 2 if arm == "two_edits" else 1)
    assert len({site for site, _, _ in edits}) == len(edits)
    for site, kind, new in edits:
        assert 0 <= site < 4 and kind in TYPES
        assert new in alphabet if kind != "deletion" else new is None
        assert kind != "substitution" or new != text[BOUNDARY + site]
    variant = materialize(text, edits)
    assert menu[variant] == arm
    a_chart, shared = [{(x, phase): label for x, phase, label in rows}
                       for rows in answer["charts"]]
    assert a_chart != shared
    alphabet_set = set("".join(book.values()))
    assert set(alphabet) == alphabet_set
    for chart in (a_chart, shared):
        assert set(chart) == {(x, phase) for x in alphabet for phase in range(3)}
        assert set(chart.values()) == set(range(3 * len(alphabet)))
    sequences = [ENCRYPT(text, a_chart), ENCRYPT(variant, shared), ENCRYPT(text, shared)]
    assert BOUNDARY - WARM - len(set(sequences[0][WARM:BOUNDARY])) in EXCESSES[density]
    for i, (start, body, seq, (front, tail)) in enumerate(
            zip(packet["starts"], answer["bodies"], sequences, answer["carriers"])):
        assert len(body) == BODY_WIDTH and body == front + seq + tail and no_doubles(body)
        assert start == len(front) + WARM
        assert all(0 <= glyph < 3 * len(alphabet) for glyph in body)
        assert packet["observed"][i] == seq[:(SOURCE_WIDTH if i == 2 else BOUNDARY + OBSERVED)]
    (a_front, a_tail), _, (c_front, c_tail) = answer["carriers"]
    assert all(x != y for x, y in zip(reversed(a_front), reversed(c_front)))
    assert all(x != y for x, y in zip(a_tail, c_tail))
    return variant


def reduced_replay(packet, wanted, menu):
    text, alphabet = packet["intact"], packet["alphabet"]
    _, b, c = packet["observed"]
    tags = chart_ids(alphabet)
    intact = ENCRYPT(text, tags)
    look = (0, BOUNDARY, BOUNDARY + OBSERVED, SOURCE_WIDTH)
    c_pairs = [set(zip(intact, c[:n])) for n in look]
    found = {stage: set() for stage in STAGES}
    eliminated = defaultdict(Counter)
    for candidate, kind in menu.items():
        names = ENCRYPT(candidate, tags)
        if not no_doubles(names):
            eliminated["double"][kind] += 1
            continue
        pairs = set(zip(names, b))
        for stage, c_links, width in zip(STAGES, c_pairs, look):
            if not bijective(pairs | c_links):
                eliminated[stage][kind] += 1
                break
            found[stage].add((kind, candidate))
            replay_model(candidate, text, alphabet, b, c[:width])
    assert len(menu) == wanted["distinct_sources"]
    for stage, rows in found.items():
        assert rows == {tuple(row) for row in wanted["calls"][stage]["survivors"]}
        counts = Counter(kind for kind, _ in rows)
        assert counts == wanted["calls"][stage]["counts"]
        assert wanted["calls"][stage]["call"] == (next(iter(counts)) if len(counts) == 1 else None)
    for key, counts in wanted["first_exclusion"].items():
        assert counts == eliminated[key]
    limits = dict(zip(STAGES, look))
    for stage, examples in wanted["certificate_examples"].items():
        for kind, (candidate, coordinates) in examples.items():
            assert menu[candidate] == kind
            seq = {"B": ENCRYPT(candidate, tags), "C": intact}
            (side, i), (other, j) = coordinates
            equality = seq[side][i] == seq[other][j]
            if stage == "double":
                assert side == other == "B" and j == i + 1 and equality
            else:
                emit = {"B": b, "C": c[:limits[stage]]}
                assert equality != (emit[side][i] == emit[other][j])


def tiny_oracle():
    rng = random.Random(1610303)
    alphabet = "AB"
    tags = list(chart_ids(alphabet))
    tables = [dict(zip(tags, perm)) for perm in permutations(range(len(tags)))]
    boundary, sites = 4, (0, 1)
    levels = (0, 4, 7, 9)
    checked = Counter()
    fixtures = []
    for kind in ARMS:
        for which in range(6):
            while True:
                text = "".join(rng.choices(alphabet, k=9))
                menu = independent_menu(text, alphabet, boundary, sites)
                abc = rng.sample(tables, 2)
                a = ENCRYPT(text, abc[0])[:7]
                c = ENCRYPT(text, abc[1])
                legal = [t for t, k in menu.items() if k == kind and no_doubles(ENCRYPT(t, abc[1]))]
                if legal and no_doubles(c):
                    break
            b = ENCRYPT(rng.choice(legal), abc[1])[:7]
            if which >= 4:
                # Preserve the registered core while deliberately breaking some
                # of the shared-chart constraints in the held-out C flank.
                c[4:] = b[4:7] + c[7:9]
            model = ASSESS(text, alphabet, a, b, c, boundary, sites, levels)
            assert any(ENCRYPT(text, table)[:7] == a for table in tables)
            stage_results = {}
            for stage, extent in zip(STAGES, levels):
                available = [table for table in tables if
                             ENCRYPT(text, table)[:extent] == c[:extent]
                             and ENCRYPT(text, table)[:boundary] == b[:boundary]]
                found = set()
                for candidate, typ in menu.items():
                    checked["candidate_stage_pairs"] += 1
                    for table in available:
                        checked["complete_chart_trials"] += 1
                        out = ENCRYPT(candidate, table)
                        if out[:7] == b and no_doubles(out):
                            found.add((typ, candidate))
                assert found == {tuple(row) for row in model["calls"][stage]["survivors"]}
                stage_results[stage] = len(found)
            fixtures.append({"draw_class": kind, "assessed": len(menu),
                             "altered_flank": which >= 4, "survivors": stage_results})
    return {"fixtures": fixtures, "chart_permutations": len(tables), **checked}


def main():
    utc_begin, clock = utc(), time.perf_counter()
    inputs, seal = (load(RESULTS / f"{name}.json") for name in ("inputs", "seal"))
    assert inputs["packets"] == seal["packets"] == record(WORK / "packets.json")
    assert seal["predictions"] == record(WORK / "calls.json")
    assert inputs["edit_manifest"] == record(WORK / "edits.json")
    assert inputs["code"] == [record(ROOT / row["path"]) for row in inputs["code"]]
    packets, calls, truth = (load(WORK / f"{name}.json") for name in ("packets", "calls", "edits"))
    assert packets.keys() == calls.keys() == truth.keys()
    menus, groups = {}, defaultdict(dict)
    books = {lang: LITERAL["book_index"](lang) for lang in CORPORA}
    quotas, class_counts = Counter(), defaultdict(Counter)
    rows = {}
    for ident, packet in packets.items():
        answer = truth[ident]
        arm, language, density = (answer[key] for key in ("arm", "language", "density"))
        text = packet["intact"]
        if text not in menus:
            menus[text] = independent_menu(text, packet["alphabet"])
        menu = menus[text]
        planted = full_case(packet, answer, books[language], menu)
        wanted = calls[ident]
        reduced_replay(packet, wanted, menu)
        excerpt = answer["source"]
        key = language, excerpt["rune"], excerpt["offset"]
        assert arm not in groups[key]
        groups[key][arm] = ident
        if arm in TYPES:
            quotas[language, density, arm, answer["edits"][0][0]] += 1
        assert all([arm, planted] in wanted["calls"][stage]["survivors"] for stage in STAGES)
        rows[ident] = {
            "arm": arm, "language": language, "density": density, "edits": answer["edits"],
            "source_location": list(key), "distinct_sources": wanted["distinct_sources"],
            "counts": {stage: wanted["calls"][stage]["counts"] for stage in STAGES},
            "calls": {stage: wanted["calls"][stage]["call"] for stage in STAGES},
            "first_exclusion": wanted["first_exclusion"],
            "certificate_examples": wanted["certificate_examples"],
        }
        for stage, label in rows[ident]["calls"].items():
            class_counts[stage, arm]["assigned"] += 1
            class_counts[stage, arm]["correct"] += label == arm
            class_counts[stage, arm]["one_edit_call"] += label in TYPES
            class_counts[stage, arm]["ambiguous"] += label is None
            class_counts[stage, arm]["wrong_call"] += label is not None and label != arm

    locations = sorted(groups)
    assert len(menus) == len(locations) == 32
    assert all(x[:2] != y[:2] or x[2] + SOURCE_WIDTH <= y[2] for x, y in zip(locations, locations[1:]))
    assert all(quotas[lang, density, typ, site] == 2 for lang in books for density in EXCESSES
               for typ in TYPES for site in range(4))
    for group in groups.values():
        assert set(group) == set(ARMS)
        reference = packets[group["none"]]
        for ident in group.values():
            packet = packets[ident]
            assert packet["starts"] == reference["starts"] and packet["intact"] == reference["intact"]
            assert packet["observed"][::2] == reference["observed"][::2]
            assert packet["observed"][1][:BOUNDARY] == reference["observed"][1][:BOUNDARY]
            assert truth[ident]["charts"] == truth[group["none"]]["charts"]
    tally = {stage: {arm: class_counts[stage, arm] for arm in ARMS} for stage in STAGES}
    gained = sum(tally["C24"][arm]["correct"] - tally["AB"][arm]["correct"] for arm in TYPES)
    qualified = gained >= 8 and all(tally["C24"][arm]["correct"] >= 24 for arm in TYPES)
    qualified &= all(tally["C24"][arm]["one_edit_call"] <= 2 for arm in ARMS[3:])
    direct = tiny_oracle()
    out = {
        "qualified": qualified, "net_new_correct": gained, "tally": tally, "cases": rows,
        "literal_bodies_replayed": len(rows) * 3, "replayed_candidate_count": seal["distinct_source_total"],
        "literal_stage_survivors_replayed": sum(sum(sum(by_class.values()) for by_class in row["counts"].values())
                                                for row in rows.values()),
        "tiny_oracle": direct, "start_utc": utc_begin, "end_utc": utc(),
        "seconds": time.perf_counter() - clock,
    }
    save(RESULTS / "grades.json", out)
    print({"qualified": qualified, "gain": gained, "tally": out["tally"],
           "tiny_oracle_complete_chart_trials": direct["complete_chart_trials"], "seconds": out["seconds"]})


if __name__ == "__main__":
    main()
