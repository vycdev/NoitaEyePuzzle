"""Physical, pairwise and synthetic replay of the W399 primary census."""

from __future__ import annotations

import json
from collections import Counter
from itertools import combinations
from time import perf_counter

from scripts.work.W263 import replay as published
from scripts.work.W399 import screen as run


def physical_menu(atlas):
    for number, (a, b) in atlas.items():
        for reverse, legs in enumerate(((a, b), (b, a))):
            for order in ("matched", "crossed"):
                yield (number, reverse, order), legs


def first_conflict(letters, glyphs):
    for later, (letter, glyph) in enumerate(zip(letters, glyphs)):
        for earlier in range(later):
            if (letter == letters[earlier]) != (glyph == glyphs[earlier]):
                return earlier, later
    return None


def audit_cell(key, legs, texts, raw):
    heads, tails = texts[:2], texts[2:]
    if key[2] == "crossed":
        tails = tails[::-1]
    spans = tuple((panel, begin, begin + len(head + tail)) for (panel, begin, _), head, tail in zip(legs, heads, tails))
    result = {"key": key, "spans": spans}
    if any(len(raw[panel]) < end for panel, _, end in spans):
        return dict(result, stage="boundary")
    snake, net = ([raw[panel][i] for i in range(begin, end)] for panel, begin, end in spans)
    offsets = [d for d in range(83) if (snake[0] + d) % 83 == net[0]]
    delta, = offsets
    mask = [(a + delta) % 83 == b for a, b in zip(snake[:9], net[:9])]
    result.update(delta=delta, stem_equal=mask)
    if sum(mask) != 9:
        return dict(result, stage="stem")
    # Add 83 before subtraction in the unsigned physical-rank convention.
    shifted = [(b + 83 - delta) % 83 for b in net]
    first = len(heads[0])
    second = len(heads[1])
    head_letters = "".join(heads)
    head_glyphs = snake[:first] + shifted[:second]
    learned = first_conflict(head_letters, head_glyphs)
    if learned:
        return dict(result, stage="teacher", conflict_index=learned[1])
    correct, opportunities = [], []
    for tail, physical in zip(tails, (snake[first:], shifted[second:])):
        seen = [(letter, rank) for letter, rank in zip(tail, physical) if letter in head_letters]
        opportunities.append(len(seen))
        correct.append(sum(head_glyphs[head_letters.index(letter)] == glyph for letter, glyph in seen))
    result.update(correct=correct, opportunities=opportunities)
    all_letters = head_letters + "".join(tails)
    all_glyphs = head_glyphs + snake[first:] + shifted[second:]
    collision = first_conflict(all_letters, all_glyphs)
    if collision:
        return dict(result, stage="continuation", conflict_index=collision[1] - len(head_letters))
    chart = {letter: all_glyphs[all_letters.index(letter)] for letter in set(all_letters)}
    result.update(stage="hit" if all(n >= 5 for n in correct) else "fit_below_transfer", chart=chart)
    if ([chart[letter] for letter in heads[0] + tails[0]],
            [(chart[letter] + delta) % 83 for letter in heads[1] + tails[1]]) != (snake, net):
        raise ValueError(f"Independent characterwise replay failed for {key}")
    return result


def tally(rows):
    table = {}
    for order in ("matched", "crossed"):
        for law in ("common", "shift"):
            entries = [item for item in rows if item["key"][2] == order and item["stage"] == "hit"
                       and (law == "shift" or item["delta"] == 0)]
            physical = [{(panel, i) for panel, begin, end in item["spans"] for i in range(begin, end)} for item in entries]
            pair = next(([entries[i]["key"], entries[j]["key"]]
                         for i, j in combinations(range(len(entries)), 2) if not physical[i] & physical[j]), None)
            table[f"{order}/{law}"] = {"score": len(entries[:1]) + int(bool(pair)),
                                        "hits": [item["key"] for item in entries], "pair": pair}
    return table


def canonical(obj):
    return json.loads(json.dumps(obj))


def check_cell(stored, replayed):
    checkpoint = dict(stored)
    conflict = checkpoint.pop("conflict", None)
    if conflict:
        checkpoint["conflict_index"] = conflict[0]
    if checkpoint != canonical(replayed):
        raise ValueError(f"First divergence on replay: {stored['key']}")


def verify_null_quotes(source, decoy):
    if len(decoy) != 4:
        raise ValueError("Wrong paired-null size")
    allowed = set(source[0] + source[1])
    for idx, (before, after) in enumerate(zip(source, decoy)):
        if set(before) != set(after) or len(before) != len(after) or first_conflict(before, after):
            raise ValueError("Null does not preserve the within-line equality partition and inventory")
        if idx < 2 and any(a != b for a, b in zip(before, after) if a in "SATASILMÄ"):
            raise ValueError("A null moved a stem-letter position in a head")
        if idx >= 2 and any((a in allowed) != (b in allowed) for a, b in zip(before, after)):
            raise ValueError("A null changed the positions of teacher-bound letters")


def audit_controls(controls, atlas, menu, texts, lengths):
    totals = Counter()
    placed = Counter()
    opportunities = Counter()
    for packet in controls:
        carrier, positive = packet["bodies"], packet["positive"]
        if {name: len(row) for name, row in carrier.items()} != lengths:
            raise ValueError("A synthetic packet changed body lengths")
        audits = {key: audit_cell(key, legs, texts, carrier) for key, legs in menu}
        if canonical(tally(list(audits.values()))) != packet["summary"]:
            raise ValueError("Control menu replay differs")
        physical = set()
        for truth in packet["truth"]:
            key = tuple(truth["key"])
            heads = texts[:2]
            tails = texts[2:] if key[2] == "matched" else texts[2:][::-1]
            chart = truth["chart"]
            if set(chart) != set(run.ALPHABET) or len(set(chart.values())) != len(chart) or not set(chart.values()) <= set(range(83)):
                raise ValueError("Synthetic chart is outside its legal space")
            test = audits[key]
            if test["delta"] != truth["delta"] or (test["delta"] == 0) != (packet["law"] == "common"):
                raise ValueError("Control shift did not replay")
            if positive:
                if test["stage"] != "hit" or any(chart[c] != v for c, v in test["chart"].items()):
                    raise ValueError("Supplied chart and recovered partial chart disagree")
                opportunities[tuple(test["correct"])] += 1
            elif test["stage"] != "continuation":
                raise ValueError("A stem-and-head control passed")
            for i, (panel, start, stop) in enumerate(test["spans"]):
                locs = {(panel, p) for p in range(start, stop)}
                if physical & locs:
                    raise ValueError("Planted witnesses overlap")
                physical |= locs
                tail = truth["tails"][i]
                offset = truth["delta"] if i == 1 else 0
                decode = {((value + offset) % 83): letter for letter, value in chart.items()}
                if "".join(decode[v] for v in carrier[panel][start:stop]) != heads[i] + tail:
                    raise ValueError("Synthetic carrier does not invert with the supplied chart")
                if not positive:
                    verify_null_quotes(heads + tails[:i] + (tails[i],) + tails[i + 1:],
                                       heads + tails[:i] + (tail,) + tails[i + 1:])
                    first = next(j for j, letter in enumerate(tails[i]) if letter in "".join(heads))
                    if truth["changed_sites"][i] != first or tails[i][first] == tail[first]:
                        raise ValueError("Unrelated tail preserves its first prediction")
            placed[(str(positive), key[0], key[1])] += 1
        totals[(str(positive), packet["order"], packet["law"])] += 1
    if any(totals[(str(positive), order, law)] != (24 if positive else 6)
           for positive in (True, False) for order in run.ORDERS for law in run.LAWS):
        raise ValueError("Synthetic cohorts are incomplete or imbalanced")
    return {"counts": [[*k, v] for k, v in totals.items()], "placements": [[*k, v] for k, v in placed.items()],
            "exact_forecasts": [[*k, v] for k, v in opportunities.items()]}


def main():
    start = perf_counter()
    receipt = json.loads((run.OUT / "PRIMARY.json").read_text(encoding="utf-8"))
    controls_path = run.GENERATED / "controls.json"
    for name, path in (("atlas", run.ATLAS), ("csv", run.CSV), ("source", run.SOURCE), ("generated_controls", controls_path)):
        if receipt["checksums"][name] != run.digest(path):
            raise ValueError(f"Input changed since the primary run: {name}")
    texts = tuple(receipt["quotes"])
    if texts != ("SATASILMÄLLEMAOLLE", "SATASILMÄSAAAKSENI", "TUHATKIELIKÄÄRMEHELLE", "KALANKURJANTAPPAJAKSI"):
        raise ValueError("Normalized literal quotes changed")
    atlas = published.load_atlas()
    bodies, physical_count = published.physical_bodies()
    cores = published.check_atlas(atlas, bodies)
    menu = tuple(physical_menu(atlas))
    replayed = [audit_cell(key, legs, texts, bodies) for key, legs in menu]
    for stored, result in zip(receipt["rows"], replayed):
        check_cell(stored, result)
    scores = tally(replayed)
    if len(receipt["rows"]) != len(menu) or canonical(scores) != receipt["summary"]:
        raise ValueError("Primary menu scores disagree on replay")
    null_scores = Counter()
    for item in receipt["nulls"]:
        decoy = item["quotes"]
        verify_null_quotes(texts, decoy)
        rows = [audit_cell(key, legs, decoy, bodies) for key, legs in menu]
        score = max(arm["score"] for arm in tally(rows).values())
        null_scores[score] += 1
        if score != item["score"] or Counter(row["stage"] for row in rows) != item["stages"]:
            raise ValueError("Null classification differs on replay")
    matched_score = max(scores[f"matched/{law}"]["score"] for law in run.LAWS)
    tail = 1 + sum(count for score, count in null_scores.items() if score >= matched_score)
    if (len(receipt["nulls"]), tail) != (399, receipt["matched_inclusive_tail_numerator"]):
        raise ValueError("Wrong inclusive null tail")
    controls = json.loads(controls_path.read_text(encoding="utf-8"))
    stats = audit_controls(controls, atlas, menu, texts, {panel: len(body) for panel, body in bodies.items()})
    rows = [row for row in replayed if row["stage"] != "boundary"]
    lengths = [end - start for legs in atlas.values() for _, start, end in legs]
    source_conflict = first_conflict(*texts[:2])
    if source_conflict is None or source_conflict[1] >= min(lengths):
        raise ValueError("The stated source equality obstruction does not cover every core")
    steps = Counter(next((i for i, equal in enumerate(row["stem_equal"]) if not equal), 9) for row in rows)
    result = {"physical_trigrams": physical_count, "body_trigrams": sum(map(len, bodies.values())),
              "atlas_literal_equalities": cores, "verified_menu_cells": len(menu),
              "logical_chart_law_cells": len(menu) * 2,
              "common_chart_eligible_zero_shift": sum(row["delta"] == 0 for row in rows),
              "first_stem_mismatch": dict(steps), "first_head_equality_incompatibility": source_conflict,
              "adjacent_repeats_per_literal_line": [[i for i in range(1, len(line)) if line[i - 1] == line[i]]
                                                    for line in texts],
              "eye_adjacent_repeats": sum(a == b for row in bodies.values() for a, b in zip(row, row[1:])),
              "verified_control_packets": len(controls), "control_stats": stats, "null_scores": dict(null_scores),
              "runtime_seconds": perf_counter() - start}
    run.write_json(run.OUT / "REPLAY.json", result)
    print(json.dumps({key: value for key, value in result.items() if key not in ("control_stats", "atlas_literal_equalities")}))


if __name__ == "__main__":
    main()
