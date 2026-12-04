#!/usr/bin/env python3
"""Audit the necessary suffix shapes, independently of the clause heads."""

import json
import random
import time
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from clauses import (
    CUTOFF, LITERALS, MODES, NULL_DRAWS, NOTE, PANELS, ROOT, Packet,
    make_clause, make_control, physical_plant, read_eyes, relations_match,
    screen, sha256,
)

SEAM_SEED = 2026120428822667
GLYPH_SEED = 2026120428822668
GLYPH_CAP = 10_000
SCOPES = ("flush", "within_three", "all")
FORMS = ("ETCETERA", "#TCETERA", " ET CETERA", "ETC", " ETC")
PAIR_TYPES = (
    ("ETCETERA", "ETCETERA"),
    ("ETCETERA", "#TCETERA"),
    (" ET CETERA", " ET CETERA"),
    ("ETC", "ETC"),
    (" ETC", " ETC"),
)
RESULT = ROOT / "results/work/W288/suffixes.json"


def pattern(sequence):
    seen = {}
    return tuple(seen.setdefault(symbol, len(seen)) for symbol in sequence)


def fits_scope(record, scope):
    _, _, distance, _ = record
    return scope == "all" or 0 <= distance <= (0 if scope == "flush" else 3)


def primary_catalog(packet, tokens):
    proper, exact = [], []
    required = [(a, b) for a, b in combinations(range(len(tokens)), 2) if tokens[a] == tokens[b]]
    repeat_counts = {scope: Counter() for scope in SCOPES}
    expected = pattern(tokens)
    for panel, (values, rows) in enumerate(zip(packet.values, packet.row_pairs)):
        ends = {row: index for index, row in enumerate(rows)}
        first_end = max(len(tokens), CUTOFF + 1)
        for last in range(first_end, len(values)):
            start = last - len(tokens) + 1
            glyphs = values[start:last + 1]
            row = rows[last]
            distance = ends[row] - last if rows[start] == row else -1
            record = panel, last, distance, glyphs
            satisfied = [(a, b) for a, b in required if glyphs[a] == glyphs[b]]
            if satisfied:
                for scope in SCOPES:
                    if fits_scope(record, scope):
                        repeat_counts[scope].update(satisfied)
            if len(satisfied) == len(required):
                proper.append(record)
                if pattern(glyphs) == expected:
                    exact.append(record)
    counts = {
        scope: {
            "required_ties": {f"{a + 1}={b + 1}": repeat_counts[scope][a, b] for a, b in required},
            "all_required_ties": sum(fits_scope(r, scope) for r in proper),
            "injective_fits": sum(fits_scope(r, scope) for r in exact),
        }
        for scope in SCOPES
    }
    return counts, exact


def independent_catalog(packet, tokens):
    hits = []
    for panel, (values, rows) in enumerate(zip(packet.values, packet.row_pairs)):
        for start in range(1, len(values) - len(tokens) + 1):
            last = start + len(tokens) - 1
            if last <= CUTOFF:
                continue
            glyphs = values[start:last + 1]
            if not relations_match(tokens, glyphs):
                continue
            physical_slack = -1
            if all(row == rows[start] for row in rows[start:last + 1]):
                physical_end = last + 1
                while physical_end < len(rows) and rows[physical_end] == rows[start]:
                    physical_end += 1
                physical_slack = physical_end - last - 1
            hits.append((panel, last, physical_slack, glyphs))
    return hits


def same_chart(left_tokens, right_tokens, left_records, right_records):
    hits = []
    mixed = left_tokens != right_tokens
    indexed = defaultdict(list)
    for record in right_records:
        indexed[record[-1][1:] if mixed else record[-1]].append(record)
    for left in left_records:
        glyphs = left[-1]
        for right in indexed[glyphs[1:] if mixed else glyphs]:
            if left[0] == right[0]:
                continue
            if mixed:
                if right[-1][0] in glyphs:
                    continue
            elif right <= left:
                continue
            assert relations_match(left_tokens + right_tokens, glyphs + right[-1])
            hits.append((left, right))
    return hits


def independent_count(left, right, separate_initial_tag, scope):
    def per_panel(records):
        counts = defaultdict(Counter)
        for record in records:
            if fits_scope(record, scope):
                glyphs = record[-1]
                counts[glyphs[1:] if separate_initial_tag else glyphs][record[0]] += 1
        return counts

    left_groups, right_groups = per_panel(left), per_panel(right)
    total = 0
    for core in left_groups.keys() & right_groups.keys():
        a, b = left_groups[core], right_groups[core]
        total += sum(a.values()) * sum(b.values())
        total -= sum(count * b[panel] for panel, count in a.items())
    if not separate_initial_tag:
        assert total % 2 == 0
        total //= 2
    return total


def record_dict(packet, tokens, record):
    panel, last, gap, glyphs = record
    return {
        "panel": PANELS[panel],
        "start": last - len(tokens) + 1,
        "last": last,
        "row_pair": packet.row_pairs[panel][last],
        "cells_to_physical_end": gap if gap >= 0 else None,
        "glyphs": glyphs,
    }


def screen_suffixes(packet, physical, detail=False):
    summary, catalogs, independent = {}, {}, {}
    for tokens in FORMS:
        summary[tokens], catalogs[tokens] = primary_catalog(packet, tokens)
        independent[tokens] = independent_catalog(physical, tokens)
        assert catalogs[tokens] == independent[tokens]
    output = {"locals": summary, "pair_counts": {}, "totals": {scope: Counter() for scope in SCOPES}}
    if detail:
        output["expanded_local_windows"] = {
            tokens: [record_dict(packet, tokens, record) for record in catalogs[tokens]]
            for tokens in FORMS[:3]
        }
        output["pairs"] = {}
    for num, (left, right) in enumerate(PAIR_TYPES):
        label = f"{left}|{right}"
        hits = same_chart(left, right, catalogs[left], catalogs[right])
        output["pair_counts"][label] = {}
        for scope in SCOPES:
            count = sum(fits_scope(a, scope) and fits_scope(b, scope) for a, b in hits)
            assert count == independent_count(independent[left], independent[right], left != right, scope)
            output["pair_counts"][label][scope] = count
            output["totals"][scope]["expanded" if num < 3 else "short"] += count
        if detail:
            output["pairs"][label] = [
                (record_dict(packet, left, a), record_dict(packet, right, b)) for a, b in hits
            ]
    return output


def qualify_suffix_controls():
    cases = []
    case = 0
    for arm, (heads, abbreviation) in LITERALS.items():
        for mode in MODES:
            positive, negative, intended, _, _ = make_control(case, heads, abbreviation, mode)
            spaces, tagged, reverse = mode
            ordered = heads[::-1] if reverse else heads
            clauses = [make_clause(head, abbreviation, spaces, tagged) for head in ordered]
            forms = [clause.tokens[len(clause.head):] for clause in clauses]
            label = "|".join(sorted(forms, key=FORMS.index))
            expected = sorted((PANELS[w.panel], w.last) for w in intended)
            for identity, packet in (("positive", positive), ("wrong_head", negative)):
                detail = screen_suffixes(packet, physical_plant(packet), detail=True)
                assert any(
                    sorted([(a["panel"], a["last"]), (b["panel"], b["last"])]) == expected
                    and a["cells_to_physical_end"] == b["cells_to_physical_end"] == 0
                    for a, b in detail["pairs"][label]
                )
                cases.append({"case": case, "type": identity, "suffixes": label, "coordinates": expected})
            case += 1
    return cases


def seam_preserving_shuffle(rng):
    def head_shuffle(head):
        result = []
        words = head.split()
        for index, word in enumerate(words):
            if index == len(words) - 1:
                letters, fixed = list(word[:-1]), word[-1]
            else:
                letters, fixed = list(word), ""
            rng.shuffle(letters)
            result.append("".join(letters) + fixed)
        return " ".join(result)

    return {
        arm: (tuple(head_shuffle(head) for head in heads), abbreviation)
        for arm, (heads, abbreviation) in LITERALS.items()
    }


def glyph_shuffle(rng, packet):
    values, attempts = [], []
    for panel in packet.values:
        prefix, suffix = panel[:CUTOFF + 1], panel[CUTOFF + 1:]
        for attempt in range(1, GLYPH_CAP + 1):
            candidate = list(suffix)
            rng.shuffle(candidate)
            draw = prefix + tuple(candidate)
            if all(a != b for a, b in zip(draw, draw[1:])):
                assert len(draw) == len(panel) and Counter(draw) == Counter(panel)
                assert draw[:CUTOFF + 1] == prefix
                values.append(draw)
                attempts.append(attempt)
                break
        else:
            raise RuntimeError("glyph shuffle cap exhausted; null UNKNOWN")
    return tuple(values), attempts


def main():
    start = time.perf_counter()
    controls = qualify_suffix_controls()
    csv_packet, physical, hashes = read_eyes()
    eyes = screen_suffixes(csv_packet, physical, detail=True)
    suffix_seconds = time.perf_counter() - start

    primary = json.loads((RESULT.parent / "primary.json").read_text(encoding="utf-8"))
    assert hashes == primary["inputs_sha256"]
    rng = random.Random(SEAM_SEED)
    seam_draws = []
    for _ in range(NULL_DRAWS):
        sources = seam_preserving_shuffle(rng)
        score = screen(csv_packet, physical, sources)
        for arm, (heads, _) in sources.items():
            assert all(a[-1] == b[-1] for a, b in zip(heads, LITERALS[arm][0]))
            assert score[arm]["comparisons"] == primary["eyes"][arm]["comparisons"]
        seam_draws.append({"heads": sources, "scores": {arm: row["score"] for arm, row in score.items()}})
    seam_tails = {
        arm: 1 + sum(draw["scores"][arm] >= primary["eyes"][arm]["score"] for draw in seam_draws)
        for arm in LITERALS
    }
    seam_seconds = time.perf_counter() - start - suffix_seconds

    rng = random.Random(GLYPH_SEED)
    nulls, counts = [], []
    for _ in range(NULL_DRAWS):
        values, attempts = glyph_shuffle(rng, csv_packet)
        # Carry the synthetic values through the independent physical triangle extractor.
        shuffled = Packet(values, csv_packet.row_pairs)
        nulls.append(screen_suffixes(shuffled, physical_plant(shuffled)))
        counts.extend(attempts)
    tails = {
        arm: 1 + sum(draw["totals"]["all"][arm] >= eyes["totals"]["all"][arm] for draw in nulls)
        for arm in LITERALS
    }
    result = {
        "inputs_sha256": hashes,
        "script_sha256": sha256(Path(__file__).read_bytes()),
        "run_note_sha256": sha256(NOTE.read_bytes()),
        "seam_seed": SEAM_SEED,
        "glyph_seed": GLYPH_SEED,
        "controls": controls,
        "eyes": eyes,
        "seam_draws": seam_draws,
        "seam_tails": seam_tails,
        "glyph_nulls": nulls,
        "glyph_tails": tails,
        "tail_denominator": NULL_DRAWS + 1,
        "glyph_attempts": dict(Counter(counts)),
        "seconds": time.perf_counter() - start,
        "component_seconds": [suffix_seconds, seam_seconds],
    }
    RESULT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({
        "eyes": eyes["totals"], "seam_tails": seam_tails, "tails": tails, "seconds": result["seconds"]
    }))


if __name__ == "__main__":
    main()
