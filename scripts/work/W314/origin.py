"""Follow-up F. Full synthetic origin census with a fixed external 66."""

import itertools
import signal
import time
from collections import Counter

from check import verify_census, verify_frame
from clock import (
    BULK, OUT, frame, gear, gear_audit, rng_for, sampling, search, solve_ticket,
)
from source_capacity import Capped, expire

CPU_SECONDS = 300


def schedule(length, key, origin):
    delta, phases = key
    return [
        (gear.BASE[step % gear.HALF]
         + (delta if step % gear.PERIOD >= gear.HALF and step % gear.HALF in phases else 0))
        % gear.MOD for step in range(origin, origin + length)
    ]


def replay(text, key, origin):
    delta, phases = key
    return [
        [66, *((plain + shift + (delta if bank and phase in phases else 0)) % gear.MOD
               for plain, (bank, phase, shift) in zip(
                   body, itertools.islice(gear_audit.clock(len(body) + origin), origin, None)
               ))]
        for body in text
    ]


def prove_separation():
    weights = Counter(t % gear.PERIOD for n in frame.PAYLOAD for t in range(n))
    count_by_position = [
        sum(max(0, 1 + (n - 1 - position) // gear.PERIOD) for n in frame.PAYLOAD)
        for position in range(gear.PERIOD)
    ]
    assert [weights[i] for i in range(gear.PERIOD)] == count_by_position
    assert len(set(gear.BASE)) == gear.HALF
    non_aligned_min = sum(frame.PAYLOAD) - sum(sorted(weights.values(), reverse=True)[:8])
    options = [
        list(itertools.combinations(range(lo, lo + gear.HALF), gear.DOSE))
        for lo in (0, gear.HALF)
    ]
    ranges = [min((sum(weights[phase] for phase in phases), phases) for phases in choices)
              for choices in options]
    half_turn_min = sum(pair[0] for pair in ranges)
    phase1 = make_witness((45, (0, 4, 8, 16)), (38, (0, 1, 5, 9)), 1)
    left = [phase - gear.HALF for phase in ranges[1][1]]
    right = list(ranges[0][1])
    half = make_witness((1, left), (1, right), gear.HALF)
    assert phase1["changed"] >= non_aligned_min and half["changed"] == half_turn_min
    return {"period_position_counts": count_by_position,
            "non_aligned_key_pair_distance_floor": non_aligned_min,
            "half_turn_minimum": half_turn_min,
            "one_tick_witness": phase1, "half_turn_witness": half}


def make_witness(key_a, key_b, origin):
    packet, first, second = [], [], []
    palette = gear.PALETTES["FI"]
    for length in frame.PAYLOAD:
        cipher, a, b = [66], [], []
        for x, y in zip(schedule(length, key_a, 0), schedule(length, key_b, origin)):
            legal = {(x + rank) % gear.MOD for rank in palette} & {
                (y + rank) % gear.MOD for rank in palette}
            rank = min(legal - {cipher[-1]})
            cipher.append(rank)
            a.append((rank - x) % gear.MOD)
            b.append((rank - y) % gear.MOD)
        packet.append(cipher)
        first.append(a)
        second.append(b)
    verify_frame(packet)
    assert replay(first, key_a, 0) == replay(second, key_b, origin) == packet
    return {"keys": [key_a, key_b], "second_origin": origin, "changed": frame.hamming(first, second),
            "cipher_sha256": gear.digest(gear.dumps(packet))}


def draw_origin_plant(edition, key, origin, used, rng):
    windows, texts, ciphers, proposals = [], [], [], []
    for name, length in zip(gear.BODIES, frame.PAYLOAD):
        adjustment = schedule(length, key, origin)
        for attempt in range(1, frame.SOURCE_DRAWS + 1):
            window, text = sampling.draw_window(edition, gear.CALIBRATION, length, used + windows, rng)
            cipher = [66, *((p + shift) % gear.MOD for p, shift in zip(text, adjustment))]
            if not frame.repeats(cipher):
                break
        else:
            raise sampling.Exhausted(f"Source proposal cap at {name}")
        windows.append(window)
        texts.append(list(text))
        ciphers.append(cipher)
        proposals.append(attempt)
    used.extend(windows)
    verify_frame(ciphers)
    assert replay(texts, key, origin) == ciphers
    return {"windows": windows, "text": texts, "cipher": ciphers, "source_proposals": proposals}


def all_cases(books):
    previous = gear.read(BULK / "tight_euler_cases.json")
    cases = {ticket: {**payload, "origin": 0} for ticket, payload in previous.items()}
    for language, book in books.items():
        used = [tuple(window) for payload in previous.values()
                if payload["cipher"] is not None and payload["language"] == language
                for window in payload["windows"]]
        for origin in (1, gear.HALF):
            key = sampling.sample_key(rng_for("origin", origin, language, "key"))
            try:
                payload = draw_origin_plant(book, key, origin, used,
                                            rng_for("origin", origin, language, "source"))
            except sampling.Exhausted as exc:
                payload = {"cipher": None, "error": str(exc)}
            cases[f"F-{language}-{origin:02}"] = {
                "origin": origin, "key": key, "language": language, **payload,
            }
    return cases


def count_at_origin(packet, origin):
    observed = [set() for _ in range(gear.PERIOD)]
    independent = [[] for _ in range(gear.PERIOD)]
    for body in packet:
        for index, rank in enumerate(body[1:], origin):
            phase = index % gear.PERIOD
            observed[phase].add((rank - gear.BASE[phase % gear.HALF]) % gear.MOD)
        advanced = itertools.islice(gear_audit.clock(len(body) - 1 + origin), origin, None)
        for rank, (bank, phase, shift) in zip(body[1:], advanced):
            independent[bank * gear.HALF + phase].append((rank, shift))
    menu = {}
    for language, palette in gear.PALETTES.items():
        possible_by_rank = [sum(1 << ((rank - letter) % gear.MOD) for letter in palette)
                            for rank in range(gear.MOD)]
        domains = [(1 << gear.MOD) - 1] * gear.PERIOD
        for phase, ranks in enumerate(observed):
            for rank in ranks:
                domains[phase] &= possible_by_rank[rank]
        bounds = search.phase_masks(domains)
        candidates = set() if bounds is None else {
            (delta, phases) for delta in range(1, gear.MOD)
            for phases, mask in gear.SUBSETS if search.permitted(mask, delta, bounds)
        }
        assert candidates == gear_audit.independent_census(independent, palette)
        legal = {}
        for key in sorted(candidates):
            text = [[(rank - shift) % gear.MOD for rank, shift in
                     zip(body[1:], schedule(len(body) - 1, key, origin))] for body in packet]
            assert all(set(body) <= palette for body in text)
            assert replay(text, key, origin) == packet
            legal[key] = text
        menu[language] = legal
    return menu


def inspect(case, tables, audit, cutoffs):
    packet, true_origin = case["cipher"], case["origin"]
    verify_frame(packet)
    row = {"status": "complete", "true_origin": true_origin, "language": case["language"],
           "key": case["key"], "accounted_cells": gear.PERIOD * gear.SIZE * len(gear.PALETTES)}
    assert replay(case["text"], case["key"], true_origin) == packet
    rows = {}
    for candidate_origin in range(gear.PERIOD):
        allowed = count_at_origin(packet, candidate_origin)
        if candidate_origin == true_origin:
            d, phases = case["key"]
            assert allowed[case["language"]][(d, tuple(phases))] == case["text"]
        rows[candidate_origin] = {
            language: [{"key": key, "correct": 1018 - frame.hamming(text, case["text"])}
                       for key, text in paths.items()]
            for language, paths in allowed.items()
        }
    row["legal_origins"] = [origin for origin, pools in rows.items() if any(pools.values())]
    row["censuses"] = {origin: rows[origin] for origin in row["legal_origins"]}
    result = None
    if true_origin:
        result = solve_ticket(packet, tables, cutoffs)
        verified = verify_census(packet, result, audit, cutoffs)
        assert verified["palette_counts"] == {lang: len(candidates)
                                              for lang, candidates in rows[0].items()}
        row["zero_origin_offered"] = result["offer"] is not None
    return row, result


def main():
    began = gear.utc()
    cpu_start = time.process_time()
    counts = gear_audit.independent_counts(gear_audit.independent_books())
    tables, audit = search.models(counts), gear_audit.independent_scores(counts)
    books = gear_audit.independent_books()
    cutoffs = gear.read(OUT / "freeze.json")["cutoffs"]
    prior = signal.signal(signal.SIGPROF, expire)
    receipts, solved, proof = {}, {}, {}
    status = "complete"
    try:
        signal.setitimer(signal.ITIMER_PROF, CPU_SECONDS)
        proof = prove_separation()
        cases = all_cases(books)
        for ticket, case in sorted(cases.items()):
            if case["cipher"] is None:
                receipts[ticket] = {"status": "source-cap", "error": case["error"]}
                continue
            receipts[ticket], raw = inspect(case, tables, audit, cutoffs)
            if raw is not None:
                solved[ticket] = raw
            print(ticket, receipts[ticket]["true_origin"], receipts[ticket]["legal_origins"],
                  flush=True)
    except Capped:
        status = "cpu-cap"
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, prior)
    gear.write(OUT / "origin.json", {
        "started": began, "finished": gear.utc(), "cpu_seconds": time.process_time() - cpu_start,
        "cpu_cap": CPU_SECONDS, "status": status, "proof": proof, "rows": receipts,
        "solution_sha256": gear.write(BULK / "origin_solved.json", {"rows": solved}),
    })


if __name__ == "__main__":
    main()
