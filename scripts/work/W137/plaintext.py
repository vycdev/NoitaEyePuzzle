"""Transfer test in which the source changes before W099 tag encryption."""

import argparse
import bisect
import random
import time
from collections import Counter, defaultdict
from runpy import run_path

from common import (
    ALPHABET, ARMS, CARRIER, CORE, CORPORA, EXCESSES, GENERATED, HALO, HERE,
    RESULTS, SOURCE_WIDTH, STARTS, WARM, load, no_doubles, record, save, utc,
)

WORK = GENERATED / "plaintext"
END_CORE = WARM + CORE
EXTENT = HALO + 16
EDIT_ARMS = ARMS[:3]
ALL_ARMS = (*ARMS, "two_edits")


def source_change(text, arm, where, glyph):
    indices = list(range(len(text)))
    if arm == "substitution":
        indices[where] = None
        out = text[:where] + glyph + text[where + 1:]
    elif arm == "insertion":
        indices.insert(where, None)
        out = text[:where] + glyph + text[where:]
    else:
        assert arm == "deletion"
        indices.pop(where)
        out = text[:where] + text[where + 1:]
    return out, indices


def legal_changes(text, arm, where, alphabet, tagged):
    if arm == "deletion":
        menu = [None]
    elif arm == "substitution":
        menu = [char for char in alphabet if char != text[where]]
    else:
        menu = alphabet
    legal = []
    for char in menu:
        changed, origins = source_change(text, arm, where, char)
        if no_doubles(tagged(changed)):
            legal.append((char, changed, origins))
    return legal


def generate():
    from generate import SourceDraws, draw_carrier, encrypt_types, read_book
    from model import chart, tagged

    start_utc, started = utc(), time.perf_counter()
    rng = random.Random(1370402)
    source_rng = random.Random(1370401)
    main_answers = GENERATED / "answers.json"
    assert record(main_answers) == load(RESULTS / "inputs.json")["answers"]
    prior = defaultdict(dict)
    for answer in load(main_answers).values():
        for excerpt in (answer["source"], answer["donor"]):
            if excerpt is not None:
                prior[answer["language"]][excerpt["rune"], excerpt["offset"]] = excerpt["text"]
    receipts = {}
    source_draws = {}
    cases = []
    for language in CORPORA:
        runes, alphabet = read_book(language, receipts)
        draws = SourceDraws(runes, source_rng)
        for (rune, start), text in prior[language].items():
            bisect.insort(draws.used[rune], start)
            draws.strings.add(text)
        for density, starts in STARTS.items():
            for arm in EDIT_ARMS:
                sites = list(range(4)) * 3
                rng.shuffle(sites)
                for case, site in enumerate(sites):
                    where = END_CORE + site

                    def admit(_, types):
                        if CORE - len(set(types[WARM:END_CORE])) not in EXCESSES[density]:
                            return "core_repeat_excess"
                        if not no_doubles(types):
                            return "clean_double"
                        word = "".join(char for char, _ in types)
                        if not legal_changes(word, arm, where, alphabet, tagged):
                            return "no_legal_source_edit"
                        return None

                    source = draws.draw(arm + density, admit)
                    text = source["text"]
                    char, changed, origins = rng.choice(legal_changes(text, arm, where, alphabet, tagged))
                    types = tagged(text)
                    table_a, table_b = [chart(alphabet, rng) for _ in starts]
                    a, b = [encrypt_types(types, table) for table in (table_a, table_b)]
                    front_a, front_b = [draw_carrier(s - WARM, len(table_a), glyphs[0], True, rng)
                                        for s, glyphs in zip(starts, (a, b))]
                    back_a = draw_carrier(CARRIER - len(front_a), len(table_a), a[-1], False, rng)
                    left = front_a + a + back_a
                    shared = {
                        "language": language, "density": density, "source": source, "base_arm": arm,
                        "source_site": site, "letter": char, "fronts": [front_a, front_b], "left_suffix": back_a,
                        "charts": [[list(item) + [glyph] for item, glyph in table.items()]
                                   for table in (table_a, table_b)],
                    }

                    def add(kind, right, right_origins, donor=None, second=None):
                        width = SOURCE_WIDTH + CARRIER - len(front_b) - len(right)
                        tail = draw_carrier(width, len(table_b), right[-1], False, rng)
                        packet = {"starts": starts, "bodies": [left, front_b + right + tail]}
                        assert len(left) == len(packet["bodies"][1]) == SOURCE_WIDTH + CARRIER
                        assert no_doubles(left) and no_doubles(packet["bodies"][1])
                        answer = {**shared, "arm": kind, "right_suffix": tail, "right_origins": right_origins,
                                  "donor": donor, "second_edit": second}
                        cases.append((packet, answer))

                    add(arm, encrypt_types(tagged(changed), table_b), origins)
                    if case >= 4:
                        continue
                    add("clean", b, list(range(SOURCE_WIDTH)))

                    def admit_donor(rune, labels):
                        if rune == source["rune"]:
                            return "same_rune"
                        if not no_doubles((types[END_CORE - 1],) + labels[END_CORE:]):
                            return "graft_double"
                        return None

                    donor = draws.draw("unrelated", admit_donor)
                    add("unrelated", b[:END_CORE] + encrypt_types(tagged(donor["text"])[END_CORE:], table_b),
                        list(range(END_CORE)) + [None] * EXTENT, donor=donor)
                    second = rng.randrange(12, 18)
                    second_physical = origins.index(END_CORE + second)
                    choices = legal_changes(changed, "substitution", second_physical, alphabet, tagged)
                    if not choices:
                        raise RuntimeError("no legal second source substitution")
                    second_char, compound, compound_origins = rng.choice(choices)
                    add("two_edits", encrypt_types(tagged(compound), table_b),
                        [origins[i] if i is not None else None for i in compound_origins],
                        second={"site": second, "letter": second_char})
        source_draws[language] = draws.receipt()
        source_draws[language]["enrolled"] -= len(prior[language])
    assert len(cases) == 288
    rng.shuffle(cases)
    packets, truth, oracle = {}, {}, {}
    for i, (packet, answer) in enumerate(cases, 1):
        ident = f"W137-P{i:03}"
        packets[ident], truth[ident] = packet, answer
        kind = answer["arm"]
        if kind not in EDIT_ARMS:
            continue
        types = tagged(answer["source"]["text"])
        known = set(types[WARM:END_CORE])
        a = set(range(END_CORE + HALO, END_CORE + EXTENT))
        b = set(answer["right_origins"][END_CORE + HALO:END_CORE + EXTENT])
        returns = [types[i] for i in sorted(a & b) if types[i] in known]
        oracle[ident] = {"distinct": len(set(returns)), "occurrences": len(returns)}
    WORK.mkdir(exist_ok=True)
    manifest = {
        "packets": save(WORK / "packets.json", packets, compact=True),
        "truth": save(WORK / "truth.json", truth, compact=True),
        "oracle": save(WORK / "oracle.json", oracle, compact=True),
        "main_answers": record(main_answers), "sources": receipts, "source_draws": source_draws,
        "code": record(HERE / "plaintext.py"), "start_utc": start_utc, "end_utc": utc(),
        "seconds": time.perf_counter() - started,
    }
    save(RESULTS / "plaintext_inputs.json", manifest)
    print({"cases": len(cases), "seconds": manifest["seconds"], "draws": source_draws})


def score():
    from score import classify
    from boundary import edit_pairings, insert_arrows, menu

    start_utc, started = utc(), time.perf_counter()
    packet_path = WORK / "packets.json"
    packets = load(packet_path)
    predictions = {}
    for ident, packet in packets.items():
        a, b = packet["bodies"]
        starts = packet["starts"]
        end_a, end_b = [s + CORE for s in starts]
        x, y = a[end_a:], b[end_b:]
        core = insert_arrows(zip(a[starts[0]:end_a], b[starts[1]:end_b]))
        rows = []
        for kind, at in menu():
            pairs = edit_pairings(kind, at, EXTENT)
            if kind != "none":
                drop_start = at + (kind == "substitution")
                pairs = tuple(p for p in pairs if not drop_start <= min(p) < drop_start + 2)
            inner = [(i, j) for i, j in pairs if max(i, j) < HALO]
            remaining = [(i, j) for i, j in pairs if max(i, j) >= HALO]
            known = insert_arrows(((x[i], y[j]) for i, j in inner), *core)
            found = []
            if known is None:
                status = "inner_conflict"
            elif insert_arrows(((x[i], y[j]) for i, j in remaining), *known) is None:
                status = "outer_conflict"
            else:
                found = [[end_a + i, end_b + j, x[i], y[j]] for i, j in remaining
                         if min(i, j) >= HALO and core[0].get(x[i]) == y[j]]
                status = "supported" if len({tuple(p[2:]) for p in found}) >= 2 else "too_few"
            rows.append({"kind": kind, "site": at, "status": status, "arrows": found})
        types = sorted({row["kind"] for row in rows if row["status"] == "supported"})
        predictions[ident] = {
            "frozen": classify(packet, 16),
            "two_successors": {"types": types, "call": types[0] if len(types) == 1 else None, "rows": rows},
        }
    receipt = {
        "packets": record(packet_path), "predictions": save(WORK / "predictions.json", predictions, compact=True),
        "start_utc": start_utc, "end_utc": utc(), "seconds": time.perf_counter() - started,
    }
    save(RESULTS / "plaintext_seal.json", receipt)
    print({"cases": len(packets), "menus": 2 * len(packets), "seconds": receipt["seconds"]})


def independent_expected(packet, width, successor_drop, literal):
    a, b = packet["bodies"]
    a_start, b_start = packet["starts"]
    a_end, b_end = a_start + CORE, b_start + CORE
    core = list(zip(a[a_start:a_end], b[b_start:b_end]))
    kernel = literal["equal_partitions"]
    assert kernel(core)
    rows = []
    for kind, site in [("none", None)] + [(kind, site) for kind in EDIT_ARMS for site in range(HALO)]:
        trace = literal["coordinates"](kind, site, width)
        if kind != "none" and successor_drop:
            tail_starts = (site + int(kind != "insertion"), site + int(kind != "deletion"))
            suppress = {(tail_starts[0] + i, tail_starts[1] + i) for i in range(2)}
            trace = [(i, j) for i, j in trace if (i, j) not in suppress]
        edges = [(a[a_end + i], b[b_end + j]) for i, j in trace]
        inner = [edge for (i, j), edge in zip(trace, edges) if i < HALO and j < HALO]
        observed = []
        if not kernel(core + inner):
            status = "inner_conflict"
        elif not kernel(core + edges):
            status = "outer_conflict"
        else:
            observed = [[a_end + i, b_end + j, x, y] for (i, j), (x, y) in zip(trace, edges)
                        if i >= HALO and j >= HALO and (x, y) in core]
            status = "supported" if len({tuple(line[2:]) for line in observed}) >= 2 else "too_few"
        rows.append({"kind": kind, "site": site, "status": status, "arrows": observed})
    types = sorted({row["kind"] for row in rows if row["status"] == "supported"})
    return {"types": types, "call": types[0] if len(types) == 1 else None, "rows": rows}


def rebuild(packet, answer, literal, book, excerpts):
    excerpt_check = literal["verify_excerpt"]
    language, arm = answer["language"], answer["arm"]
    source = answer["source"]
    text = source["text"]
    excerpt_check(language, source, book, excerpts)
    right = list(enumerate(text))
    base = answer["base_arm"]
    if arm in EDIT_ARMS or arm == "two_edits":
        index = END_CORE + answer["source_site"]
        if base != "insertion":
            del right[index]
        if base != "deletion":
            char = answer["letter"]
            assert char in ALPHABET and (base == "insertion" or text[index] != char)
            right.insert(index, (None, char))
    if arm == "two_edits":
        second = answer["second_edit"]
        at = END_CORE + second["site"]
        assert 12 <= second["site"] < 18 and second["letter"] != text[at]
        position, = [i for i, (origin, _) in enumerate(right) if origin == at]
        right[position] = (None, second["letter"])
    right_text = "".join(letter for _, letter in right)
    tables = [{(a, b): x for a, b, x in table} for table in answer["charts"]]
    alphabet = set("".join(book.values()))
    assert all(set(table) == {(x, phase) for x in alphabet for phase in range(3)} for table in tables)
    assert all(set(table.values()) == set(range(3 * len(alphabet))) for table in tables)
    encrypt = literal["literal_encrypt"]
    a, b = [encrypt(source_text, table) for source_text, table in zip((text, right_text), tables)]
    origins = [origin for origin, _ in right]
    if arm == "unrelated":
        donor = answer["donor"]
        excerpt_check(language, donor, book, excerpts)
        assert donor["rune"] != source["rune"]
        b = b[:END_CORE] + encrypt(donor["text"], tables[1])[END_CORE:]
        origins[END_CORE:] = [None] * EXTENT
    assert origins == answer["right_origins"]
    assert CORE - len(set(a[WARM:END_CORE])) in EXCESSES[answer["density"]]
    assert tuple(packet["starts"]) == STARTS[answer["density"]]
    for before, after, actual, glyphs, start in zip(
            answer["fronts"], (answer["left_suffix"], answer["right_suffix"]), packet["bodies"],
            (a, b), packet["starts"]):
        assert before + glyphs + after == actual and len(actual) == CARRIER + SOURCE_WIDTH
        assert len(before) + WARM == start and no_doubles(actual)
    if arm not in EDIT_ARMS:
        return None, 0
    core = set(zip(a[WARM:END_CORE], b[WARM:END_CORE]))
    right_clean = encrypt(text, tables[1])
    right_index = {true_pos: i for i, true_pos in enumerate(origins) if true_pos is not None}
    after_edit = sorted(i for i in right_index if i >= END_CORE + answer["source_site"])[:2]
    assert len(after_edit) == 2
    changed_tags = sum(b[right_index[i]] != right_clean[i] for i in after_edit)
    correspondence = set(right_index) - set(after_edit)
    assert all(b[right_index[i]] == right_clean[i] for i in correspondence)
    aligned_outer = [(a[i], b[j]) for i, j in right_index.items()
                     if END_CORE + HALO <= min(i, j) and max(i, j) < END_CORE + EXTENT]
    returns = [edge for edge in aligned_outer if edge in core]
    return {"occurrences": len(returns), "distinct": len(set(returns))}, changed_tags


def grade():
    start_utc, started = utc(), time.perf_counter()
    inputs = load(RESULTS / "plaintext_inputs.json")
    seal = load(RESULTS / "plaintext_seal.json")
    assert inputs["code"] == record(HERE / "plaintext.py")
    assert inputs["packets"] == seal["packets"]
    assert inputs["main_answers"] == record(GENERATED / "answers.json")
    assert all(record(WORK / f"{n}.json") == inputs[n] for n in ("packets", "truth", "oracle"))
    assert record(WORK / "predictions.json") == seal["predictions"]
    assert all(record(HERE.parents[2] / path)["sha256"] == item["sha256"]
               for path, item in inputs["sources"].items())
    packets, truth, oracle, predictions = [load(WORK / f"{n}.json")
                                           for n in ("packets", "truth", "oracle", "predictions")]
    assert packets.keys() == truth.keys() == predictions.keys()
    literal = run_path(str(HERE / "replay.py"))
    books = {language: literal["book_index"](language) for language in CORPORA}
    excerpts = {}
    main_excerpts = {}
    for old in load(GENERATED / "answers.json").values():
        for excerpt in (old["source"], old["donor"]):
            if excerpt:
                literal["verify_excerpt"](old["language"], excerpt, books[old["language"]], main_excerpts)
    site_counts = Counter()
    tally = defaultdict(Counter)
    detail = {}
    groups = defaultdict(dict)
    tag_effects = defaultdict(Counter)
    for ident, packet in packets.items():
        answer = truth[ident]
        arm, language, density = (answer[k] for k in ("arm", "language", "density"))
        key = literal["source_key"](language, answer["source"])
        assert arm not in groups[key]
        groups[key][arm] = ident
        remade_oracle, tag_changes = rebuild(packet, answer, literal, books[language], excerpts)
        assert remade_oracle == oracle.get(ident)
        site = answer["source_site"]
        site_counts[language, density, arm, site] += 1
        if remade_oracle is not None:
            tag_effects[arm][tag_changes] += 1
        calls = {}
        for suffix, actual in predictions[ident].items():
            inspected = independent_expected(packet, EXTENT, suffix == "two_successors", literal)
            assert actual == inspected
            call = actual["call"]
            numbers = tally[suffix, language, density, arm]
            numbers["assigned"] += 1
            numbers["call_" + (call or ("ambiguous" if actual["types"] else "silent"))] += 1
            if arm in EDIT_ARMS:
                true_row, = [row for row in actual["rows"] if (row["kind"], row["site"]) == (arm, site)]
                enough = oracle[ident]["distinct"] >= 2
                numbers["oracle_opportunity"] += enough
                numbers["true_alignment_legal"] += true_row["status"] in ("supported", "too_few")
                if suffix == "two_successors":
                    assert true_row["status"] == ("supported" if enough else "too_few")
                numbers["correct"] += call == arm
                numbers["wrong_edit"] += call in EDIT_ARMS and call != arm
            calls[suffix] = {"call": call, "types": actual["types"]}
        detail[ident] = {"arm": arm, "language": language, "density": density, "site": site,
                         "tags_changed": tag_changes, "opportunity": remade_oracle, "calls": calls}
    assert len(groups) == 144 and len(excerpts) == 192 and not (set(excerpts) & set(main_excerpts))
    assert len(set(excerpts.values()) | set(main_excerpts.values())) == 384
    locations = sorted(set(excerpts) | set(main_excerpts))
    assert all((lang, rune) != (other, r) or offset + SOURCE_WIDTH <= j
               for (lang, rune, offset), (other, r, j) in zip(locations, locations[1:]))
    assert all(site_counts[lang, density, arm, site] == 3
               for lang in CORPORA for density in STARTS for arm in EDIT_ARMS for site in range(4))
    totals = defaultdict(Counter)
    for (method, _, _, arm), counts in tally.items():
        totals[method, arm].update(counts)
    assert all(counts["assigned"] == 48 for counts in totals.values())
    matched = 0
    for group in groups.values():
        if len(group) == 1:
            continue
        assert set(group) & set(ALL_ARMS[3:]) == set(ALL_ARMS[3:]) and len(group) == 4
        members = [packets[ident] for ident in group.values()]
        assert all(m["starts"] == members[0]["starts"] for m in members)
        for side, start in enumerate(members[0]["starts"]):
            assert all(m["bodies"][side][start:start + CORE]
                       == members[0]["bodies"][side][start:start + CORE] for m in members)
        matched += 1
    assert matched == 48
    methods = {}
    for method in ("frozen", "two_successors"):
        controls = {arm: sum(totals[method, arm]["call_" + call] for call in EDIT_ARMS) for arm in ALL_ARMS[3:]}
        passed = all(totals[method, arm]["correct"] >= 36 for arm in EDIT_ARMS) and max(controls.values()) <= 2
        methods[method] = {"qualified": passed, "false_edit_controls": controls,
                           "totals": {arm: totals[method, arm] for arm in ALL_ARMS}}
    output = {"methods": methods, "strata": {" ".join(key): value for key, value in tally.items()},
              "tags_changed": tag_effects, "cases": detail, "physical_replays": len(packets),
              "candidate_replays": len(packets) * 2 * 25, "matched_quartets": matched,
              "start_utc": start_utc, "end_utc": utc(), "seconds": time.perf_counter() - started}
    save(RESULTS / "plaintext_grades.json", output)
    print({k: output[k] for k in ("methods", "tags_changed", "candidate_replays", "seconds")})


if __name__ == "__main__":
    stages = {"generate": generate, "score": score, "grade": grade}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=stages)
    stages[parser.parse_args().stage]()
