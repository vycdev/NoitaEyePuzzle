"""Certify paired-shift wire feasibility with known glyph order and starts."""

from collections import Counter, defaultdict
from itertools import combinations, permutations
from pathlib import Path
from random import Random
from runpy import run_path
from time import perf_counter, process_time

DRIVER = run_path(str(Path(__file__).with_name("run.py")))
MAIN_BULK, MAIN_RESULTS, NOTE = (DRIVER[key] for key in ("MAIN_BULK", "MAIN_RESULTS", "NOTE"))


CPU_CAP = 1.5
NODE_CAP = 100_000
VIEWS = ("fit", "fit_register", "fit_register_score", "full")
ALPHABETS = {"EN": 26, "FI": 28}


def fragments(wire, starts, view):
    for i, (row, start) in enumerate(zip(wire, starts)):
        if view == "full":
            yield (1, start, row[1:])
        elif i < 6:
            yield (24, start, row[24:])
        elif view != "fit":
            yield (24, start, row[24:48])
            if view == "fit_register_score":
                cut = 24 + (len(row) - 24) // 2
                yield (cut, start, row[cut:])


def rank_geometry(blocks, deck, period, alphabet):
    width = len(deck)
    inverse = {glyph: pos for pos, glyph in enumerate(deck)}
    possible = [{(cipher - letter) % width for letter in range(alphabet)} for cipher in range(width)]
    domains = [set(range(width)) for _ in range(period)]
    forbidden = [set() for _ in range(period)]
    for first, start, glyphs in blocks:
        ranks = [inverse[x] for x in glyphs]
        for i, cipher in enumerate(ranks):
            phase = (first + start - 1 + i) % period
            domains[phase].intersection_update(possible[cipher])
            if i + 1 < len(ranks):
                forbidden[phase].add((ranks[i + 1] - cipher) % width)
    domains = list(map(sorted, domains))
    links = [{(a, b) for a in values for b in domains[(p + 1) % period] if (b - a) % width not in forbidden[p]}
             for p, values in enumerate(domains)]
    return domains, links


def literal_geometry(blocks, deck, period, alphabet):
    tables = [{glyph: rank for rank, glyph in enumerate(deck[s:] + deck[:s])} for s in range(len(deck))]
    columns, edges = [[] for _ in range(period)], [[] for _ in range(period)]
    for phase in range(period):
        for first, start, glyphs in blocks:
            for i in range((phase - first - start + 1) % period, len(glyphs), period):
                columns[phase].append(glyphs[i])
                if i < len(glyphs) - 1:
                    edges[phase].append(glyphs[i:i + 2])
    domains = [[s for s, row in enumerate(tables) if all(row[g] < alphabet for g in cells)] for cells in columns]
    links = [{(a, b) for a in domains[p] for b in domains[(p + 1) % period]
              if all(tables[a][x] != tables[b][y] for x, y in segment)} for p, segment in enumerate(edges)]
    return domains, links


class SearchCap(RuntimeError):
    pass


class Budget:
    def __init__(self):
        self.started = process_time()
        self.nodes = 0

    def node(self):
        self.nodes += 1
        if self.nodes > NODE_CAP or self.seconds() >= CPU_CAP:
            raise SearchCap

    def seconds(self):
        return process_time() - self.started


def bits(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1, low
        mask ^= low


def triple_cover(domains, links, budget):
    period = len(domains)
    choices = [(a, b, s) for a, b in combinations(range(period), 2) for s in domains[a] if s in domains[b]
               and (b != a + 1 or (s, s) in links[a]) and (a != 0 or b != period - 1 or (s, s) in links[b])]
    by_phase = [0] * period
    by_shift, by_entry = defaultdict(int), defaultdict(int)
    for i, (a, b, shift) in enumerate(choices):
        flag = 1 << i
        by_shift[shift] |= flag
        for phase in (a, b):
            by_phase[phase] |= flag
            by_entry[phase, shift] |= flag
    blocked = []
    for a, b, shift in choices:
        conflict = by_phase[a] | by_phase[b] | by_shift[shift]
        for phase in (a, b):
            prev, nxt = (phase - 1) % period, (phase + 1) % period
            for neighbor in domains[prev]:
                if (neighbor, shift) not in links[prev]:
                    conflict |= by_entry[prev, neighbor]
            for neighbor in domains[nxt]:
                if (shift, neighbor) not in links[phase]:
                    conflict |= by_entry[nxt, neighbor]
        blocked.append(conflict)
    covers = [(1 << a) | (1 << b) for a, b, _ in choices]
    exhausted = set()

    def visit(phases, allowed):
        budget.node()
        if phases == 0:
            return []
        if (phases, allowed) in exhausted:
            return None
        options = min((allowed & by_phase[p] for p, _ in bits(phases)), key=lambda m: bin(m).count("1"))
        for item, _ in bits(options):
            rest = visit(phases & ~covers[item], allowed & ~blocked[item])
            if rest is not None:
                return [item, *rest]
        exhausted.add((phases, allowed))
        return None

    selected = visit((1 << period) - 1, (1 << len(choices)) - 1)
    if selected is None:
        return None
    shifts = [None] * period
    for item in selected:
        a, b, shift = choices[item]
        shifts[a] = shifts[b] = shift
    return shifts


def single_columns(domains, links, budget):
    period = len(domains)
    assigned, used = [None] * period, Counter()

    def compatible(r, s):
        prev, nxt = (r - 1) % period, (r + 1) % period
        return ((assigned[prev] is None or (assigned[prev], s) in links[prev])
                and (assigned[nxt] is None or (s, assigned[nxt]) in links[r]))

    def visit(left):
        budget.node()
        if not left:
            return list(assigned) if 1 not in used.values() else None
        allowed = {r: [s for s in domains[r] if used[s] < 2 and compatible(r, s)] for r in left}
        supply = Counter(s for candidates in allowed.values() for s in candidates)
        if any(count == 1 and not supply[s] for s, count in used.items()):
            return None
        for r in left:
            allowed[r] = [s for s in allowed[r] if used[s] == 1 or supply[s] >= 2]
        r = min(left, key=lambda x: (len(allowed[x]), x))
        for s in sorted(allowed[r], key=lambda x: (-used[x], x)):
            assigned[r] = s
            used[s] += 1
            answer = visit(tuple(p for p in left if p != r))
            used[s] -= 1
            assigned[r] = None
            if answer is not None:
                return answer
        return None

    return visit(tuple(range(period)))


def replay_witness(blocks, deck, shifts, alphabet):
    assert set(Counter(shifts).values()) == {2}
    assert all(0 <= shift < len(deck) for shift in shifts)
    # Step a physical wheel to make all phase charts, then decode and emit each fragment.
    chart, wheel, prior = [], list(deck), 0
    for shift in shifts:
        for _ in range((shift - prior) % len(deck)):
            wheel.append(wheel.pop(0))
        chart.append(wheel.copy())
        prior = shift
    for first, start, glyphs in blocks:
        rows = [chart[(first - 1 + start + i) % len(shifts)] for i in range(len(glyphs))]
        ranks = [row.index(glyph) for row, glyph in zip(rows, glyphs)]
        assert all(rank < alphabet for rank in ranks)
        assert all(a != b for a, b in zip(ranks, ranks[1:]))
        assert [row[rank] for row, rank in zip(rows, ranks)] == list(glyphs)


def decide(blocks, deck, period, alphabet):
    outputs = []
    for geometry, search in ((rank_geometry, triple_cover), (literal_geometry, single_columns)):
        budget = Budget()
        domains, links = geometry(blocks, deck, period, alphabet)
        if not outputs:
            first = (domains, links)
        else:
            assert (domains, links) == first
        witness = None
        try:
            witness = search(domains, links, budget)
            status = "satisfiable" if witness is not None else "excluded"
        except SearchCap:
            status = "cap"
        if witness is not None:
            replay_witness(blocks, deck, witness, alphabet)
        outputs.append({"status": status, "nodes": budget.nodes, "cpu_seconds": budget.seconds(), "witness": witness})
    decisions = {row["status"] for row in outputs}
    assert not {"satisfiable", "excluded"}.issubset(decisions)
    status = "satisfiable" if "satisfiable" in decisions else "cap" if "cap" in decisions else "excluded"
    return {"status": status, "routes": outputs, "domain_sizes": [len(row) for row in first[0]],
            "cells": sum(len(cells) for _, _, cells in blocks)}


def exhaustive(blocks, deck, period, alphabet, paired_keys):
    """Direct plaintext-rank inspection for every tiny legal multiplicity pattern."""
    decipher = {glyph: i for i, glyph in enumerate(deck)}
    cells = [[((first + start + j - 1) % period, decipher[glyph]) for j, glyph in enumerate(row)]
             for first, start, row in blocks]
    for key in paired_keys:
        ranks = [[(value - key[phase]) % len(deck) for phase, value in row] for row in cells]
        if all(all(x < alphabet for x in row) and all(a != b for a, b in zip(row, row[1:])) for row in ranks):
            return True
    return False


def tiny():
    rng = Random("W395|wire|tiny")
    report = []
    for period, width, alphabet in ((4, 5, 3), (6, 7, 4)):
        keys = sorted({key for subset in combinations(range(width), period // 2)
                       for key in permutations([s for s in subset for _ in range(2)])})
        outcomes = Counter()
        for index in range(48):
            deck = rng.sample(range(width), width)
            kind = ("paired", "distinct", "shuffled")[index % 3]
            shifts = rng.choice(keys) if kind == "paired" else rng.sample(range(width), period)
            blocks = []
            for panel in range(3):
                first, start = rng.randrange(1, 5), (panel % 2) * (period // 2)
                glyphs, last_rank = [], None
                for j in range(5 + (index + panel) % 7):
                    r = (first + start + j - 1) % period
                    plain = rng.choice([rank for rank in range(alphabet) if rank != last_rank
                                        and (not glyphs or deck[(rank + shifts[r]) % width] != glyphs[-1])])
                    glyphs.append(deck[(plain + shifts[r]) % width])
                    last_rank = plain
                if kind == "shuffled":
                    rng.shuffle(glyphs)
                blocks.append((first, start, glyphs))
            expected = exhaustive(blocks, deck, period, alphabet, keys)
            result = decide(blocks, deck, period, alphabet)
            status = "satisfiable" if expected else "excluded"
            assert all(route["status"] == result["status"] == status for route in result["routes"])
            if kind == "paired":
                assert expected
            outcomes[status] += 1
        assert all(outcomes[label] > 0 for label in ("satisfiable", "excluded"))
        report.append({"period": period, "deck_width": width, "exhaustive_menu": len(keys), "outcomes": dict(outcomes)})
    return report


def main():
    started = perf_counter()
    drivers = DRIVER["load_modules"](MAIN_BULK, MAIN_RESULTS)
    rules, packets, replay = (drivers[name] for name in ("protocol", "packets395", "replay"))
    orig_audit = MAIN_RESULTS / "audit.json"
    original = rules.read(orig_audit)
    protocol = NOTE.read_text(encoding="utf-8").split("### Follow-up A", 1)[1].split("\n### ", 1)[0].split("\n## ", 1)[0]
    answers = MAIN_BULK / "quartets.json"
    expected = rules.read(MAIN_RESULTS / "generation.json")["sha256"][answers.name]
    assert rules.sha(answers) == expected
    rules.store(MAIN_RESULTS / "wire_freeze_r2.json", {"utc": DRIVER["stamp"](), "protocol": "### Follow-up A" + protocol,
                "code_sha256": rules.sha(Path(__file__)), "quartets_sha256": expected,
                "primary_audit_sha256": rules.sha(orig_audit), "caps": {"cpu_seconds": CPU_CAP, "nodes": NODE_CAP}})
    small = tiny()
    results = []
    for case, graded in zip(rules.read(answers)["cases"], original["cases"]):
        lang, index = case["language"], case["index"]
        assert (lang, index) == (graded["language"], graded["index"])
        row = {"language": lang, "index": index, "status": case["status"]}
        results.append(row)
        if case["status"] != "complete":
            continue
        starts = replay.origins(case["mask"], rules.OFFSET)
        deck = case["glyph_order"]
        for arm, wire in dict(case["wires"], euler=case["euler_panels"]).items():
            row[arm] = {}
            for view, size in zip(VIEWS, (533, 605, 745, 1018)):
                blocks = list(fragments(wire, starts, view))
                verdict = decide(blocks, deck, rules.PHASES, ALPHABETS[lang])
                assert verdict["cells"] == size
                if verdict["status"] == "satisfiable" and view == "full":
                    packets.assert_anatomy(wire)
                row[arm][view] = verdict
            decided = [row[arm][v]["status"] for v in VIEWS if row[arm][v]["status"] != "cap"]
            assert decided == sorted(decided, reverse=True)
            row[arm]["primary_call"] = graded[arm].get("widths", {}).get("24", {}).get("call")
            if arm == "paired":
                replay_witness(list(fragments(wire, starts, "full")), deck, case["shifts"][arm], ALPHABETS[lang])
                assert "excluded" not in decided
    assert len(results) == 2 * packets.PACKETS
    summary = {}
    for lang in packets.EDITIONS:
        arms = {}
        for arm in packets.ARMS:
            complete = [row[arm] for row in results if row["language"] == lang and arm in row]
            totals = {view: dict(Counter(row[view]["status"] for row in complete)) for view in VIEWS}
            arms[arm] = {"tested": len(complete), "views": totals,
                         "call_and_full_excluded": sum(row["primary_call"] is True and row["full"]["status"] == "excluded"
                                                       for row in complete)}
        positives = arms["paired"]["views"]["full"].get("satisfiable", 0)
        excluded = [arms[arm]["views"]["full"].get("excluded", 0) for arm in packets.ARMS[1:]]
        summary[lang] = {"arms": arms, "qualifies_supplied_wire": positives >= 6 and all(n >= 7 for n in excluded)}
    rules.store(MAIN_RESULTS / "wire_audit.json", {"summary": summary, "cases": results, "tiny": small,
                                                 "wall_seconds": perf_counter() - started,
                                                 "cpu_seconds": sum(route["cpu_seconds"] for case in results for arm in packets.ARMS
                                                                    for view in VIEWS if arm in case for route in case[arm][view]["routes"])})
    print(summary)


if __name__ == "__main__":
    main()
