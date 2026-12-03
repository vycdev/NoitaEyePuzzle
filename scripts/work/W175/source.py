"""Recover active-stop tooth distances from Levine and Lewis's printed traffic."""

import argparse
from collections import Counter, defaultdict, deque
import json
import random

import screen

PLAIN, DISPLAY = screen.COMPONENTS
DIGITS = str.maketrans("0123456789", "OKEQZHSBLV")
# The first ciphertext table's IV:6 uses O in the reconciled W135 replay.
CIPHERS = (
    "YNEFT BEIGN WQMCL VNXDP AAYWC TPLBW ETRWW",
    "ZSIAQ WAPND SCPMS PIJZC CNYJO SGLUB ZQJYX",
    "AGOHK MAEZJ GJPZX AOTAV IZDXS OOSSK NSNGE",
    "BHQVG OKJLQ KPPZX CFXTM LIRQA KRNDE JXBMK",
    "CQWSO YFLTP QTSYQ UJLRB GOTUD SGRAY TJSGR",
    "DEZJB CGGOH EHSOY DINPB DHKNN CKRXN ASDVH",
    "EVSXH QPUPY VPXQV OMKGC CEAAW OJXAN ETNHB",
    "FZXLC BWOYQ ZYLVZ HGWEP SOJAB SNNCW TQHOQ",
    "FZXLC BHOYZ GQWZH DQODW AFJFT DABXM HWJIK",
)
# Plaintext readings remain literal, including the report's spellings.
READINGS = (
    "ZZ3643ZZ AUCH J F J SCHENKCHE J TRANSIT J",
    "ZZ3644ZZ F J FEDER X EUER J SCHREIBN J SECH",
    "ZZ3645ZZ F J BISAM X EURE J UEBERWEISG J BA",
    "ZZ3646ZZ LEVATAVIZZ58ZZ SEBASTIAN J AU",
    "ZZ3647ZZ F J JUWEL J MELDN J FOLGENDE J STI",
    "ZZ3648ZZ F J BISAM J BETR J HAIFISCHAKTION",
    "ZZ3649ZZ F J JUWEL J EUER ZZ3226ZZ U J ZZ12",
    "ZZ3651ZZ F J JUWEL J ZWISCHN J ZWEINUL J A",
    "ZZ3650ZZ ATLANTAVI ZZ392ZZ ECHRISTI J EN",
)
NORMALIZED = (
    "YNEFT BEIGN WQMCL VNXDP AAYWC TPLBW ETRWW",
    "YNEFT BFIGR NUIVN IEQYU UGAQX NZWSH YTQAD",
    "YNEFT BYIGR NRVGO YEQYM PGXOU EEUUT SUSNI",
    "YNEFT BXIGE XHHKM DSMOA GLPEU XPQVW IMYAP",
    "YNEFT BVIGR NGFBN ASIUO LTGAC FLUMB GSFLU",
    "YNEFT BIIGR NRVGO YSPUT YRWPP BWAZP XVYCR",
    "YNEFT BGIGR NGFBN ASVXP YYJJC AWFJO YMOTU",
    "YNEFT LHIGR NGFBN ASHPM CIDZL CUUTH JRAIR",
    "YNEFT LAIGN SRHNA ORIOH ZYDYJ OZLEW AHDVQ",
)
EXPLICIT = {
    # Page 6's basic-notch table and pages 6–9's stated distances.
    (48, 49): 4, (49, 51): 6, (51, 52): 4, (52, 2): 9,
    (2, 5): 10, (5, 7): 6, (7, 8): 4, (8, 10): 7,
    (10, 12): 7, (12, 15): 9, (15, 17): 8,
}
CAP = 500_000
SEED = screen.SEED + 100
MODULUS = 26


def squeeze(value):
    return "".join(value.split())


def pair_rows(skip="J"):
    result = []
    for cipher, plain in zip(CIPHERS, READINGS):
        annotated = "".join(skip if token == "J" else token for token in plain.split())
        cipher, plain = squeeze(cipher), annotated.translate(DIGITS)
        assert len(cipher) == 35 and set(cipher) <= set(DISPLAY)
        available = min(len(cipher) - 1, len(plain))
        result.append((cipher[:available + 1], plain[:available]))
    return result


def observe(rows, skip="J"):
    votes = defaultdict(list)
    for row, (cipher, text) in enumerate(rows, 1):
        rotation = [DISPLAY.index(c) - PLAIN.index(p.upper()) for c, p in zip(cipher[1:], text)]
        # Derive the same motion by rotating a fresh ring against the paired letters.
        independently = []
        for c, p in zip(cipher[1:], text):
            wheel = deque(DISPLAY)
            for displacement in range(MODULUS):
                if wheel[PLAIN.index(p.upper())] == c:
                    independently.append(displacement)
                    break
                wheel.rotate(1)
        assert [(-d) % MODULUS for d in rotation] == independently
        phase = 0
        for cell, char in enumerate(text[:-1]):
            advances = 1 + (char == skip)
            residue = (rotation[cell] - rotation[cell + 1]) % MODULUS
            assert residue == (independently[cell + 1] - independently[cell]) % MODULUS
            votes[phase, advances].append((row, cell, residue))
            phase = (phase + advances) % len(screen.SCREWS)
    return dict(votes)


def fixed_residues(votes):
    result = {}
    for interval, evidence in votes.items():
        counts = Counter(residue for _, _, residue in evidence)
        majority, count = counts.most_common(1)[0]
        if count >= 2 and 3 * count >= 2 * len(evidence):
            result[interval] = majority
    return result


def domains(residues, explicit):
    gaps = screen.gaps(screen.SCREWS)
    values = []
    for k, (a, b, d) in enumerate(zip(screen.SCREWS, (*screen.SCREWS[1:], screen.SCREWS[0]), gaps)):
        known = explicit.get((a, b))
        values.append([w for w in range(3 * d, 5 * d + 1)
                       if (known is None or known == w)
                       and ((k, 1) not in residues or w % MODULUS == residues[k, 1])])
    return values


def allowed_pair(index, previous, next_value, residues):
    observed = residues.get((index, 2))
    return observed is None or (previous + next_value) % MODULUS == observed


def independent_count(choices, residues, total):
    """Count complete circular assignments using dynamic programming over the last gap and sum."""
    count = 0
    for first in choices[0]:
        frontier = Counter({(first, first % MODULUS): 1})
        for i, current in enumerate(choices[1:]):
            grown = Counter()
            for (prev, subtotal), multiplicity in frontier.items():
                for step in current:
                    if allowed_pair(i, prev, step, residues):
                        grown[step, (subtotal + step) % MODULUS] += multiplicity
            frontier = grown
        count += sum(num for (last, subtotal), num in frontier.items()
                     if subtotal == total and allowed_pair(len(choices) - 1, last, first, residues))
    return count


def infer(votes, explicit, total):
    residues = fixed_residues(votes)
    choices = domains(residues, explicit)
    solutions = []
    nodes = 0

    def visit(path, subtotal):
        nonlocal nodes
        nodes += 1
        if nodes > CAP:
            raise TimeoutError("Historical source enumeration exceeded the frozen node cap")
        i = len(path)
        if i == len(choices):
            if subtotal % MODULUS == total and allowed_pair(i - 1, path[-1], path[0], residues):
                solutions.append(path)
            return
        for value in choices[i]:
            if not path or allowed_pair(i - 1, path[-1], value, residues):
                visit((*path, value), subtotal + value)

    visit((), 0)
    assert len(solutions) == independent_count(choices, residues, total)
    return solutions, nodes


def rotate_encode(text, indicator, schedule, skip="J"):
    """Recreate one message starting with its independently positioned ring."""
    wheel = deque(DISPLAY)
    while wheel[PLAIN.index("I")] != indicator:
        wheel.rotate(1)
    raw = [indicator]
    clock = 0
    for char in text:
        raw.append(wheel[PLAIN.index(char.upper())])
        for _ in range(1 + (char == skip)):
            wheel.rotate(schedule[clock])
            clock = (clock + 1) % len(schedule)
    return "".join(raw)


def fine_weights(schedule):
    """Return one equivalent per-notch refinement for independent physical replay."""
    weights = [0] * 52
    for step, (notches, _) in zip(schedule, screen.wheel_replay.stops(screen.SCREWS, screen.SCREWS[0])):
        extra = step - 3 * len(notches)
        for notch in notches:
            add = min(extra, 2)
            weights[notch - 1] = 3 + add
            extra -= add
        assert extra == 0
    assert min(weights) >= 3 and max(weights) <= 5 and sum(weights) == sum(schedule)
    return tuple(weights)


def replay(row, schedule, skip="J"):
    cipher, text = row
    raw = rotate_encode(text, cipher[0], schedule, skip)
    # This route walks individual notches and computes expected rotation through the same wheel.
    physical = deque(DISPLAY)
    physical.rotate(PLAIN.index("I") - DISPLAY.index(cipher[0]))
    stops = screen.wheel_replay.stops(screen.SCREWS, screen.SCREWS[0])
    weights = fine_weights(schedule)
    check = [cipher[0]]
    for char in text:
        check.append(physical[PLAIN.index(char.upper())])
        for _ in range(1 + (char == skip)):
            traversed, _ = next(stops)
            for notch in traversed:
                physical.rotate(weights[notch - 1])
    assert raw == "".join(check)
    return [{"body_index": i, "expected": expected, "replayed": have}
            for i, (expected, have) in enumerate(zip(cipher[1:], raw[1:])) if expected != have]


def simulate_source(skip):
    rng = random.Random(SEED + (skip == "j"))
    false_cells = 0
    cells = 0
    for i in range(16):
        weights = rng.choices((3, 4, 5), k=52)
        truth = tuple(sum(weights[p - 1] for p in walked) for _, (walked, _) in
                      zip(screen.SCREWS, screen.wheel_replay.stops(screen.SCREWS, screen.SCREWS[0])))
        rows = []
        for j in range(4):
            text = "".join(rng.choices(PLAIN if skip == "J" else PLAIN + skip, k=140))
            indicator = DISPLAY[(i + j) % MODULUS]
            ciphertext = rotate_encode(text, indicator, truth, skip)
            rows.append((ciphertext, text))
        votes = observe(rows, skip)
        solutions, _ = infer(votes, {}, sum(truth) % MODULUS)
        assert solutions == [truth]
        assert not any(replay(row, truth, skip) for row in rows)
        false_schedule = (truth[0] + 1, *truth[1:])
        false_cells += sum(len(replay(row, false_schedule, skip)) for row in rows
                           if false_schedule[0] <= 5 * screen.gaps(screen.SCREWS)[0])
        cells += sum(len(text) for _, text in rows)
    # An absolute unit notch cannot carry a six-tooth advance.
    bad = {(0, 1): [(1, 0, 6), (2, 0, 6)]}
    assert infer(bad, {}, 3)[0] == []
    return {"packets": 16, "rows": 64, "cells": cells, "off_by_one_decoy_mismatches": false_cells}


def normalized_audit():
    mismatches = []
    for row, (source, normalized) in enumerate(zip(CIPHERS, NORMALIZED), 1):
        source, normalized = squeeze(source), squeeze(normalized)
        assert len(source) == len(normalized) == 35
        delta = DISPLAY.index(normalized[0]) - DISPLAY.index(source[0])
        for i, (raw, seen) in enumerate(zip(source, normalized)):
            expected = DISPLAY[(DISPLAY.index(raw) + delta) % MODULUS]
            if seen != expected:
                mismatches.append({"message": row, "raw_index": i, "raw": raw,
                                   "normalized": seen, "expected_normalized": expected})
    return {"cells": 35 * len(CIPHERS), "mismatches": mismatches}


def run(token_rule=False, source_closure=False):
    start, tick = screen.START(), screen.STOP()
    section = 3 if source_closure else 2 if token_rule else 1
    skip = "j" if section >= 2 else "J"
    note = screen.NOTE.read_bytes().split(f"### Follow-up {section} protocol".encode(), 1)[1]
    protocol = note.split(b"\n### ", 1)[0].split(b"\n## ", 1)[0].strip()
    controls = simulate_source(skip)
    rows = pair_rows(skip)
    votes = observe(rows, skip)
    if source_closure:
        weights = {**EXPLICIT, (47, 48): 3}
        totals = (3, 23)
        # A forced 52-notch ring of threes must close at zero mod 26.
        forced = {(a, b): 3 * g for a, b, g in
                  zip(screen.SCREWS, (*screen.SCREWS[1:], screen.SCREWS[0]), screen.gaps(screen.SCREWS))}
        assert len(infer({}, forced, 0)[0]) == 1 and not infer({}, forced, 23)[0]
    else:
        weights, totals = EXPLICIT, (3,)

    def try_totals(evidence):
        arms = [infer(evidence, weights, total) for total in totals]
        return [answer for found, _ in arms for answer in found], sum(cost for _, cost in arms)

    candidates, nodes = try_totals(votes)
    held_out = []
    for excluded in range(1, len(rows) + 1):
        remaining = {interval: [v for v in obs if v[0] != excluded]
                     for interval, obs in votes.items()}
        remaining = {interval: value for interval, value in remaining.items() if value}
        keep, cost = try_totals(remaining)
        held_out.append({"omitted": excluded, "same_unique_candidate": bool(len(keep) == 1 and keep == candidates),
                         "candidate_count": len(keep), "nodes": cost})
    excerpt_cipher_end = (11, 12, 12, 11, 12, 12, 12, 12, 11)
    assert sum(length - 1 for length in excerpt_cipher_end) == 96
    replays = []
    for schedule in candidates:
        errors = [replay(row, schedule, skip) for row in rows]
        early = [error for end, row in zip(excerpt_cipher_end, errors)
                 for error in row if error["body_index"] < end - 1]
        replays.append({"schedule": schedule, "total_teeth": sum(schedule),
                        "body_mismatches": errors, "excerpt_mismatches": early})
    option = " --source-closure" if source_closure else " --token-rule" if token_rule else ""
    record = {
        "command": "python3 -B scripts/work/W175/source.py" + option,
        "start": start, "end": screen.START(), "elapsed_seconds": screen.STOP() - tick,
        "public_source": "https://cryptocellar.org/kryha/nr2417.pdf",
        "protocol": screen.precedent.pin(protocol), "controls": controls,
        "weighted_gap_constraints": [[a, b, step] for (a, b), step in weights.items()],
        "circular_total_residues": totals,
        "printed_body_lengths": [len(text) for _, text in rows],
        "votes": [{"start_screw": screen.SCREWS[k], "advances": n, "evidence": evidence,
                   "fixed_residue": fixed_residues(votes).get((k, n))}
                  for (k, n), evidence in sorted(votes.items())],
        "nodes": nodes, "candidates": replays, "leave_one_message_out": held_out,
        "qualifies": (len(candidates) == 1 and all(row["same_unique_candidate"] for row in held_out)
                      and not replays[0]["excerpt_mismatches"]),
    }
    if source_closure:
        record["normalized_audit"] = normalized_audit()
    output = ("historical_closure.json" if source_closure else
              "historical_tokens.json" if token_rule else "historical_schedule.json")
    print(json.dumps(screen.precedent.write_json(screen.RESULTS / output, record)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    opts = parser.add_mutually_exclusive_group()
    opts.add_argument("--token-rule", action="store_true")
    opts.add_argument("--source-closure", action="store_true")
    args = parser.parse_args()
    run(args.token_rule, args.source_closure)
