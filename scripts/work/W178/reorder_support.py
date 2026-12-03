"""Exhaust compatibility over all within-word Greek source reorders."""

import json
import math
from collections import Counter, defaultdict
from itertools import combinations, product
from time import perf_counter

import gap_screen
import independent
import screen


OUTPUT = screen.OUTPUT.with_name("reorder_support.json")
HEAD_WORDS = tuple(word for words in screen.WORDS[:2] for word in words)
TAIL_WORDS = tuple(word for words in screen.WORDS[2:] for word in words)
RETRY_BUDGET = 300


class BudgetReached(Exception):
    pass


def word_profiles(literals, visible):
    quotas = [Counter(word) for word in literals]
    profiles = defaultdict(dict)
    for i, word in enumerate(visible):
        for glyph, count in Counter(word).items():
            profiles[glyph][i] = count
    return quotas, profiles


def search_glyphs(literals, visible, cap, deadline=float("inf")):
    quotas, profiles = word_profiles(literals, visible)
    domains = {
        glyph: [c for c in quotas[next(iter(uses))]
                if all(quotas[i][c] >= needed for i, needed in uses.items())]
        for glyph, uses in profiles.items()
    }
    if any(not domain for domain in domains.values()):
        return None
    available = dict.fromkeys(set("".join(literals)), cap)
    assignment = {}

    def visit(todo):
        if perf_counter() > deadline:
            raise BudgetReached
        if not todo:
            return True
        choices = {}
        supply = defaultdict(list)
        for glyph in todo:
            uses = profiles[glyph]
            remaining = [c for c in domains[glyph] if available[c]
                         and all(quotas[i][c] >= count for i, count in uses.items())]
            if not remaining:
                return False
            choices[glyph] = remaining
            for c in remaining:
                for i, count in uses.items():
                    supply[c, i].append(count)
                supply[c, -1].append(sum(uses.values()))
        for letter, left in available.items():
            quota = [row[letter] for row in quotas]
            for i, needed in enumerate(quota + [sum(quota)]):
                bucket = supply[letter, i if i < len(quotas) else -1]
                if needed and sum(sorted(bucket, reverse=True)[:left]) < needed:
                    return False
        glyph = min(todo, key=lambda g: (len(choices[g]), -len(profiles[g]), g))
        uses = profiles[glyph]
        for letter in choices[glyph]:
            available[letter] -= 1
            for i, count in uses.items():
                quotas[i][letter] -= count
            assignment[glyph] = letter
            if visit(todo - {glyph}):
                return True
            available[letter] += 1
            for i, count in uses.items():
                quotas[i][letter] += count
            del assignment[glyph]
        return False

    return assignment if visit(frozenset(profiles)) else None


def search_letters(literals, visible, cap, deadline=float("inf")):
    glyphs = sorted(set().union(*map(set, visible)))
    vectors = [tuple(row.count(g) for row in visible) for g in glyphs]
    # Distinct glyphs cover at most the length of any word, so the four-bit
    # components cannot carry when the packed quota vectors are added.
    assert max(map(len, literals)) < 16
    packed = [sum(n << (4 * j) for j, n in enumerate(row)) for row in vectors]
    letters = sorted(set("".join(literals)))
    rows = []
    for k, c in enumerate(letters):
        demand = tuple(word.count(c) for word in literals)
        total = sum(n << (4 * j) for j, n in enumerate(demand))
        allowed = [i for i, row in enumerate(vectors)
                   if all(have <= want for have, want in zip(row, demand))]
        for size in range(1, cap + 1):
            for choice in combinations(allowed, size):
                if sum(packed[i] for i in choice) == total:
                    mask = (1 << (len(glyphs) + k)) | sum(1 << i for i in choice)
                    rows.append((mask, c, choice))
    columns = [[] for _ in range(len(glyphs) + len(letters))]
    for index, (mask, _, _) in enumerate(rows):
        left = mask
        while left:
            bit = left & -left
            columns[bit.bit_length() - 1].append(index)
            left ^= bit
    if any(not candidates for candidates in columns):
        return None
    failed = set()

    def visit(remaining):
        if perf_counter() > deadline:
            raise BudgetReached
        if not remaining:
            return ()
        if remaining in failed:
            return None
        options = None
        needed = remaining
        while needed:
            bit = needed & -needed
            valid = [index for index in columns[bit.bit_length() - 1]
                     if rows[index][0] & remaining == rows[index][0]]
            if not valid:
                failed.add(remaining)
                return None
            if options is None or len(valid) < len(options):
                options = valid
            needed ^= bit
        for index in options:
            rest = visit(remaining ^ rows[index][0])
            if rest is not None:
                return index, *rest
        failed.add(remaining)
        return None

    cover = visit((1 << len(columns)) - 1)
    if cover is None:
        return None
    return {glyphs[i]: rows[index][1] for index in cover for i in rows[index][2]}


def check_witness(literals, visible, cap, assigned):
    inverse = defaultdict(set)
    for glyph, letter in assigned.items():
        inverse[letter].add(glyph)
    assert all(len(aliases) <= cap for aliases in inverse.values())
    words = tuple("".join(assigned[g] for g in symbols) for symbols in visible)
    assert all(Counter(target) == Counter(decoded) for target, decoded in zip(literals, words))
    for plain, coded in zip(words, visible):
        assert all(g in inverse[c] for c, g in zip(plain, coded))
    return words


def checked(literals, visible, cap, deadline=float("inf")):
    found = search_glyphs(literals, visible, cap, deadline)
    replayed = search_letters(literals, visible, cap, deadline)
    assert (found is None) == (replayed is None)
    if found is None:
        return None
    check_witness(literals, visible, cap, replayed)
    return check_witness(literals, visible, cap, found)


def map_words(bodies, layout):
    spells = []
    for (body, at), words in zip(screen.field_coordinates(layout), screen.WORDS):
        for word in words:
            spells.append(bodies[body][at:at + len(word)])
            at += len(word)
    return tuple(spells)


def controls():
    rows = []
    for case in range(16):
        layout, cap, planted, _, shared, _ = screen.make_plant(case)
        fields, _ = gap_screen.source_shuffle(500_000 + case)
        glyphs = [list(body) for body in planted]
        used = [Counter(), Counter()]
        names = set("".join(fields[:2]))
        for i, ((body, at), phrase) in enumerate(zip(screen.field_coordinates(layout), fields)):
            part = i // 2
            for j, letter in enumerate(phrase):
                alias = used[part][letter] % cap
                if part == 1 and letter in names:
                    alias = 0
                glyphs[body][at + j] = shared[letter][alias]
                used[part][letter] += 1
        independent.literal_replay(glyphs, fields, layout, cap)
        exact = checked(HEAD_WORDS + TAIL_WORDS, map_words(glyphs, layout), cap)
        assert exact is not None
        (b, at), (_, issuer) = screen.field_coordinates(layout)[:2]
        glyphs[b][issuer] = glyphs[b][at]
        assert checked(HEAD_WORDS + TAIL_WORDS, map_words(glyphs, layout), cap) is None
        rows.append({"case": case, "cap": cap, "layout": layout, "shuffled": fields,
                     "found_order": exact, "foil_rejected": True})
    return rows


def visible_pair(body, start, gap, words):
    out = []
    for i, field in enumerate(words):
        for word in field:
            out.append(body[start:start + len(word)])
            start += len(word)
        if not i:
            start += gap
    return tuple(out)


def scan(bodies, deadline):
    sites = [{}, {}]
    for b, row in enumerate(bodies):
        for half, (starts, gaps) in enumerate(((screen.NAME_STARTS, screen.NAME_GAPS),
                                                (screen.PLACEHOLDER_STARTS, screen.PLACEHOLDER_GAPS))):
            for start, gap in product(starts, gaps):
                sites[half][b, start, gap] = visible_pair(row, start, gap, screen.WORDS[2 * half:2 * half + 2])
    counts = {}
    for cap in screen.CAPS:
        stage = {"names": None, "placeholders": None, "joined_solver_calls": 0,
                 "exact_layout_support": 0, "forecast_layout_support": 0, "witness": None,
                 "forecast_witness": None, "complete": False}
        counts[str(cap)] = stage
        try:
            heads = {site: crops for site, crops in sites[0].items() if checked(HEAD_WORDS, crops, cap, deadline)}
            tails = {site: crops for site, crops in sites[1].items() if checked(TAIL_WORDS, crops, cap, deadline)}
            stage["names"], stage["placeholders"] = len(heads), len(tails)
            for (a, head), (b, tail) in product(heads.items(), tails.items()):
                if perf_counter() > deadline:
                    raise BudgetReached
                if a[0] == b[0]:
                    continue
                accepted = checked(HEAD_WORDS + TAIL_WORDS, head + tail, cap, deadline)
                stage["joined_solver_calls"] += 1
                if accepted is None:
                    continue
                stage["exact_layout_support"] += 1
                trained = set().union(*map(set, head))
                long = trained.intersection(set().union(*map(set, tail[:2])))
                short = trained.intersection(set().union(*map(set, tail[2:])))
                detail = {"layout": a + b, "words": accepted, "forecast": [len(long), len(short), len(long | short)]}
                if stage["witness"] is None:
                    stage["witness"] = detail
                if long and short and len(long | short) >= 4:
                    stage["forecast_layout_support"] += 1
                    if stage["forecast_witness"] is None:
                        stage["forecast_witness"] = detail
            stage["complete"] = True
        except BudgetReached:
            return counts
    return counts


def population():
    return math.prod(math.factorial(len(w)) // math.prod(math.factorial(n) for n in Counter(w).values())
                     for w in HEAD_WORDS + TAIL_WORDS)


def main():
    utc, started = screen.utc_now(), perf_counter()
    known = controls()
    rows = screen.csv_bodies(screen.CSV_PATH)
    assert rows == screen.physical_bodies(screen.JSON_PATH, screen.NAMES)
    result = scan(rows, started + RETRY_BUDGET)
    receipt = {"start_utc": utc, "end_utc": screen.utc_now(),
               "elapsed_seconds": perf_counter() - started, "exact_source_size": population(),
               "controls": known, "eye": result}
    OUTPUT.write_text(json.dumps(receipt, ensure_ascii=False, separators=(",", ":")) + "\n",
                      encoding="utf-8")
    print(json.dumps({key: receipt[key] for key in ("elapsed_seconds", "exact_source_size", "eye")},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
