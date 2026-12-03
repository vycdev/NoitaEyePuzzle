"""Finite substitution sensitivity at exactly the registered crib coordinates."""

import json
import random
import time
from collections import defaultdict
from itertools import combinations, product

from framing import atlas_windows, eye_bodies, passages
from paired_crib import ALPHABET, no_double, source_pair, tag_oracle, tagged, write_receipt
from source_power import bind, pattern

CONTROL_SEED = 1340333
MAX_EDITS = 3


def positions_mask(positions):
    return sum(1 << position for position in positions)


def required_masks(source, glyphs):
    types = tagged(source)
    masks = set()
    for i in range(2, len(source)):
        for j in range(2, i):
            same = glyphs[i] == glyphs[j]
            if same and source[i] != source[j]:
                masks.add(positions_mask((i, j)))
            elif same != (types[i] == types[j]):
                masks.add(positions_mask(set(range(i - 2, i + 1)) | set(range(j - 2, j + 1))))
    # A requirement that contains another provides no additional pruning.
    kept = []
    for mask in sorted(masks, key=lambda x: (bin(x).count("1"), x)):
        if not any(mask & child == child for child in kept):
            kept.append(mask)
    return kept


def edit_groups(glyphs):
    groups = defaultdict(list)
    for i, g in enumerate(glyphs[2:], 2):
        groups[g].append(i)
    return dict(groups)


def allowed_by_literal_checks(source, glyphs, types, changed, groups):
    """Independent mask audit: compare only relations whose inputs cannot move."""
    changed = frozenset(changed)
    for group in groups.values():
        if len({source[i] for i in group if i not in changed}) > 1:
            return False
    stable = [i for i in range(2, len(source)) if changed.isdisjoint((i, i - 1, i - 2))]
    return pattern(types[i] for i in stable) == pattern(glyphs[i] for i in stable)


def replacement_domains(source, glyphs, changed, alphabet, groups):
    domains = []
    live = frozenset(changed)
    for position in changed:
        choices = [c for c in alphabet if c != source[position]]
        if position >= 2:
            fixed = {source[i] for i in groups[glyphs[position]] if i not in live}
            if fixed:
                choices = [c for c in choices if c in fixed]
        domains.append(choices)
    return domains


def bind_replay(types, glyphs):
    forward = bind(types[2:], glyphs[2:])
    if forward is None:
        return False
    inverse = {g: t for t, g in forward.items()}
    assert tuple(forward[t] for t in types[2:]) == tuple(glyphs[2:])
    assert tuple(inverse[g] for g in glyphs[2:]) == types[2:]
    return True


def scan(source, glyphs, alphabet=ALPHABET, limit=MAX_EDITS, deadline=None, expected=None,
         keep_all=False, supplied_sites=None):
    """Exact bounded menu. Report only completed radii as finite negative evidence."""
    assert len(source) == len(glyphs)
    requirements = required_masks(source, glyphs)
    groups = edit_groups(glyphs)
    fixed_types = tag_oracle(source)
    glyph_pattern = pattern(glyphs[2:])
    audit = {"source": source, "necessary_edit_masks": requirements, "distances": [],
             "expected_found": False, "capped": False, "supplied_sites": supplied_sites}
    matched = []
    costs = range(limit + 1) if supplied_sites is None else (len(supplied_sites),)
    for cost in costs:
        stats = {"cost": cost, "sets_tested": 0, "sets_retained": 0, "strings_tested": 0,
                 "matches": 0, "first_match": None}
        site_sets = combinations(range(len(source)), cost) if supplied_sites is None else (supplied_sites,)
        for changed in site_sets:
            if deadline is not None and time.process_time() >= deadline:
                audit["capped"] = True
                return audit, matched
            stats["sets_tested"] += 1
            mask = positions_mask(changed)
            necessary = all(mask & required for required in requirements)
            assert necessary == allowed_by_literal_checks(source, glyphs, fixed_types, changed, groups)
            if not necessary:
                continue
            stats["sets_retained"] += 1
            choices = replacement_domains(source, glyphs, changed, alphabet, groups)
            letters = list(source)
            for replacements in product(*choices):
                stats["strings_tested"] += 1
                if stats["strings_tested"] % 256 == 0 and deadline is not None and time.process_time() >= deadline:
                    audit["capped"] = True
                    return audit, matched
                for position, letter in zip(changed, replacements):
                    letters[position] = letter
                candidate = "".join(letters)
                fit = glyph_pattern == pattern(tagged(candidate)[2:])
                assert fit == bind_replay(tag_oracle(candidate), glyphs)
                if fit:
                    stats["matches"] += 1
                    if stats["first_match"] is None:
                        stats["first_match"] = candidate
                    if keep_all:
                        matched.append(candidate)
                    audit["expected_found"] |= candidate == expected
        audit["distances"].append(stats)
    return audit, matched


def finite_audit():
    alphabet = "ABCD"
    words = ["".join(word) for word in product(alphabet, repeat=5)]
    types = {word: tag_oracle(word) for word in words}
    # Five partitions on the three scored cells. Every one has an explicit glyph realization.
    keys = [(0, 0, 0), (0, 0, 1), (0, 1, 0), (0, 1, 1), (0, 1, 2)]
    patterns = {word: pattern(tokens[2:]) for word, tokens in types.items()}
    cases = 0
    anchors = 0
    for source in words:
        expected = defaultdict(set)
        for word in words:
            changed = [i for i, (a, b) in enumerate(zip(source, word)) if a != b]
            if len(changed) <= MAX_EDITS:
                expected[patterns[word]].add(word)
                if changed and max(changed) < 2 and patterns[word] != patterns[source]:
                    anchors += 1
        for key in keys:
            glyphs = (3, 4) + key
            audit, matches = scan(source, glyphs, alphabet, keep_all=True)
            assert set(matches) == expected[key] and len(matches) == len(set(matches))
            cases += 1
    return {"words": len(words), "word_partition_cases": cases,
            "possible_partition_changes_from_warmup_edits_only": anchors}


def full_plants(sources, widths):
    rng = random.Random(CONTROL_SEED)
    rows = []
    for width, v, edits, replicate in product(widths, sources, range(1, MAX_EDITS + 1), range(2)):
        source = sources[v][:width]
        for draw in range(1, 10_001):
            slots = sorted(rng.sample(range(width), edits))
            letters = list(source)
            for i in slots:
                letters[i] = rng.choice(ALPHABET.replace(source[i], ""))
            edited = "".join(letters)
            types = tagged(edited)
            if no_double(types[2:]):
                break
        else:
            rows.append({"variant": v, "width": width, "sampled_edits": edits, "replicate": replicate,
                         "generation_capped": True})
            continue
        distinct = sorted(set(types))
        chart = dict(zip(distinct, rng.sample(range(83), len(distinct))))
        glyphs = tuple(chart[t] for t in types)
        inverse = {g: t for t, g in chart.items()}
        assert tuple(inverse[g] for g in glyphs) == tag_oracle(edited)
        result, _ = scan(source, glyphs, limit=edits, expected=edited,
                         supplied_sites=tuple(slots) if edits > 1 else None)
        assert result["expected_found"]
        assert result["distances"][-1]["cost"] == edits and result["distances"][-1]["matches"] > 0
        rows.append({"variant": v, "width": width, "sampled_edits": edits, "replicate": replicate,
                     "generation_capped": False, "draws": draw, "edited_positions": slots, "edited": edited,
                     "whole_prefix_no_double": no_double(glyphs), "result": result})
    return rows


def eye_scan(sources, rows, windows):
    start = time.process_time()
    deadline = start + 120
    runs = {}
    receipt = []
    for row in rows:
        for v, source in sources.items():
            glyphs = windows[row.identifier][0]
            assert pattern(glyphs[2:]) == pattern(windows[row.identifier][1][2:])
            prefix = source[:row.width]
            key = prefix, pattern(glyphs[2:])
            if key not in runs:
                runs[key], _ = scan(prefix, glyphs, deadline=deadline)
            result = runs[key]
            for stats in result["distances"]:
                witness = stats["first_match"]
                if witness:
                    assert all(bind_replay(tag_oracle(witness), leg) for leg in windows[row.identifier])
            receipt.append({"passage": row.identifier, "variant": v, "legs": row.legs,
                            "width": row.width, **result})
    return {"distinct_prefix_partition_problems": len(runs), "rows": receipt,
            "totals_by_distance_unique_problems": [{
                name: sum(report["distances"][cost][name] for report in runs.values()
                          if len(report["distances"]) > cost)
                for name in ("sets_tested", "sets_retained", "strings_tested", "matches")
            } for cost in range(MAX_EDITS + 1)],
            "cpu_seconds": round(time.process_time() - start, 6)}


def main():
    start = time.monotonic()
    hashes = {}
    rows = [row for row in passages(hashes) if row.width >= 27]
    sources = source_pair()
    finite = finite_audit()
    planted = full_plants(sources, sorted({row.width for row in rows}))
    windows = atlas_windows(eye_bodies(hashes), rows)
    eye = eye_scan(sources, rows, windows)
    summary = {"input_sha256": hashes, "finite_audit": finite, "plants": planted, "eye": eye,
               "runtime_seconds": round(time.monotonic() - start, 6)}
    write_receipt("edit_bound.json", summary)
    print(json.dumps({"finite": finite, "plants": len(planted),
                      "plants_capped": sum(row["generation_capped"] for row in planted),
                      "eye_capped": sum(row["capped"] for row in eye["rows"]),
                      "eye_totals": eye["totals_by_distance_unique_problems"],
                      "runtime_seconds": summary["runtime_seconds"]}))


if __name__ == "__main__":
    main()
