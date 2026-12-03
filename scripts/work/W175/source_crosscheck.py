"""Check whether both published Kryha traffic sets fit a common physical wheel."""

from collections import defaultdict, deque
from itertools import product
import json
from math import prod
import random
import time

import screen
import source

SEPTEMBER_SCREWS = (43, 44, 45, 47, 49, 51, 52, 1, 3, 4, 7, 8, 10, 11,
                    12, 16, 17, 19, 22, 23, 24, 27, 31, 33, 36, 39, 40, 42)
SEPTEMBER_PLAIN = "GONDELFAHRTXIMZWSJUBVYCKPQ"
SEPTEMBER_DISPLAY = "MUSIKANTEXHVRQFBDPLJWGOZYC"
SEPTEMBER_CIPHER = (
    "QDVJT ZXVNP YQCCQ NMTMK SNMOQ AJVOG EERZK",
    "RBHLN ODHAP DSMFL RRMOR SFVNM IZFBG HAQBI",
    "SAMEO RXMGD LGGVV RRADM VCJOO PXAZB FZMCB",
    "THAQU PMAMH QYYYL BCTSI MUNZV UZFJV MLNIU",
)
SEPTEMBER_READINGS = (
    "ZZ 3765 ZZ F J BISAM X PORTPARTIEN J P J EINS",
    "ZZ 3766 ZZ ATLANTAVI ZZ 512 ZZ OLGA J ZWEI E",
    "ZZ 3767 ZZ SCHIRM J HANSEN X VERLADGN J ATL",
    "ZZ 3768 ZZ LIFT J UNSER ZZ 3764 ZZ X VERANLA",
)
DIRECT_NOTCHES = (5, 3, 3, 3, 3, 4, 3, 3, 4, 5)
ORDER = tuple(range(48, 53)) + tuple(range(1, 48))
POSITION = {notch: index for index, notch in enumerate(ORDER)}
CAP = 2_000_000
CPU_CAP = 360
SEED = screen.SEED + 400


def source_rows():
    result = []
    for cipher, text in zip(SEPTEMBER_CIPHER, SEPTEMBER_READINGS):
        raw = source.squeeze(cipher)[1:]
        plain = "".join("j" if word == "J" else word for word in text.split()).translate(source.DIGITS)
        assert len(raw) >= len(plain)
        result.append((raw[:len(plain)], plain))
    return result


def tooth_intervals(weights, screws):
    steps = screen.wheel_replay.stops(screws, screws[0])
    return tuple(sum(weights[p - 1] for p in visited) for _, (visited, _) in zip(screws, steps))


def september_constraints(rows):
    votes = defaultdict(list)
    for r, (cipher, plain) in enumerate(rows, 1):
        rotation = [(SEPTEMBER_PLAIN.index(p.upper()) - SEPTEMBER_DISPLAY.index(c)) % 26
                    for p, c in zip(plain, cipher)]
        phase = 0
        for cell, char in enumerate(plain[:-1]):
            hop = 1 + (char == "j")
            residue = (rotation[cell + 1] - rotation[cell]) % 26
            votes[phase, hop].append((r, cell, residue))
            phase = (phase + hop) % len(SEPTEMBER_SCREWS)
    intervals = [(hole, hole % 52 + 1, distance, None)
                 for hole, distance in zip(range(43, 53), DIRECT_NOTCHES)]
    intervals.extend((SEPTEMBER_SCREWS[p], SEPTEMBER_SCREWS[(p + hop) % len(SEPTEMBER_SCREWS)], w, 26)
                     for (p, hop), w in source.fixed_residues(votes).items())
    return intervals, votes


def anchors_for(august_gaps):
    anchors = {0: 0}
    total = 0
    for p, step in enumerate(august_gaps):
        total += step
        destination = screen.SCREWS[(p + 1) % len(screen.SCREWS)]
        anchors[POSITION[destination] or 52] = total
    return anchors


def prefix_search(august_gaps, intervals, deadline):
    anchors = anchors_for(august_gaps)
    total = anchors[52]
    constraints = defaultdict(list)
    for a, b, step, modulus in intervals:
        i, j = POSITION[a], POSITION[b]
        if i > j:
            i, j, step = j, i, total - step
        constraints[j].append((i, step, modulus))
    prefix = [0]
    found = []
    nodes = 0
    end = {i: min(position for position in anchors if position > i) for i in range(52)}

    def go():
        nonlocal nodes
        nodes += 1
        if nodes > CAP or time.process_time() >= deadline:
            raise TimeoutError("Historical tooth prefix enumeration capped")
        i = len(prefix) - 1
        for prev, step, modulus in constraints[i]:
            difference = prefix[i] - prefix[prev] - step
            if (difference % modulus if modulus else difference) != 0:
                return
        if i == 52:
            ordered = [b - a for a, b in zip(prefix, prefix[1:])]
            found.append(tuple(ordered[POSITION[p]] for p in range(1, 53)))
            return
        segment_end = end[i]
        remaining = segment_end - i - 1
        for advance in (3, 4, 5):
            next_value = prefix[i] + advance
            rest = anchors[segment_end] - next_value
            if not 3 * remaining <= rest <= 5 * remaining:
                continue
            prefix.append(next_value)
            go()
            prefix.pop()

    go()
    return sorted(found), nodes


def direct_interval(weights, a, b):
    if b > a:
        return sum(weights[a - 1:b - 1])
    return sum(weights[a - 1:]) + sum(weights[:b - 1])


def direct_products(august_gaps, intervals, deadline):
    segments = screen.gaps(screen.SCREWS)
    choices = [tuple(candidate for candidate in product((3, 4, 5), repeat=length)
                     if sum(candidate) == target)
               for length, target in zip(segments, august_gaps)]
    count = prod(map(len, choices))
    if count > CAP:
        raise TimeoutError(f"Historical tooth product of {count} settings exceeds the cap")
    found = []
    for pieces in product(*choices):
        if time.process_time() >= deadline:
            raise TimeoutError("Historical tooth product reached the CPU cap")
        ordered = tuple(point for part in pieces for point in part)
        weights = tuple(ordered[POSITION[p]] for p in range(1, 53))
        for a, b, expected, modulus in intervals:
            residual = direct_interval(weights, a, b) - expected
            if (residual % modulus if modulus else residual) != 0:
                break
        else:
            found.append(weights)
    return sorted(found), count


def enumerate_shared(august, constraints, deadline):
    early, nodes = prefix_search(august, constraints, deadline)
    independent, checked = direct_products(august, constraints, deadline)
    assert early == independent
    return early, nodes, checked


def simulate(deadline):
    rng = random.Random(SEED)
    admitted = []
    rejections = 0
    for _ in range(16):
        weights = [0] * 52
        for phase, (visited, _) in zip(screen.SCREWS, screen.wheel_replay.stops(screen.SCREWS, 48)):
            fill = rng.choice((3, 5))
            for p in visited:
                weights[p - 1] = fill
            if phase in (24, 33):
                weights[visited[0] - 1] = 4
        weights = tuple(weights)
        august = tooth_intervals(weights, screen.SCREWS)
        september = tooth_intervals(weights, SEPTEMBER_SCREWS)
        next_screw = SEPTEMBER_SCREWS[1:] + SEPTEMBER_SCREWS[:1]
        constraints = [(a, b, w, None) for a, b, w in zip(SEPTEMBER_SCREWS, next_screw, september)]
        found, _, checked = enumerate_shared(august, constraints, deadline)
        assert weights in found and checked > 1
        admitted.append(len(found))
        # Both published screw patterns contain this interval in full.
        w = direct_interval(weights, 49, 51)
        corrupted = constraints + [(49, 51, w + (1 if w < 10 else -1), None)]
        assert not enumerate_shared(august, corrupted, deadline)[0]
        rejections += 1
    return {"shared_gear_positives": admitted, "contradictory_interval_decoys_rejected": rejections}


def replay(rows, weights):
    output = []
    for raw, plain in rows:
        read_rank = SEPTEMBER_PLAIN.index(plain[0])
        initial = SEPTEMBER_DISPLAY.index(raw[0]) - read_rank
        wheel = deque(SEPTEMBER_DISPLAY)
        wheel.rotate(-initial)
        physical = screen.wheel_replay.stops(SEPTEMBER_SCREWS, SEPTEMBER_SCREWS[0])
        observed = []
        for char in plain:
            observed.append(wheel[SEPTEMBER_PLAIN.index(char.upper())])
            for _ in range(1 + (char == "j")):
                crossed, _ = next(physical)
                for notch in crossed:
                    wheel.rotate(weights[notch - 1])
        derived = []
        step = 0
        order = SEPTEMBER_SCREWS + SEPTEMBER_SCREWS
        for char in plain:
            rotations = sum(weights[(notch - 1) % 52] for notch in
                            range(SEPTEMBER_SCREWS[0],
                                  order[step] + (52 if step >= len(SEPTEMBER_SCREWS)
                                                 or order[step] < SEPTEMBER_SCREWS[0] else 0)
                                  + (52 if step >= len(SEPTEMBER_SCREWS)
                                     and order[step] < SEPTEMBER_SCREWS[0] else 0)))
            derived.append(SEPTEMBER_DISPLAY[(SEPTEMBER_PLAIN.index(char.upper()) + initial - rotations) % 26])
            step += 1 + (char == "j")
        assert observed == derived
        output.append([{"body_index": cell, "raw": actual, "replayed": predicted}
                       for cell, (actual, predicted) in enumerate(zip(raw, observed))
                       if predicted != actual])
    return output


def run():
    start, tick = screen.START(), screen.STOP()
    deadline = time.process_time() + CPU_CAP
    note = screen.NOTE.read_bytes().split(b"### Follow-up 6 protocol", 1)[1]
    protocol = note.split(b"\n### ", 1)[0].split(b"\n## ", 1)[0].strip()
    controls = simulate(deadline)
    schedule_bytes = (screen.RESULTS / "historical_closure.json").read_bytes()
    source_receipt = json.loads(schedule_bytes)
    assert source_receipt["qualifies"]
    august = source_receipt["candidates"][0]["schedule"]
    rows = source_rows()
    constraints, votes = september_constraints(rows)
    supports, nodes, products_checked = enumerate_shared(august, constraints, deadline)
    replays = []
    august_rows = source.pair_rows("j")
    august_errors = [source.replay(row, august, "j") for row in august_rows]
    for weights in supports:
        assert tuple(august) == tooth_intervals(weights, screen.SCREWS)
        errors = replay(rows, weights)
        replays.append({"weights": weights, "second_gaps": tooth_intervals(weights, SEPTEMBER_SCREWS),
                        "september_mismatches": errors, "all_first_15_exact": not any(
                            e["body_index"] < 15 for row in errors for e in row)})
    widths = [sorted(set(values)) for values in zip(*supports)]
    second_widths = [sorted(set(values)) for values in zip(*(row["second_gaps"] for row in replays))]
    result = {
        "command": "python3 -B scripts/work/W175/source_crosscheck.py",
        "start": start, "end": screen.START(), "elapsed_seconds": screen.STOP() - tick,
        "protocol": screen.precedent.pin(protocol), "source_receipt": screen.precedent.pin(schedule_bytes),
        "controls": controls, "prefix_nodes": nodes, "complete_products_checked": products_checked,
        "september_body_lengths": [len(text) for _, text in rows],
        "september_active_screws": SEPTEMBER_SCREWS,
        "interval_constraints": constraints,
        "september_votes": [{"start": SEPTEMBER_SCREWS[p], "advances": n, "evidence": v}
                            for (p, n), v in sorted(votes.items())],
        "august_body_errors": [len(row) for row in august_errors],
        "refinement_count": len(supports), "physical_notch_supports": widths,
        "september_gap_supports": second_widths, "replays": replays,
        "qualifies": any(row["all_first_15_exact"] for row in replays),
    }
    print(json.dumps(screen.precedent.write_json(screen.RESULTS / "source_crosscheck.json", result)))


if __name__ == "__main__":
    run()
