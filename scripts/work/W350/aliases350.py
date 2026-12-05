"""Certify alternative W350 pairings in the relaxed alphabet model."""

from collections import Counter, defaultdict
from itertools import combinations, product
import json
from pathlib import Path
from statistics import median
from time import perf_counter, process_time

from replay350 import BULK, RESULTS, ROOT, digest, load, rng

MASKS = {"full": 1, "suffix": 24}
CPU_CAP, NODE_CAP = 4, 100_000


class SearchCap(RuntimeError):
    pass


def canonical_partition(shifts):
    by_shift = defaultdict(list)
    for phase, shift in enumerate(shifts):
        by_shift[shift].append(phase)
    assert set(map(len, by_shift.values())) == {2}
    return sorted(tuple(group) for group in by_shift.values())


def rank_geometry(panels, chart, period, alphabet, start):
    width = len(chart)
    inverse = {label: rank for rank, label in enumerate(chart)}
    glyph_ranks = [set() for _ in range(period)]
    banned = [set() for _ in range(period)]
    for panel in panels:
        for position in range(start, len(panel)):
            phase = (position - 1) % period
            c = inverse[panel[position]]
            glyph_ranks[phase].add(c)
            if position + 1 < len(panel):
                banned[phase].add((inverse[panel[position + 1]] - c) % width)
    domains = [tuple(shift for shift in range(width)
                     if all((rank - shift) % width < alphabet for rank in ranks))
               for ranks in glyph_ranks]
    return domains, banned


def paired_cover(panels, chart, period, alphabet, start, planted):
    begin = process_time()
    width = len(chart)
    domains, banned = rank_geometry(panels, chart, period, alphabet, start)
    choices = [(a, b, shift) for a, b in combinations(range(period), 2)
               for shift in domains[a] if shift in domains[b]
               and (b != (a + 1) % period or 0 not in banned[a])
               and (a != (b + 1) % period or 0 not in banned[b])]
    planted_edges = set(canonical_partition(planted))
    wrong = [index for index, (a, b, _) in enumerate(choices) if (a, b) not in planted_edges]
    by_phase, by_shift = [0] * period, [0] * width
    by_phase_shift = defaultdict(int)
    for index, (a, b, shift) in enumerate(choices):
        bit = 1 << index
        by_phase[a] |= bit
        by_phase[b] |= bit
        by_shift[shift] |= bit
        by_phase_shift[a, shift] |= bit
        by_phase_shift[b, shift] |= bit

    remove = []
    for a, b, shift in choices:
        conflict = by_phase[a] | by_phase[b] | by_shift[shift]
        for phase in (a, b):
            nxt, prev = (phase + 1) % period, (phase - 1) % period
            for other in domains[nxt]:
                if (other - shift) % width in banned[phase]:
                    conflict |= by_phase_shift[nxt, other]
            for other in domains[prev]:
                if (shift - other) % width in banned[prev]:
                    conflict |= by_phase_shift[prev, other]
        remove.append(conflict)

    phase_bits = [(1 << a) | (1 << b) for a, b, _ in choices]
    full_phases, all_choices = (1 << period) - 1, (1 << len(choices)) - 1
    nodes = 0
    failed = set()

    def cover(phases, allowed):
        nonlocal nodes
        if nodes >= NODE_CAP or process_time() - begin >= CPU_CAP:
            raise SearchCap
        nodes += 1
        if not phases:
            return []
        state = phases, allowed
        if state in failed:
            return None
        options = min((allowed & by_phase[p] for p in range(period) if phases & (1 << p)),
                      key=lambda mask: bin(mask).count("1"))
        while options:
            bit = options & -options
            index = bit.bit_length() - 1
            solved = cover(phases & ~phase_bits[index], allowed & ~remove[index])
            if solved is not None:
                return [index, *solved]
            options ^= bit
        failed.add(state)
        return None

    result = {"outcome": "unique", "witness": None, "domains": list(map(list, domains)),
              "eligible_triples": len(choices), "eligible_wrong_triples": len(wrong)}
    try:
        for index in wrong:
            completion = cover(full_phases & ~phase_bits[index], all_choices & ~remove[index])
            if completion is None:
                continue
            shifts = [None] * period
            for picked in [index, *completion]:
                a, b, shift = choices[picked]
                shifts[a] = shifts[b] = shift
            result.update(outcome="alias", witness=shifts)
            break
    except SearchCap:
        result["outcome"] = "cap"
    result.update(nodes=nodes, cpu_seconds=process_time() - begin)
    return result


def physical_geometry(panels, chart, period, alphabet, start):
    inverse_tables = []
    wheel = list(chart)
    for _ in chart:
        inverse_tables.append({label: rank for rank, label in enumerate(wheel)})
        wheel = wheel[1:] + wheel[:1]
    phase_cells, adjacency = [[] for _ in range(period)], [[] for _ in range(period)]
    for panel in panels:
        for position, left in enumerate(panel):
            if position < start:
                continue
            phase = (position - 1) % period
            phase_cells[phase].append(left)
            if position + 1 < len(panel):
                adjacency[phase].append((left, panel[position + 1]))
    domains = [tuple(shift for shift, table in enumerate(inverse_tables)
                     if all(table[label] in range(alphabet) for label in cells)) for cells in phase_cells]
    links = []
    for phase, edges in enumerate(adjacency):
        links.append({(a, b) for a in domains[phase] for b in domains[(phase + 1) % period]
                      if all(inverse_tables[a][left] != inverse_tables[b][right] for left, right in edges)})
    return domains, links


def phase_assignment(panels, chart, period, alphabet, start, planted):
    begin = process_time()
    domains, links = physical_geometry(panels, chart, period, alphabet, start)
    planted_pairs = set(canonical_partition(planted))
    assigned = [None] * period
    uses = Counter()
    nodes = 0

    def compatible(phase, shift):
        prev, nxt = (phase - 1) % period, (phase + 1) % period
        return ((assigned[prev] is None or (assigned[prev], shift) in links[prev])
                and (assigned[nxt] is None or (shift, assigned[nxt]) in links[phase]))

    def visit():
        nonlocal nodes
        if nodes >= NODE_CAP or process_time() - begin >= CPU_CAP:
            raise SearchCap
        nodes += 1
        free = {phase: [shift for shift in domains[phase] if uses[shift] < 2 and compatible(phase, shift)]
                for phase in range(period) if assigned[phase] is None}
        required = {shift for shift, count in uses.items() if count == 1}
        available = Counter(shift for options in free.values() for shift in options)
        if any(available[shift] == 0 for shift in required):
            return None
        if not free:
            return assigned.copy()
        for options in free.values():
            options[:] = [shift for shift in options if uses[shift] == 1 or available[shift] >= 2]
        phase = min(free, key=lambda vertex: (len(free[vertex]), vertex))
        for shift in free[phase]:
            assigned[phase] = shift
            uses[shift] += 1
            witness = visit()
            uses[shift] -= 1
            assigned[phase] = None
            if witness is not None:
                return witness
        return None

    result = {"outcome": "unique", "witness": None, "domains": list(map(list, domains))}
    try:
        for a, b in combinations(range(period), 2):
            if (a, b) in planted_pairs:
                continue
            for shift in domains[a]:
                if shift not in domains[b]:
                    continue
                assigned[a] = assigned[b] = shift
                uses[shift] = 2
                witness = visit() if compatible(a, shift) and compatible(b, shift) else None
                assigned[a] = assigned[b] = None
                uses[shift] = 0
                if witness is not None:
                    result.update(outcome="alias", witness=witness)
                    break
            if result["witness"] is not None:
                break
    except SearchCap:
        result["outcome"] = "cap"
    result.update(nodes=nodes, cpu_seconds=process_time() - begin)
    return result


def replay(panels, chart, shifts, alphabet, start):
    rank_streams = []
    for panel in panels:
        plaintext = []
        for position in range(start, len(panel)):
            advance = shifts[(position - 1) % len(shifts)]
            deck = chart[advance:] + chart[:advance]
            rank = deck.index(panel[position])
            assert rank < alphabet and deck[rank] == panel[position]
            if plaintext:
                assert plaintext[-1] != rank
            plaintext.append(rank)
        rank_streams.append(plaintext)
    return rank_streams


def certify(panels, chart, planted, alphabet, start):
    original = replay(panels, chart, planted, alphabet, start)
    first = paired_cover(panels, chart, len(planted), alphabet, start, planted)
    second = phase_assignment(panels, chart, len(planted), alphabet, start, planted)
    assert first["domains"] == second["domains"]
    for result in (first, second):
        if result["witness"] is None:
            continue
        witness = result["witness"]
        pairing = canonical_partition(witness)
        assert pairing != canonical_partition(planted)
        plaintext = replay(panels, chart, witness, alphabet, start)
        # Independently re-encode by stepping the physical ring from phase to phase.
        deck = list(chart)
        phase_rows = []
        for phase, shift in enumerate(witness):
            last = witness[phase - 1] if phase else 0
            for _ in range((shift - last) % len(chart)):
                deck.append(deck.pop(0))
            phase_rows.append(deck.copy())
        for panel, ranks in zip(panels, plaintext):
            reconstructed = [phase_rows[(position - 1) % len(witness)][rank]
                             for position, rank in enumerate(ranks, start)]
            assert reconstructed == panel[start:]
        result["wrong_pairs"] = len(set(pairing) - set(canonical_partition(planted)))
        result["changed_source_cells"] = sum(a != b for old, new in zip(original, plaintext)
                                             for a, b in zip(old, new))
    grades = {first["outcome"], second["outcome"]}
    assert grades != {"unique", "alias"}
    outcome = "alias" if "alias" in grades else "unique" if grades == {"unique"} else "unknown"
    return {"outcome": outcome, "cover": first, "assignment": second,
            "singletons": sum(len(domain) == 1 for domain in first["domains"]),
            "retained_cells": sum(len(panel) - start for panel in panels)}


def small_oracle():
    stream = rng("W350|aliases", "tiny")
    totals = Counter()
    for index in range(72):
        width, period = (5, 4) if index < 56 else (7, 6)
        alphabet = stream.choice((2, 3, 4))
        chart = list(range(width))
        stream.shuffle(chart)
        shifts = list(stream.sample(range(width), period // 2)) * 2
        stream.shuffle(shifts)
        panels = []
        for body in range(3):
            source = [stream.randrange(alphabet)]
            for _ in range(stream.randrange(1, period + 3)):
                source.append(stream.choice([rank for rank in range(alphabet) if rank != source[-1]]))
            panels.append([chart[0], *(chart[(rank + shifts[i % period]) % width] for i, rank in enumerate(source))])
        for start in (1, 2):
            expected = "unique"
            same_partition = False
            true_pairing = canonical_partition(shifts)
            for candidate in product(range(width), repeat=period):
                if set(Counter(candidate).values()) != {2}:
                    continue
                observed = [[(chart.index(value) - candidate[(position - 1) % period]) % width
                             for position, value in enumerate(panel) if position >= start] for panel in panels]
                if any(rank >= alphabet for body in observed for rank in body):
                    continue
                if any(a == b for body in observed for a, b in zip(body, body[1:])):
                    continue
                if canonical_partition(candidate) != true_pairing:
                    expected = "alias"
                elif list(candidate) != shifts:
                    same_partition = True
            outcome = certify(panels, chart, shifts, alphabet, start)
            assert outcome["outcome"] == expected
            totals[expected] += 1
            totals["same_partition_key_alternative"] += same_partition
    return dict(totals)


def main():
    begin = perf_counter()
    for path, pin in load(RESULTS / "alias_freeze.json")["sha256"].items():
        assert digest(ROOT / path) == pin, path
    public = {row["id"]: row for row in load(BULK / "primary_packets.json")}
    answers = load(BULK / "primary_answers.json")
    cases = []
    for case in answers["cases"]:
        assert case["status"] == "complete"
        planted = case["shifts"]
        chart = case["glyph_order"]
        panel_set = public[case["tickets"]["plant"]]["panels"]
        language = case["language"]
        alphabet = 26 if language == "EN" else 28
        row = {"language": language, "index": case["index"]}
        for mask, begin_position in MASKS.items():
            row[mask] = certify(panel_set, chart, planted, alphabet, begin_position)
        assert not (row["full"]["outcome"] == "alias" and row["suffix"]["outcome"] == "unique")
        cases.append(row)

    summary = {}
    for language in ("EN", "FI"):
        summary[language] = {}
        for mask in MASKS:
            rows = [case[mask] for case in cases if case["language"] == language]
            summary[language][mask] = {"outcomes": dict(Counter(row["outcome"] for row in rows)),
                                       "median_singleton_phases": median(row["singletons"] for row in rows),
                                       "median_wrong_triples": median(row["cover"]["eligible_wrong_triples"] for row in rows),
                                       "routes": {route: {"nodes": sum(row[route]["nodes"] for row in rows),
                                                          "caps": sum(row[route]["outcome"] == "cap" for row in rows)}
                                                  for route in ("cover", "assignment")}}
    output = {"summary": summary, "cases": cases, "tiny": small_oracle(),
              "script_sha256": digest(Path(__file__)), "audit_seconds": perf_counter() - begin}
    with (RESULTS / "alias_audit.json").open("x", encoding="utf-8") as handle:
        json.dump(output, handle, separators=(",", ":"), allow_nan=False)
        handle.write("\n")
    print(json.dumps({key: value for key, value in output.items() if key != "cases"}, indent=2))


if __name__ == "__main__":
    main()
