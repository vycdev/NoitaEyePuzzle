"""Exhaust the anchored start mask when only the glyph order is supplied."""

import argparse
from collections import Counter
from functools import reduce
from itertools import combinations, permutations
from operator import and_
from pathlib import Path
from random import Random
from time import perf_counter, process_time

import wire395 as wire_check


DRIVER = wire_check.DRIVER
BULK, RESULTS, NOTE = wire_check.MAIN_BULK, wire_check.MAIN_RESULTS, wire_check.NOTE
NAMESPACE = "W395|starts"
CAP = 10.0
SURVIVOR_RESERVE = 3.25


def binary_starts(mask, bodies, offset):
    return [0, *(offset * ((mask >> bit) & 1) for bit in reversed(range(bodies - 1)))]


def mask_domains(wire, deck, length, alphabet):
    width = len(deck)
    inverse = {label: rank for rank, label in enumerate(deck)}
    full = (1 << width) - 1
    legal = {label: sum(1 << ((rank - letter) % width) for letter in range(alphabet))
             for label, rank in inverse.items()}
    return [[reduce(and_, (legal[g] for g in row[1 + phase::length]), full)
             for phase in range(length)] for row in wire]


def inverse_domains(wire, deck, period, alphabet):
    read_tables = [set((deck[shift:] + deck[:shift])[:alphabet]) for shift in range(len(deck))]
    result = []
    for row in wire:
        by_phase = [set() for _ in range(period)]
        for i, glyph in enumerate(row[1:]):
            by_phase[i % period].add(glyph)
        result.append([{shift for shift, bank in enumerate(read_tables) if seen <= bank} for seen in by_phase])
    return result


def unary_menu(wire, deck, period, alphabet, offset):
    bits = mask_domains(wire, deck, period, alphabet)
    slots = inverse_domains(wire, deck, period, alphabet)
    for fast, literal in zip(bits, slots):
        assert fast == [sum(1 << s for s in domain) for domain in literal]
    allowed = []
    for mask in range(1 << (len(wire) - 1)):
        starts = binary_starts(mask, len(wire), offset)
        alternate = [int(bit) * offset for bit in f"{mask:0{len(wire)}b}"]
        assert alternate == starts
        culled = []
        for phase in range(period):
            quick = reduce(and_, (row[(phase - start) % period] for row, start in zip(bits, starts)))
            literal = set.intersection(*(row[(phase - start) % period] for row, start in zip(slots, alternate)))
            assert quick == sum(1 << shift for shift in literal)
            if not quick:
                culled.append(phase)
        allowed.append(culled[0] if culled else None)
    return allowed


def decisions(packet, period, offset):
    wire, deck, alphabet = (packet[key] for key in ("wire", "deck", "alphabet"))
    began = process_time()
    empty = unary_menu(wire, deck, period, alphabet, offset)
    unary_time = process_time() - began
    started_search = process_time()
    checked = {}
    for mask, conflict in enumerate(empty):
        if conflict is not None:
            continue
        left = CAP - (process_time() - started_search)
        if left <= SURVIVOR_RESERVE:
            checked[mask] = {"status": "cap", "reason": "ticket CPU budget"}
            continue
        starts = binary_starts(mask, len(wire), offset)
        fragments = list(wire_check.fragments(wire, starts, "full"))
        detail = wire_check.decide(fragments, deck, period, alphabet)
        assert detail["cells"] == sum(map(len, wire)) - len(wire)
        assert all(detail["domain_sizes"])
        checked[mask] = detail
    search_time = process_time() - started_search
    assert search_time <= CAP
    candidates = [m for m, result in checked.items() if result["status"] == "satisfiable"]
    unresolved = [m for m, result in checked.items() if result["status"] == "cap"]
    status = "admit" if candidates else "unresolved" if unresolved else "reject"
    return {"status": status, "unary_first_conflict": empty, "survivors": checked,
            "admissible_masks": candidates, "unresolved_masks": unresolved,
            "unary_cpu_seconds": unary_time, "search_cpu_seconds": search_time}


def emit(deck, shifts, source, phase):
    return [len(deck)] + [deck[(plain + shifts[(phase + j) % len(shifts)]) % len(deck)]
                           for j, plain in enumerate(source)]


def tiny():
    stream = Random("W395|starts|tiny")
    summary = {}
    for period, length, alphabet in ((4, 5, 3), (6, 7, 4)):
        keys = sorted({key for subset in combinations(range(length), period // 2)
                       for key in permutations([s for s in subset for _ in range(2)])})
        counts = Counter()
        for trial in range(18):
            deck = stream.sample(range(length), length)
            key = stream.choice(keys) if trial % 2 == 0 else stream.sample(range(length), period)
            start_mask = stream.randrange(1, 4)
            start = binary_starts(start_mask, 3, period // 2)
            wire = []
            for b, phase in enumerate(start):
                source = []
                for _ in range(5 + (trial + b) % 4):
                    source.append(stream.choice([x for x in range(alphabet) if not source or x != source[-1]]))
                wire.append(emit(deck, key, source, phase))
            packet = {"wire": wire, "deck": deck, "alphabet": alphabet}
            found = decisions(packet, period, period // 2)
            rotated = decisions(dict(packet, deck=deck[2:] + deck[:2]), period, period // 2)
            exact = []
            for mask in range(4):
                blocks = list(wire_check.fragments(wire, binary_starts(mask, len(wire), period // 2), "full"))
                if wire_check.exhaustive(blocks, deck, period, alphabet, keys):
                    exact.append(mask)
            assert exact == found["admissible_masks"] == rotated["admissible_masks"]
            assert found["unary_first_conflict"] == rotated["unary_first_conflict"]
            assert not found["unresolved_masks"] and not rotated["unresolved_masks"]
            if trial % 2 == 0:
                assert start_mask in exact
            counts[found["status"]] += 1
            counts["checked_masks"] += 4
        assert counts["admit"] and counts["reject"]
        summary[period] = dict(counts)
    deck, key = list(range(7)), [0, 0, 2, 2]
    packet = emit(deck, key, [0, 1, 2, 0, 1, 2], 0)
    blocks = list(wire_check.fragments([packet], [0], "full"))
    wire_check.replay_witness(blocks, deck, key, 3)
    bad_cases = [(blocks, [0, 0, 2, 3])]
    for position in (1, 4):
        edited = packet.copy()
        edited[position] = (key[(position - 1) % 4] + 3) % 7
        bad_cases.append((list(wire_check.fragments([edited], [0], "full")), key))
    for fragments, altered_key in bad_cases:
        try:
            wire_check.replay_witness(fragments, deck, altered_key, 3)
        except AssertionError:
            continue
        raise AssertionError("altered witness passed")
    return {"cases": summary, "rejected_witness_edits": len(bad_cases)}


def prepare(drivers):
    rules = drivers["protocol"]
    source = BULK / "quartets.json"
    expected = rules.read(RESULTS / "generation.json")["sha256"][source.name]
    assert rules.sha(source) == expected
    a = rules.read(RESULTS / "wire_freeze_r2.json")
    assert a["code_sha256"] == rules.sha(Path(wire_check.__file__))
    section = NOTE.read_text(encoding="utf-8").split("### Follow-up C", 1)[1].split("\n### ", 1)[0].split("\n## ", 1)[0]
    rules.store(RESULTS / "starts_freeze.json", {"utc": DRIVER["stamp"](), "protocol": "### Follow-up C" + section,
                "code_sha256": rules.sha(Path(__file__)), "wire_check_sha256": a["code_sha256"],
                "quartets_sha256": expected, "survivor_cpu_seconds_per_ticket": CAP,
                "survivor_window_reserve": SURVIVOR_RESERVE})
    packets = []
    for case in rules.read(source)["cases"]:
        if case["status"] != "complete":
            continue
        lang, index = case["language"], case["index"]
        for arm, wire in dict(case["wires"], euler=case["euler_panels"]).items():
            token = rules.ticket(NAMESPACE, lang, index, arm)
            packets.append({"id": token, "wire": wire, "deck": case["glyph_order"], "alphabet": wire_check.ALPHABETS[lang]})
    rules.seeded(NAMESPACE, "order").shuffle(packets)
    path = BULK / "starts_packets.json"
    rules.store(path, packets)
    rules.store(RESULTS / "starts_input_seal.json", {"sha256": rules.sha(path), "tickets": len(packets)})


def solve(drivers):
    rules = drivers["protocol"]
    frozen = rules.read(RESULTS / "starts_freeze.json")
    assert frozen["code_sha256"] == rules.sha(Path(__file__))
    assert frozen["wire_check_sha256"] == rules.sha(Path(wire_check.__file__))
    path = BULK / "starts_packets.json"
    offered = rules.read(RESULTS / "starts_input_seal.json")
    assert rules.sha(path) == offered["sha256"]
    tiny_report = tiny()
    start = perf_counter()
    results = {packet["id"]: decisions(packet, rules.PHASES, rules.OFFSET) for packet in rules.read(path)}
    assert len(results) == offered["tickets"]
    destination = BULK / "starts_sealed.json"
    rules.store(destination, results)
    rules.store(RESULTS / "starts_result_seal.json", {"input_sha256": offered["sha256"], "score_sha256": rules.sha(destination),
                "tiny": tiny_report, "wall_seconds": perf_counter() - start})


def grade(drivers):
    rules, packets = drivers["protocol"], drivers["packets395"]
    seal = rules.read(RESULTS / "starts_result_seal.json")
    destination = BULK / "starts_sealed.json"
    assert rules.sha(destination) == seal["score_sha256"]
    assert rules.sha(BULK / "starts_packets.json") == seal["input_sha256"]
    solved = rules.read(destination)
    encountered, rows = set(), []
    for case in rules.read(BULK / "quartets.json")["cases"]:
        lang, index = case["language"], case["index"]
        row = {"language": lang, "index": index, "status": case["status"], "true_mask": case.get("mask")}
        rows.append(row)
        if case["status"] != "complete":
            continue
        for arm in packets.ARMS:
            token = rules.ticket(NAMESPACE, lang, index, arm)
            encountered.add(token)
            row[arm] = solved[token]
    assert encountered == solved.keys()
    summary = {}
    for lang in packets.EDITIONS:
        arms = {}
        for arm in packets.ARMS:
            same = [row for row in rows if row["language"] == lang and arm in row]
            counts = dict(Counter(row[arm]["status"] for row in same))
            if not same:
                arms[arm] = {"decisions": counts}
                continue
            arms[arm] = {"decisions": counts,
                         "total_masks_pruned": sum(sum(v is not None for v in row[arm]["unary_first_conflict"]) for row in same),
                         "admits_true_mask": sum(row["true_mask"] in row[arm]["admissible_masks"] for row in same),
                         "uniquely_true_mask": sum(row[arm]["admissible_masks"] == [row["true_mask"]] and
                                                   not row[arm]["unresolved_masks"] for row in same)}
        positive = arms["paired"]["decisions"].get("admit", 0)
        negative = [arms[arm]["decisions"].get("reject", 0) for arm in packets.ARMS[1:]]
        summary[lang] = {"arms": arms, "qualifies": positive >= 6 and all(n >= 7 for n in negative)}
    rules.store(RESULTS / "starts_audit.json", {"summary": summary, "cases": rows})
    print(summary)


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("stage", choices=("prepare", "solve", "grade"))
    stage = args.parse_args().stage
    drivers = DRIVER["load_modules"](BULK, RESULTS)
    {"prepare": prepare, "solve": solve, "grade": grade}[stage](drivers)


if __name__ == "__main__":
    main()
