"""Generate, seal and independently replay four fresh W161 source blocks."""

import argparse
import bisect
import random
import time
from collections import Counter, defaultdict
from runpy import run_path

from design import (ARMS, BOUNDARY, CORPORA, EXCESSES, HERE161, RESULTS, SOURCE_WIDTH, STAGES,
                    TYPES, WARM, WORK, SourceDraws, load, no_doubles, read_book, record, save, utc)
from two_unknown import assess_ab
from two_unknown_replay import witness as replay_ab
from unknown_source import assess as assess_abc
from unknown_replay import CAPS, literal_witness

PLANT = run_path(str(HERE161 / "plant.py"))
KNOWN = run_path(str(HERE161 / "score.py"))["assess"]
REPLAY = run_path(str(HERE161 / "replay.py"))
BLOCKS = range(1, 5)
NAME_FREE = ("AB", "C16", "C24")


def block_path(block, file):
    return WORK / f"rep{block}_{file}.json"


def generate():
    utc_begin, clock = utc(), time.perf_counter()
    original = load(RESULTS / "grades.json")
    sources, books = {}, {}
    for language in CORPORA:
        books[language] = read_book(language, sources)
    reserved = defaultdict(set)
    for row in original["cases"].values():
        language, rune, start = row["source_location"]
        reserved[language].add((rune, start))
    blocks = {}
    for block in BLOCKS:
        src_seed = 1610899 + 2 * block
        setup_seed = src_seed + 1
        source_rng, rng = random.Random(src_seed), random.Random(setup_seed)
        cases, draws, rejects = [], {}, Counter()
        for language, (book, alphabet) in books.items():
            draw = SourceDraws(book, source_rng)
            for rune, start in sorted(reserved[language]):
                bisect.insort(draw.used[rune], start)
                draw.strings.add(book[rune][start:start + SOURCE_WIDTH])
            reserved_count = len(draw.strings)
            for density, eligible in EXCESSES.items():
                def admit(_, kinds):
                    if BOUNDARY - WARM - len(set(kinds[WARM:BOUNDARY])) not in eligible:
                        return "repeat_excess"
                    if not no_doubles(kinds):
                        return "clean_double"
                    return None

                tracts = [draw.draw(density, admit) for _ in range(8)]
                sites = {kind: PLANT["sample_sites"](tracts, kind, alphabet, rng) for kind in TYPES}
                for i, tract in enumerate(tracts):
                    reserved[language].add((tract["rune"], tract["offset"]))
                    assignment = {kind: positions[i] for kind, positions in sites.items()}
                    cases.extend(PLANT["make_cases"](tract, language, density, alphabet, assignment, rng, rejects))
            receipt = draw.receipt()
            receipt["enrolled"] -= reserved_count
            draws[language] = receipt
        rng.shuffle(cases)
        packets, truth, anonymous = {}, {}, {}
        assert len(cases) == 160
        for i, (packet, answer) in enumerate(cases, 1):
            ident = f"W161-R{block}-{i:03}"
            packets[ident], truth[ident] = packet, answer
            anonymous[ident] = {key: packet[key] for key in ("observed", "alphabet")}
        blocks[str(block)] = {
            "packets": save(block_path(block, "packets"), packets, compact=True),
            "edit_manifest": save(block_path(block, "edits"), truth, compact=True),
            "anonymous": save(block_path(block, "anonymous"), anonymous, compact=True),
            "source_seed": src_seed, "design_seed": setup_seed, "source_draw": draws,
            "rejected_edit_draws": {" ".join(pair): n for pair, n in rejects.items()},
        }
    for locations in reserved.values():
        ordered = sorted(locations)
        assert len(ordered) == 80
        assert all(r != s or i + SOURCE_WIDTH <= j for (r, i), (s, j) in zip(ordered, ordered[1:]))
    manifest = {"blocks": blocks, "corpora": sources, "start_utc": utc_begin, "end_utc": utc(),
                "seconds": time.perf_counter() - clock}
    save(RESULTS / "replication_inputs.json", manifest)
    print({"blocks": len(blocks), "packets": 640, "seconds": manifest["seconds"]})


def score(block):
    utc_begin, clock = utc(), time.perf_counter()
    frozen = load(RESULTS / "replication_inputs.json")["blocks"][str(block)]
    for key in ("packets", "anonymous"):
        assert frozen[key] == record(block_path(block, key))
    packets = load(block_path(block, "packets"))
    known = {ident: KNOWN(row["intact"], row["alphabet"], *row["observed"])
             for ident, row in packets.items()}
    del packets
    anonymous = load(block_path(block, "anonymous"))
    unknown = {}
    for ident, row in anonymous.items():
        a, b, c = row["observed"]
        alphabet = row["alphabet"]
        unknown[ident] = {
            "AB": assess_ab(a, b, alphabet, ident),
            "C16": assess_abc(a, b, c[:BOUNDARY + 16], alphabet, ident),
            "C24": assess_abc(a, b, c, alphabet, ident),
        }
    seal = {
        "packets": frozen["packets"], "anonymous": frozen["anonymous"],
        "known_calls": save(block_path(block, "known_calls"), known, compact=True),
        "unknown_calls": save(block_path(block, "unknown_calls"), unknown, compact=True),
        "start_utc": utc_begin, "end_utc": utc(), "seconds": time.perf_counter() - clock,
    }
    save(RESULTS / f"replication_{block}_seal.json", seal)
    print({"block": block, "packets": len(known), "seconds": seal["seconds"]})


def register_counts(arm, prediction, stats):
    stats["assigned"] += 1
    stats["correct"] += prediction == arm
    stats["wrong_one_edit"] += prediction in TYPES and prediction != arm


def pass_rule(counts):
    final = counts["C24"]
    n = final["none"]["assigned"]
    gain = sum(final[arm]["correct"] - counts["AB"][arm]["correct"] for arm in TYPES)
    passed = all(final[arm]["correct"] >= 3 * n // 4 for arm in TYPES) and gain >= n // 4
    passed &= all(final[arm]["wrong_one_edit"] <= n // 16 for arm in ARMS[3:])
    return {"passes": passed, "net_new_correct": gain}


def label_state(rows, planting):
    status = Counter()
    witnessed = Counter()
    open_classes = Counter()
    concrete_and_open = set()
    matched, = [line for line in rows if line["script"] == planting]
    assert matched["status"] in ("viable", *CAPS)
    for row in rows:
        outcome = row["status"]
        status[outcome] += 1
        if outcome == "viable":
            witnessed[row["class"]] += 1
        elif outcome in CAPS:
            open_classes[row["class"]] += 1
        else:
            continue
        concrete_and_open.add(tuple(map(tuple, row["script"])))
    types = set(witnessed) | set(open_classes)
    only = next(iter(types)) if len(types) == len(witnessed) == 1 else None
    return only, witnessed, open_classes, concrete_and_open, status


def grade(block):
    utc_begin, clock = utc(), time.perf_counter()
    frozen = load(RESULTS / "replication_inputs.json")["blocks"][str(block)]
    seal = load(RESULTS / f"replication_{block}_seal.json")
    for name in ("packets", "anonymous", "known_calls", "unknown_calls"):
        assert seal[name] == record(block_path(block, name))
    assert frozen["edit_manifest"] == record(block_path(block, "edits"))
    packets, truth, known, unknown = (load(block_path(block, key))
                                     for key in ("packets", "edits", "known_calls", "unknown_calls"))
    books = {lang: REPLAY["LITERAL"]["book_index"](lang) for lang in CORPORA}
    menus, strata, sites, cases, cohorts = {}, Counter(), Counter(), {}, defaultdict(set)
    exact, names_free = defaultdict(Counter), defaultdict(Counter)
    audits = Counter()
    for ident, packet in packets.items():
        arm, language, density = (truth[ident][key] for key in ("arm", "language", "density"))
        text, alphabet = packet["intact"], packet["alphabet"]
        if text not in menus:
            menus[text] = REPLAY["independent_menu"](text, alphabet)
        menu = menus[text]
        planted = REPLAY["full_case"](packet, truth[ident], books[language], menu)
        strata[language, density, arm] += 1
        location = language, truth[ident]["source"]["rune"], truth[ident]["source"]["offset"]
        cohorts[location].add(arm)
        edits = truth[ident]["edits"]
        if arm in TYPES:
            sites[language, density, arm, edits[0][0]] += 1
        REPLAY["reduced_replay"](packet, known[ident], menu)
        audits["candidate_dispositions"] += len(menu)
        audits["planted_bodies"] += 3
        exact_calls = {}
        for stage, row in known[ident]["calls"].items():
            assert [arm, planted] in row["survivors"]
            n = len(row["survivors"])
            audits["known_positive_models"] += n
            register_counts(arm, row["call"], exact[stage, arm])
            exact_calls[stage] = row["call"]
        planting = [[site, kind] for site, kind, _ in edits]
        stage_detail, ab = {}, set()
        for stage in NAME_FREE:
            rows = unknown[ident][stage]
            declare, witnesses, opened, possible, status = label_state(rows, planting)
            if stage == "AB":
                ab = possible
            else:
                assert {tuple(map(tuple, row["script"])) for row in rows
                        if row["status"] == "viable"} <= ab
            for row in rows:
                if row["status"] == "viable":
                    if stage == "AB":
                        replay_ab(packet, row)
                    else:
                        literal_witness(packet, row, int(stage[1:]))
            count = names_free[stage, arm]
            register_counts(arm, declare, count)
            count["proven_rival"] += any(kind != arm for kind in witnesses)
            count["unresolved_classes"] += not set(opened) <= set(witnesses)
            audits["name_free_witnesses"] += sum(witnesses.values())
            audits["name_free_scripts"] += sum(status.values())
            audits["name_free_caps"] += sum(status[n] for n in CAPS)
            stage_detail[stage] = declare
        cases[ident] = {"arm": arm, "language": language, "density": density, "location": location,
                        "known": exact_calls, "unknown": stage_detail}
    assert len(menus) == len(cohorts) == 32 and all(kinds == set(ARMS) for kinds in cohorts.values())
    assert all(strata[lang, density, arm] == 8 for lang in CORPORA for density in EXCESSES for arm in ARMS)
    assert all(sites[lang, density, arm, site] == 2 for lang in CORPORA for density in EXCESSES
               for arm in TYPES for site in range(4))
    known_counts = {stage: {arm: exact[stage, arm] for arm in ARMS} for stage in STAGES}
    unknown_counts = {stage: {arm: names_free[stage, arm] for arm in ARMS} for stage in NAME_FREE}
    out = {
        "known": known_counts, "unknown": unknown_counts, "known_rule": pass_rule(known_counts),
        "unknown_rule": pass_rule(unknown_counts), "audits": audits, "cases": cases,
        "start_utc": utc_begin, "end_utc": utc(), "seconds": time.perf_counter() - clock,
    }
    save(RESULTS / f"replication_{block}_grade.json", out)
    print({"block": block, "known": out["known_rule"], "unknown": out["unknown_rule"],
           "audits": audits, "seconds": out["seconds"]})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "score", "grade"))
    parser.add_argument("block", nargs="?", type=int, choices=BLOCKS)
    args = parser.parse_args()
    if args.stage == "generate":
        generate()
    else:
        if args.block is None:
            parser.error("this stage requires a block number")
        {"score": score, "grade": grade}[args.stage](args.block)


if __name__ == "__main__":
    main()
