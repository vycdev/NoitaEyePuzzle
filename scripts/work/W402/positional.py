"""Bounded positional edits for the W402 photo head and the inverse-chart seam."""

import json
import random
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from time import perf_counter

from aligned import minimum_omissions
from indels import BUDGET, edit, separate_matches, width_combinations
from native_charts import physical_metadata
from screen import (DIAL, FIRST, OUT, PANELS, PHOTO, SECOND, all_sites, draw_chart, emit, physical_sites,
                    read_inputs)

TERMINAL = 7
HOLDOUT = 8
CAP = 2_000_000
MODES = ("flat", "pulse", "staircase")


class Capped(Exception):
    pass


class Work:
    def __init__(self):
        self.count = 0

    def tick(self):
        self.count += 1
        if self.count > CAP:
            raise Capped


def chart_for(source, observed, kept, injective):
    inverse, forward = {}, {}
    for i, j in kept:
        letter, glyph = source[i], observed[j]
        if glyph in inverse and inverse[glyph] != letter:
            return None
        if injective and letter in forward and forward[letter] != glyph:
            return None
        inverse[glyph] = letter
        forward[letter] = glyph
    return inverse


def recursive_paths(source, observed, budget, terminal, injective, work):
    """Advance along the two sequences while extending the chart only on exact diagonal steps."""
    n, m = len(source) - terminal, len(observed) - terminal
    terminal_pairs = tuple(zip(range(n, len(source)), range(m, len(observed))))

    def visit(i, j, remaining, pairs, inverse, forward):
        work.tick()
        if abs((n - i) - (m - j)) > remaining:
            return
        if i == n and j == m:
            total_pairs = pairs + terminal_pairs
            final = chart_for(source, observed, total_pairs, injective)
            if final is not None:
                yield final, total_pairs
            return
        if i < n and j < m:
            letter, glyph = source[i], observed[j]
            if inverse.get(glyph, letter) == letter and (not injective or forward.get(letter, glyph) == glyph):
                yield from visit(i + 1, j + 1, remaining, pairs + ((i, j),),
                                 {**inverse, glyph: letter}, {**forward, letter: glyph})
            if remaining:
                yield from visit(i + 1, j + 1, remaining - 1, pairs, inverse, forward)
        if remaining and i < n:
            yield from visit(i + 1, j, remaining - 1, pairs, inverse, forward)
        if remaining and j < m:
            yield from visit(i, j + 1, remaining - 1, pairs, inverse, forward)

    yield from visit(0, 0, budget, (), {}, {})


def aligned_masks(n, m, budget, terminal, work):
    """Independent order-preserving alignment via source and carrier indel subsets."""
    pre_n, pre_m = n - terminal, m - terminal
    suffix = tuple(zip(range(pre_n, n), range(pre_m, m)))
    possibilities = []
    for deletions in range(budget + 1):
        insertions = deletions + pre_m - pre_n
        if 0 <= insertions and deletions + insertions <= budget:
            possibilities.append((deletions + insertions, deletions, insertions))
    for subtotal, deletions, insertions in sorted(possibilities):
        for deleted in combinations(range(pre_n), deletions):
            kept_source = [i for i in range(pre_n) if i not in deleted]
            for inserted in combinations(range(pre_m), insertions):
                work.tick()
                kept_observed = [j for j in range(pre_m) if j not in inserted]
                yield tuple(zip(kept_source, kept_observed)), suffix, budget - subtotal


def mask_paths(source, observed, budget, terminal, injective, work):
    for aligned, suffix, remaining in aligned_masks(len(source), len(observed), budget, terminal, work):
        for count in range(remaining + 1):
            for changes in combinations(range(len(aligned)), count):
                work.tick()
                kept = tuple(pair for k, pair in enumerate(aligned) if k not in changes) + suffix
                chart = chart_for(source, observed, kept, injective)
                if chart is not None:
                    yield chart, kept


def photo_mask_assignment(source, observed, budget, work):
    for aligned, suffix, remaining in aligned_masks(len(source), len(observed), budget, 0, work):
        assert not suffix
        letters = "".join(source[i] for i, _ in aligned)
        labels = tuple((None, observed[j]) for _, j in aligned)
        counts = defaultdict(Counter)
        for letter, cell in zip(letters, labels):
            counts[letter][cell] += 1
        # One source letter can retain only its largest pile of identical glyphs.
        independent_upper = sum(max(piles.values()) for piles in counts.values())
        if len(letters) - independent_upper <= remaining and minimum_omissions(letters, labels, False) <= remaining:
            return True
    return False


def complete_chart(chart, source):
    seen = set(chart.values())
    unused = iter(glyph for glyph in DIAL if glyph not in chart)
    extended = chart.copy()
    for letter in dict.fromkeys(source):
        if letter not in seen:
            extended[next(unused)] = letter
    return extended


def edits_for(source, observed, pairs, chart, injective):
    """Build and validate a re-emission witness from retained edges and intervening edits."""
    reverse = defaultdict(list)
    for glyph, letter in complete_chart(chart, source).items():
        reverse[letter].append(glyph)
    emitted = [reverse[letter][0] for letter in source]
    for i, j in pairs:
        emitted[i] = observed[j]
    if injective:
        assert all(len(aliases) == 1 for aliases in reverse.values())
    decoder = {glyph: letter for letter, aliases in reverse.items() for glyph in aliases}
    assert "".join(decoder[glyph] for glyph in emitted) == source
    previous_i = previous_j = 0
    trace = []
    repaired = []
    for i, j in (*pairs, (len(source), len(observed))):
        a, b = emitted[previous_i:i], observed[previous_j:j]
        for before, after in zip(a, b):
            if before != after:
                trace.append(("substitute", before, after))
            repaired.append(after)
        trace.extend(("delete", value) for value in a[len(b):])
        trace.extend(("insert", value) for value in b[len(a):])
        repaired.extend(b[len(a):])
        if i < len(source):
            assert emitted[i] == observed[j]
            repaired.append(emitted[i])
        previous_i, previous_j = i + 1, j + 1
    assert tuple(repaired) == observed
    return trace


def paired_paths(route, first, second, observed, budgets, terminal, minimum, work):
    a, b = observed
    for left_chart, left_keep in route(first, a, budgets[0], 0, False, work):
        if sum(glyph in left_chart for glyph in b) < minimum:
            continue
        for right_chart, right_keep in route(second, b, budgets[1], terminal, False, work):
            work.tick()
            if any(glyph in left_chart and left_chart[glyph] != letter for glyph, letter in right_chart.items()):
                continue
            known = tuple((i, j) for i, j in right_keep if b[j] in left_chart)
            if len(known) < minimum or not any(i >= len(second) - terminal for i, _ in known):
                continue
            chart = complete_chart({**left_chart, **right_chart}, first + second)
            edits_a = edits_for(first, a, left_keep, chart, False)
            edits_b = edits_for(second, b, right_keep, chart, False)
            assert len(edits_a) <= budgets[0] and len(edits_b) <= budgets[1]
            return {"kept": [left_keep, right_keep], "forecasts": known, "edits": [edits_a, edits_b]}
    return None


def bit(letter):
    return 1 << (ord(letter) - ord("A"))


@lru_cache(maxsize=None)
def zero_diagonal_cost(n, m):
    rows = [list(range(m + 1))]
    for i in range(1, n + 1):
        row = [i]
        for j in range(1, m + 1):
            row.append(min(rows[-1][j - 1], rows[-1][j] + 1, row[-1] + 1))
        rows.append(row)
    return rows


@lru_cache(maxsize=None)
def possible_letters(source, observed_width, budget, terminal=0):
    n, m = len(source) - terminal, observed_width - terminal
    cells = []
    reference = []
    table = zero_diagonal_cost(n, m)
    for j in range(m):
        allowed = [i for i in range(n) if abs(i - j) + abs((n - i - 1) - (m - j - 1)) <= budget]
        via_paths = [i for i in range(n) if table[i][j] + table[n - i - 1][m - j - 1] <= budget]
        assert allowed == via_paths
        value = 0
        for i in allowed:
            value |= bit(source[i])
        cells.append(value)
        distinct = {source[i] for i in via_paths}
        reference.append(sum(bit(letter) for letter in distinct))
    suffix = [bit(letter) for letter in source[n:]]
    assert cells == reference
    return tuple(cells + suffix)


def allowable_by_label(observed, possible):
    labels = defaultdict(int)
    for value, mask in zip(observed, possible):
        labels[value] |= mask
    return labels


def chart_ceiling(observed, possible):
    counts = defaultdict(Counter)
    for glyph, bits in zip(observed, possible):
        while bits:
            one = bits & -bits
            counts[glyph][one] += 1
            bits ^= one
    return sum(max(counts_for_glyph.values()) for counts_for_glyph in counts.values())


def right_alignment_ceiling(source, taught, budget, terminal):
    n, m = len(source) - terminal, len(taught) - terminal
    prefix, carrier = tuple(bit(letter) for letter in source[:n]), taught[:m]
    terminal_credit = sum(bool(taught[m + i] & bit(letter)) for i, letter in enumerate(source[n:]))
    table = {(0, 0, 0): 0}
    for i in range(n + 1):
        for j in range(m + 1):
            for e in range(budget + 1):
                value = table.get((i, j, e))
                if value is None:
                    continue
                if i < n and j < m:
                    dest = i + 1, j + 1, e
                    score = value + bool(prefix[i] & carrier[j])
                    table[dest] = max(score, table.get(dest, -1))
                if e < budget and i < n:
                    dest = i + 1, j, e + 1
                    table[dest] = max(value, table.get(dest, -1))
                if e < budget and j < m:
                    dest = i, j + 1, e + 1
                    table[dest] = max(value, table.get(dest, -1))
    best = max(table.get((n, m, e), -100) for e in range(budget + 1))

    @lru_cache(maxsize=None)
    def independently(i, j, left):
        if i == n and j == m:
            return 0
        if abs((n - i) - (m - j)) > left:
            return -100
        options = []
        if i < n and j < m:
            options.append(bool(carrier[j] & prefix[i]) + independently(i + 1, j + 1, left))
        if left and i < n:
            options.append(independently(i + 1, j, left - 1))
        if left and j < m:
            options.append(independently(i, j + 1, left - 1))
        return max(options or [-100])

    assert best == independently(0, 0, budget)
    return best + terminal_credit


def bound(first, second, observed, budgets, terminal, minimum):
    a, b = observed
    left_budget, right_budget = budgets
    if abs(len(first) - len(a)) > left_budget or abs(len(second) - len(b)) > right_budget:
        return "length"
    ap = possible_letters(first, len(a), left_budget)
    bp = possible_letters(second, len(b), right_budget, terminal)
    can_teach = allowable_by_label(a, ap)
    taught = tuple(can_teach[value] for value in b)
    credited_positions = tuple(bool(taught[i] & bp[i]) for i in range(len(b)))
    if sum(credited_positions) < minimum or not any(credited_positions[-terminal:]):
        return "token-reach"
    required_a = max(len(first), len(a)) - left_budget
    required_b = max(len(second), len(b)) - right_budget
    if (chart_ceiling(a, ap) < required_a or chart_ceiling(b, bp) < required_b or
            chart_ceiling(a + b, ap + bp) < required_a + required_b):
        return "chart-capacity"
    if right_alignment_ceiling(second, taught, right_budget, terminal) < minimum:
        return "ordered-transfer"
    return "exact-search"


def photo_pair(source, raw, budget):
    a, b = Work(), Work()
    try:
        witness = next(recursive_paths(source, raw, budget, 0, True, a), None)
        independent = photo_mask_assignment(source, raw, budget, b)
        assert (witness is not None) == independent
        if witness is not None:
            chart, kept = witness
            trace = edits_for(source, raw, kept, chart, True)
            assert len(trace) <= budget
            return "compatible", {"text": source, "edits": trace, "kept": kept}, (a.count, b.count)
        return "incompatible", None, (a.count, b.count)
    except Capped:
        return "UNKNOWN", None, (a.count, b.count)


def pair_check(first, second, observed, budgets, terminal, minimum):
    a, b = Work(), Work()
    try:
        primary = paired_paths(recursive_paths, first, second, observed, budgets, terminal, minimum, a)
        independent = paired_paths(mask_paths, first, second, observed, budgets, terminal, minimum, b)
        assert (primary is None) == (independent is None)
        return ("compatible" if primary is not None else "incompatible"), primary, (a.count, b.count)
    except Capped:
        return "UNKNOWN", None, (a.count, b.count)


def modify(reads, count, rng, plan_cycle=0, right_terminal=0):
    out = list(reads)
    spent = [0] * len(reads)
    for k in range(count):
        leg = k % len(out)
        op = ("insert", "delete", "substitute")[(plan_cycle + k) % 3]
        protected = right_terminal if leg == 1 else 0
        room = len(out[leg]) - protected
        if room == 0:
            op = "insert"
        slot = rng.randrange(room + (op == "insert"))
        out[leg] = edit(out[leg], op, slot, rng.choice(DIAL))
        spent[leg] += 1
    return tuple(out), tuple(spent)


def controls(rng):
    tiny = Counter()
    for i in range(72):
        left = "".join(rng.choices("ABCDE", k=4 + i % 4))
        right = left[:3] + "".join(rng.choices("ABCDE", k=3)) + left[-2:]
        chart = draw_chart(left + right, rng)
        a, b = emit(left, chart), emit(right, chart)
        if i % 2:
            (a,), _ = modify((a,), i % 3, rng, i // 4)
            decision, _, _ = photo_pair(left, a, 2)
            assert decision == "compatible"
            tiny["photo_positive"] += 1
        elif i % 4 == 2:
            a = tuple(rng.choices(tuple(range(5)), k=len(a)))
            decision, _, _ = photo_pair(left, a, 1)
            assert decision != "UNKNOWN"
            tiny[f"photo_random_{decision}"] += 1
        else:
            (a, b), spent = modify((a, b), i % 3, rng, i // 4, 2)
            decision, _, _ = pair_check(left, right, (a, b), spent, 2, 1)
            assert decision == "compatible"
            assert bound(left, right, (a, b), spent, 2, 1) == "exact-search"
            b = tuple((value + 1) % 83 for value in b)
            decision, _, _ = pair_check(left, right, (a, b), spent, 2, 1)
            assert decision != "UNKNOWN"
            if decision == "compatible":
                assert bound(left, right, (a, b), spent, 2, 1) == "exact-search"
            tiny[f"pair_wrongs_{decision}"] += 1
            tiny["pair_positive"] += 1

    records = []
    for i in range(12):
        (raw,), _ = modify((emit(PHOTO, draw_chart(PHOTO, rng)),), i % 5, rng, i // 4)
        decision, _, work = photo_pair(PHOTO, raw, BUDGET)
        assert decision == "compatible"
        records.append({"case": "photo", "outcome": decision, "work": work})

    for mode in MODES:
        for i in range(12):
            chart = draw_chart(FIRST + SECOND, rng)
            left = list(emit(FIRST, chart))
            left[11] = rng.choice(sorted(set(DIAL) - set(chart.values())))
            a = tuple(left)
            b = emit(SECOND, chart)
            (a, b), spent = modify((a, b), i % 5, rng, i // 4, TERMINAL)
            left_rows = tuple((37 + j) // 26 for j in range(len(a)))
            right_rows = tuple((37 + len(a) + i % 4 + j) // 26 for j in range(len(b)))
            phase_a = left_rows if mode == "staircase" else (0,) * len(a)
            phase_b = right_rows if mode == "staircase" else (int(mode == "pulse"),) * len(b)
            raw_a, raw_b = tuple((x + p) % 83 for x, p in zip(a, phase_a)), tuple((x + p) % 83 for x, p in zip(b, phase_b))
            normalized = (tuple((x - p) % 83 for x, p in zip(raw_a, phase_a)),
                          tuple((x - p) % 83 for x, p in zip(raw_b, phase_b)))
            assert normalized == (a, b)
            assert bound(FIRST, SECOND, normalized, spent, TERMINAL, HOLDOUT) == "exact-search"
            decision, _, work = pair_check(FIRST, SECOND, normalized, spent, TERMINAL, HOLDOUT)
            assert decision == "compatible"
            records.append({"case": "maxim", "mode": mode, "outcome": decision, "work": work})
            disjoint = dict(zip(dict.fromkeys(SECOND), rng.sample(sorted(set(DIAL) - set(a)), len(set(SECOND)))))
            wrong = emit(SECOND, disjoint)
            assert not set(a) & set(wrong)
            assert bound(FIRST, SECOND, (a, wrong), (BUDGET, BUDGET), TERMINAL, HOLDOUT) == "token-reach"
            records.append({"case": "disjoint", "mode": mode, "outcome": "zero raw overlap"})
    return tiny, records


def main(start_utc):
    started = perf_counter()
    tiny, planted = controls(random.Random("W402:positional-edits:v1"))
    eye, csv, tags, lengths = read_inputs()
    _, _, csv_rows = physical_metadata(lengths)
    assert tags == csv_rows
    photo = []
    source_photo_counts = Counter(PHOTO)
    for panel, body in enumerate(eye):
        for width in range(len(PHOTO) - BUDGET, len(PHOTO) + BUDGET + 1):
            for left in range(2, len(body) - width + 1):
                observed = body[left:left + width]
                lower = max(len(PHOTO), width) - separate_matches(source_photo_counts, Counter(observed))
                if lower <= BUDGET:
                    assert observed == csv[panel][left:left + width]
                    result, witness, work = photo_pair(PHOTO, observed, BUDGET)
                    photo.append({"panel": PANELS[panel], "span": [left, left + width], "lower": lower,
                                  "outcome": result, "witness": witness, "work": work})

    summaries = {mode: {"geometries": 0, "budget_divisions": Counter(), "offered_exact": 0,
                        "no_qualified_division": 0} for mode in MODES}
    exact = []
    for left_width, right_width in width_combinations():
        places = all_sites(tags, left_width, right_width)
        assert places == physical_sites(lengths, left_width, right_width)
        for site in places:
            if site.left_start < 2:
                continue
            physical = site.take(eye)
            replay = site.take(csv)
            rows_a, rows_b = site.take(tags)
            reference_rows = site.take(csv_rows)
            assert physical == replay and (rows_a, rows_b) == reference_rows
            for mode in MODES:
                summary = summaries[mode]
                summary["geometries"] += 1
                a, b = physical
                if mode == "pulse":
                    normalized = (a, tuple((glyph - 1) % 83 for glyph in b))
                elif mode == "staircase":
                    normalized = (tuple((glyph - row) % 83 for glyph, row in zip(a, rows_a)),
                                  tuple((glyph - row) % 83 for glyph, row in zip(b, rows_b)))
                else:
                    normalized = physical
                tested = False
                for left_budget in range(BUDGET + 1):
                    budgets = (left_budget, BUDGET - left_budget)
                    stage = bound(FIRST, SECOND, normalized, budgets, TERMINAL, HOLDOUT)
                    summary["budget_divisions"][stage] += 1
                    if stage == "exact-search":
                        tested = True
                        result, witness, work = pair_check(FIRST, SECOND, normalized, budgets, TERMINAL, HOLDOUT)
                        exact.append({"mode": mode, **site.record(), "budgets": budgets, "outcome": result,
                                      "witness": witness, "work": work})
                summary["offered_exact"] += tested
                summary["no_qualified_division"] += not tested
    payload = {"start_utc": start_utc, "runtime_seconds": perf_counter() - started, "photo": photo,
               "maxim_summaries": summaries, "maxim_exact": exact, "controls": planted, "tiny_controls": tiny}
    (OUT / "positional.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: payload[key] for key in ("runtime_seconds", "photo", "maxim_summaries", "maxim_exact",
                                                 "tiny_controls")}, indent=2))


if __name__ == "__main__":
    main(sys.argv[1])
