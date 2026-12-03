"""Replay held-out predictions and estimate paired compression contrasts."""

import argparse
import itertools
from bisect import bisect_left
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import accumulate
from math import comb

from common import (
    CASES, GEN, RESULTS, ROOT, STARTS, TRAIN, WIDTH, answer_path, digest, input_path,
    native, oracle_path, output_path, read, relaxed_capacity, rng, utc, w150, write,
)
from fit import FIT_MODES, MODELS, native_windows, rate_envelopes, register, search


def reverse_support(model, units, capacity, rows, choices, width=WIDTH):
    """Rebuild the pruning receipt via backward reachability and set intersection."""
    inventory = set(units if model == "variable" else units[:len(capacity)])
    ids = {unit: i for i, unit in enumerate(units)}
    domains = {}
    for row, start in zip(rows, choices):
        labels = row["view"][start:start + width]
        source = row["source"]
        if any(a == b for a, b in zip(labels, labels[1:])):
            return None
        length = len(source)
        paths = {length}
        backwards = [paths]
        for _ in labels:
            paths = {before for end in paths for before in range(max(0, end - 3), end)
                     if (source[before:end] in inventory if model == "variable"
                         else any(letter in inventory for letter in source[before:end]))}
            backwards.append(paths)
        if 0 not in paths:
            return None
        reached = {0}
        for i, glyph in enumerate(labels):
            values = set()
            next_reached = set()
            for left in reached:
                for right in range(left + 1, min(length, left + 3) + 1):
                    if right not in backwards[width - i - 1]:
                        continue
                    spelling = source[left:right]
                    legal = {spelling} if model == "variable" else set(spelling)
                    support = inventory & legal
                    if support:
                        values.update(ids[value] for value in support)
                        next_reached.add(right)
            domains[glyph] = domains.get(glyph, values) & values
            if not domains[glyph]:
                return None
            reached = next_reached
    return domains


def literal_keys(model, rows, starts, units, capacity, width):
    glyphs = [row["view"][start:start + width] for row, start in zip(rows, starts)]
    if any(any(a == b for a, b in zip(window, window[1:])) for window in glyphs):
        return []
    labels = sorted({glyph for window in glyphs for glyph in window})
    cap = [1] * len(units) if model == "variable" else capacity
    keys = []
    for values in itertools.product(range(len(cap)), repeat=len(labels)):
        if any(count > cap[v] for v, count in Counter(values).items()):
            continue
        key = dict(zip(labels, values))
        legal = True
        for sequence, row in zip(glyphs, rows):
            source = row["source"]
            fits = False
            for widths in itertools.product((1, 2, 3), repeat=width):
                if sum(widths) != len(source):
                    continue
                edges = list(accumulate(widths, initial=0))
                blocks = [source[a:b] for a, b in zip(edges, edges[1:])]
                if all((units[key[g]] == block if model == "variable" else units[key[g]] in block)
                       for g, block in zip(sequence, blocks)):
                    fits = True
                    break
            if not fits:
                legal = False
                break
        if legal:
            keys.append(key)
    return keys


def tiny():
    register()
    units = ["A", "B", "AA", "AB", "BA"]
    capacity = [2, 2]
    generator = rng("EN", 0, "tiny")
    signed_cells = Counter()
    projected = 0
    populations = Counter()
    for case in range(144):
        width = 2 if case < 120 else 3
        unit_count = 1 if case % 3 == 0 else 2
        rows = [dict(view=[generator.randrange(3) for _ in range(width + 2)],
                     source="".join(generator.choice("AB") for _ in range(
                         generator.randrange(width, 3 * width + 1))))
                for _ in range(unit_count)]
        for model in MODELS:
            records, _ = search(model, units, capacity, rows, [STARTS] * unit_count, width, budget=3)
            live_count = 0
            for record in records:
                starts = record["starts"]
                truth = literal_keys(model, rows, starts, units, capacity, width)
                expected = "SAT" if truth else "UNSAT"
                assert record["status"] == expected, (record, truth)
                if record.get("reason") == "local":
                    assert reverse_support(model, units, capacity, rows, starts, width) is None
                if expected == "SAT":
                    live_count += 1
                    for glyph in truth[0]:
                        legal = {key[glyph] for key in truth}
                        allowed = record["domains"][glyph]
                        assert all(allowed & (1 << value) for value in legal)
                        if model == "variable":
                            assert (allowed > 0 and not allowed & (allowed - 1)) == (len(legal) == 1)
                        projected += 1
                signed_cells[model, expected] += 1
            populations[model, "none" if live_count == 0 else "one" if live_count == 1 else "many"] += 1
    costs = []
    expected_costs = []
    sized = ["A", "BB", "CCC"]
    for domain in itertools.product(range(8), repeat=3):
        for glyphs in ([], [0, 0, 1, 2], [1, 2, 1, 0, 2, 1]):
            scores = [sum(len(sized[key[glyph]]) for glyph in glyphs)
                      for key in itertools.permutations(range(3))
                      if all(mask & (1 << value) for mask, value in zip(domain, key))]
            expected_costs.append([min(scores), max(scores)] if scores else None)
            costs.append((glyphs, dict(enumerate(domain))))
    assert rate_envelopes(costs, sized) == expected_costs
    write(RESULTS / "tiny.json", dict(
        time=utc(), cases=144, tuple_counts={":".join(k): v for k, v in signed_cells.items()},
        endpoint_populations={":".join(k): v for k, v in populations.items()},
        supported_label_sets=projected, assignment_extrema=len(costs),
    ))


def source_index(edition):
    text = (ROOT / w150.CORPUS[edition]).read_text(encoding="utf-8-sig")
    runes = w150.independent_verse(edition, text)
    counts = Counter(word[pos:pos + size] for number in range(1, 26) for _, words in runes[number]
                     for word in words for size in (2, 3) for pos in range(len(word) - size + 1))
    ordered = {size: sorted((piece for piece in counts if len(piece) == size),
                            key=lambda piece: (-counts[piece], piece)) for size in (2, 3)}
    inventory = list(w150.ALPHABET[edition])
    for n in range(83 - len(inventory)):
        inventory.append(ordered[2 + n % 2][n // 2])
    units = sorted(inventory, key=lambda value: (-len(value), value))
    early_heads = defaultdict(set)
    indexed = {}
    for number, lines in runes.items():
        if number <= 25:
            for _, words in lines:
                line = "".join(words)
                if len(line) >= 12:
                    early_heads[line[:12]].add(number)
            continue
        rune = []
        heads = {}
        ends = []
        offset = 0
        for line_num, words in lines:
            if words:
                heads[line_num] = (len(rune), offset, "".join(words))
            for word in words:
                index = 0
                while index < len(word):
                    piece = next(unit for unit in units if word.startswith(unit, index))
                    rune.append(piece)
                    ends.append(line_num)
                    index += len(piece)
                offset += len(word)
        indexed[number] = (rune, heads, ends)
    return inventory, early_heads, indexed


def replay_source(window, indexed):
    rune, begin, end, first_line, last_line = window["location"]
    units, heads, lines = indexed[rune]
    anchor, offset, first = heads[first_line]
    cut = units[anchor:anchor + WIDTH]
    assert len(cut) == WIDTH and all(a != b for a, b in zip(cut, cut[1:]))
    assert offset == begin and end == begin + sum(map(len, cut)) and last_line == lines[anchor + WIDTH - 1]
    if "line_size" in window:
        assert len(first) == window["line_size"] and first[:12] == window["head"]
    else:
        assert len(first) >= 12
    assert "".join(cut) == "".join(window["blocks"])
    return cut


def lookup(key):
    glyph_to_letter = {g: letter for letter, glyphs in key.items() for g in glyphs}
    assert set(glyph_to_letter) == set(range(83)) and sum(map(len, key.values())) == 83
    return glyph_to_letter


def replay_placement(edition, row, packet, starts, indexed):
    inverse = lookup(row["key"]) if row["arm"] == "stochastic" else None
    if inverse:
        assert all(2 <= len(row["key"][letter]) <= quota
                   for letter, quota in zip(w150.ALPHABET[edition], relaxed_capacity(edition)))
    else:
        assert sorted(row["key"].values()) == list(range(83))
    if not inverse:
        shadow = row["shadow"]
        shadow_inverse = lookup(shadow["pools"])
        if shadow["within_cap"]:
            assert all(len(shadow["pools"][letter]) <= quota
                       for letter, quota in zip(w150.ALPHABET[edition], relaxed_capacity(edition)))
        else:
            by_label = {glyph: set(unit) for window in row["windows"]
                        for glyph, unit in zip(window["glyphs"], window["blocks"])}
            hall = shadow["hall"]
            letters = set().union(*(by_label[glyph] for glyph in hall["glyphs"]))
            cap = dict(zip(w150.ALPHABET[edition], relaxed_capacity(edition)))
            assert letters == set(hall["letters"])
            assert sum(cap[letter] for letter in letters) < len(hall["glyphs"])
    planned_hints = rng(edition, row["case"], "shifts")
    cuts = []
    for i, (window, public, start) in enumerate(zip(row["windows"], packet["windows"], starts)):
        cut = replay_source(window, indexed)
        cuts.append(cut)
        assert window["crop"] == 1 + planned_hints.randrange(-1, 2)
        assert start == 2 - window["crop"] and start in STARTS
        assert public["view"] == window["view"] == window["field"][window["crop"]:window["crop"] + 22]
        assert window["field"][2:22] == window["glyphs"] == public["view"][start:start + WIDTH]
        assert len(window["field"]) == 24 and not any(a == b for a, b in
                                                       zip(window["field"], window["field"][1:]))
        if i < TRAIN:
            assert public["source"] == "".join(cut)
        else:
            assert set(public) == {"view"}
        if inverse:
            assert Counter(map(len, cut)) == Counter(map(len, window["blocks"]))
            assert all(inverse[glyph] == block[p] for glyph, block, p in
                       zip(window["glyphs"], window["blocks"], window["offsets"]))
        else:
            cipher = [row["key"][unit] for unit in cut]
            assert cipher == window["glyphs"]
            # A separate deterministic alias chooser is applied to the physical blocks.
            picks = [shadow["selector"][unit] for unit in cut]
            assert all(letter == shadow_inverse[glyph] and letter in unit
                       for unit, (letter, glyph) in zip(cut, picks))
            shadow_cipher = [glyph for _, glyph in picks]
            shadow_field = window["field"][:2] + shadow_cipher + window["field"][22:]
            assert shadow_field == window["field"]
    return cuts


def audit_forecast(model, units, capacity, packet, fit):
    rows = packet["windows"][:TRAIN]
    for cell in fit["cells"]:
        starts = cell["starts"]
        raw = reverse_support(model, units, capacity, rows, starts)
        if cell.get("reason") == "local":
            assert raw is None, (model, starts)
        elif cell["status"] != "UNSAT":
            assert raw is not None
            windows = native_windows(rows, starts)
            for key, mask in cell["domains"].items():
                glyph = int(key)
                assert set(j for j in range(len(units)) if (mask >> j) & 1) <= raw[glyph]
            if cell["status"] == "SAT":
                native.key_witness(model, units, capacity, windows, cell["key"])
            if model == "variable":
                wanted = {}
                for window, call in zip(packet["windows"][TRAIN:], fit["calls"]):
                    if call:
                        wanted.update(zip(window["view"][call["start"]:call["stop"]], call["parts"]))
                queries = [(g, units.index(unit)) for g, unit in sorted(wanted.items())
                           if raw.get(g) != {units.index(unit)}]
                if queries:
                    check = native.invoke("audit", "feasible", model, units, capacity, windows, 0.6, queries)
                    statuses = [result["status"] for result in check["results"]]
                    assert "SAT" not in statuses, (cell, wanted)
                    if statuses != ["UNSAT"] * len(queries):
                        return False
    return True


def score_arms(edition, public, truth, starts, modes, units, capacity, indexed, early):
    cuts = replay_placement(edition, truth, public, starts, indexed)
    novel_text = [row["source"] for row in public["windows"][:TRAIN]]
    rates = []
    modes_scored = {}
    for mode, recorded in modes.items():
        graded = {}
        for model, fit in recorded["models"].items():
            audited = audit_forecast(model, units, capacity, public, fit)
            calls = []
            intervals = []
            for i, (window, call, bounds) in enumerate(zip(truth["windows"][TRAIN:], fit["calls"], fit["rates"]), TRAIN):
                known = starts[i]
                interval = bounds[str(known)]
                measured = sum(map(len, cuts[i]))
                witnesses = [cell for cell in fit["cells"] if cell["status"] == "SAT"]
                if interval is not None and truth["arm"] == "variable":
                    if model == "variable" or witnesses:
                        assert interval[0] <= measured <= interval[1]
                if interval is not None and truth["arm"] == "stochastic" and model == "omission":
                    assert interval[0] <= measured <= interval[1]
                intervals.append(dict(actual=measured, actual_start=known, by_start=bounds))
                if not call:
                    continue
                begin, stop = call["start"] - known, call["stop"] - known
                emitted = window["blocks"][begin:stop]
                char_offset = sum(map(len, window["blocks"][:begin]))
                literal = "".join(window["blocks"])[char_offset:char_offset + 8]
                valid_span = 0 <= begin < stop <= WIDTH
                assert valid_span
                if truth["arm"] == "variable":
                    physically_replayed = (emitted == call["parts"] and
                                           [truth["key"][u] for u in call["parts"]] == window["glyphs"][begin:stop])
                else:
                    inverse = lookup(truth["key"])
                    physically_replayed = all(inverse[glyph] in block for glyph, block in
                                              zip(window["glyphs"][begin:stop], call["parts"]))
                calls.append(dict(**call, target=i - TRAIN, clone=literal, correct=audited and
                                  literal == call["context"] and physically_replayed, original_span=[begin, stop],
                                  novel=not any(call["context"] in source for source in novel_text)))
            unique = all(len(candidates) == 1 for candidates in fit["training_starts"])
            right = fit["training_starts"] == [[start] for start in starts[:TRAIN]]
            possible_training_tuples = sum(cell["status"] != "UNSAT" for cell in fit["cells"])
            passed = right and bool(calls) and all(call["correct"] for call in calls)
            graded[model] = dict(
                calls=calls, rates=intervals, training_starts=fit["training_starts"], unique=unique,
                placement_correct=right, suitable=passed, audited=audited, states=fit["states"],
                unknown=fit["unknown"], incomplete=fit["incomplete"],
                possible_training_tuples=possible_training_tuples,
                reasons=dict(Counter(cell.get("reason", "witness") for cell in fit["cells"])),
            )
        modes_scored[mode] = graded

    for i in range(TRAIN, TRAIN + 4, 2):
        formula, ordinary = truth["windows"][i:i + 2]
        assert len(early[formula["head"]]) >= 2 and ordinary["head"] not in early
        assert formula["line_size"] == ordinary["line_size"]
        lengths = [sum(map(len, cut)) for cut in cuts[i:i + 2]]
        head_sizes = [bisect_left(list(accumulate(map(len, cut))), 12) + 1 for cut in cuts[i:i + 2]]
        rates.append(dict(
            head=formula["head"], ordinary_head=ordinary["head"],
            early_runes=sorted(early[formula["head"]]),
            same_rune=formula["location"][0] == ordinary["location"][0],
            letter_counts=lengths, prefix_glyph_counts=head_sizes,
        ))
    return dict(case=truth["case"], arm=truth["arm"], modes=modes_scored, contrasts=rates,
                shadow_max=truth["shadow"]["max_pool"] if truth["arm"] == "variable" else None,
                shadow_within_cap=truth["shadow"]["within_cap"] if truth["arm"] == "variable" else None)


def exact_sign_tail(votes):
    plus = sum(v > 0 for v in votes)
    minus = sum(v < 0 for v in votes)
    count = plus + minus
    tail = min(Fraction(1), Fraction(2 * sum(comb(count, k) for k in range(min(plus, minus) + 1)), 2 ** count))
    return dict(positive=plus, negative=minus, zero=len(votes) - count, p=float(tail),
                p_exact=str(tail), mean=float(sum(votes) / len(votes)))


def contrast_summary(rows):
    data = defaultdict(list)
    spans = defaultdict(list)
    matches = 0
    for packet in rows:
        if packet["arm"] != "variable":
            continue
        for i, row in enumerate(packet["contrasts"]):
            a, b = row["letter_counts"]
            ga, gb = row["prefix_glyph_counts"]
            matches += row["same_rune"]
            data[row["head"]].append((Fraction(20, b) - Fraction(20, a), Fraction(gb - ga, 12)))
            vars_uncertain = packet["modes"]["uncertain"]["variable"]["rates"][2 * i:2 * i + 2]
            f, o = (rate["by_start"][str(rate["actual_start"])] for rate in vars_uncertain)
            assert f and o
            spans[row["head"]].append((Fraction(20, o[1]) - Fraction(20, f[0]),
                                       Fraction(20, o[0]) - Fraction(20, f[1])))
    episodes = list(data.values())
    vote_full, vote_head = ([sum(pair[i] for pair in head) / len(head) for head in episodes] for i in (0, 1))
    materialized = [tuple(sum(row[i] for row in head) / len(head) for i in (0, 1))
                    for head in spans.values()]
    assert all(lo <= true <= hi for (lo, hi), true in zip(materialized, vote_full))
    return dict(distinct_heads=len(data), same_rune=matches,
                full_cut=exact_sign_tail(vote_full), first12=exact_sign_tail(vote_head),
                sealed_positive=sum(lo > 0 for lo, _ in materialized),
                sealed_negative=sum(hi < 0 for _, hi in materialized),
                sealed_crossing=sum(lo <= 0 <= hi for lo, hi in materialized))


def grade(edition):
    register()
    began = native.cpu()
    inventory, early, indexed = source_index(edition)
    source = input_path(edition)
    public = read(source)
    assert public["units"] == inventory
    hashes = read(RESULTS / "seal.json")["sha256"]
    modes = {}
    audit_cpu = {}
    for mode in FIT_MODES:
        path = output_path(edition, mode)
        assert digest(path) == hashes[path.name]
        sealed = read(path)
        assert sealed["input_sha"] == digest(source)
        assert sealed["starts_sha"] == (digest(oracle_path(edition)) if mode == "exact" else None)
        modes[mode] = {row["id"]: row for row in sealed["rows"]}
        audit_cpu[mode] = sealed["cpu"]
    truth = {row["id"]: row for row in read(answer_path(edition))}
    starts = {row["id"]: row["starts"] for row in read(oracle_path(edition))}
    assert len(public["packets"]) == len(truth) == len(starts) == 2 * CASES
    used = defaultdict(list)
    records = []
    for packet in public["packets"]:
        tag = packet["id"]
        row = truth[tag]
        if row["arm"] == "variable":
            for window in row["windows"]:
                rune, begin, end, *_ = window["location"]
                assert all(end <= lo or begin >= hi for lo, hi in used[rune])
                used[rune].append((begin, end))
        records.append(score_arms(edition, packet, row, starts[tag],
                                  {mode: data[tag] for mode, data in modes.items()},
                                  inventory, public["capacity"], indexed, early))
    elapsed = native.cpu() - began
    assert elapsed < 125
    write(RESULTS / f"primary_{edition}.json", dict(
        time=utc(), edition=edition, rows=records, contrasts=contrast_summary(records),
        fit_cpu=audit_cpu, replay_cpu=elapsed,
        enrollment=read(GEN / f"primary_{edition}_enrollment.json"),
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("tiny", "grade"))
    parser.add_argument("edition", nargs="?", choices=w150.ALPHABET)
    args = parser.parse_args()
    if args.stage == "tiny":
        tiny()
    else:
        grade(args.edition)
