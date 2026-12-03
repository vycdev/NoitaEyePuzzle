"""Exact matched-membership risk across nested sizes of a natural crib bank."""

import argparse
import hashlib
import math
from collections import Counter, defaultdict
from pathlib import Path

from census import (
    ARMS, calibration, calibration_frontier, labeled_signature, make_contexts,
    primary_trace, separate_signature,
)
from common import (
    BULK, HOLD, LENGTHS, NOTE, RESULTS, SIZE, WIDTH, Budget, checked_load, codes,
    file_pin, load, model, oracle, rng, save, verified_menu,
)
from packets import context_pool, index_book


SEEDS = range(163300, 163396)
WIDTHS = (WIDTH, WIDTH + HOLD)
CPU_LIMIT = 700


def note_pin():
    note = NOTE.read_text(encoding="utf-8")
    fixed = note.split("### Follow-up 2 — Scale a matched source bank across the edition\n", 1)[1]
    fixed = fixed.split("\n### Follow-up", 1)[0].split("\n## Results\n", 1)[0]
    return hashlib.sha256(fixed.encode()).hexdigest()


def freeze(utc):
    dependencies = [Path(__file__), Path(__file__).with_name("census.py")]
    save(BULK / "menu-size-freeze.json", {
        "utc": utc, "code": {p.name: file_pin(p) for p in dependencies}, "protocol": note_pin(),
        "primary": file_pin(RESULTS / "primary.json"), "census": file_pin(RESULTS / "census.json"),
        "seeds": [SEEDS.start, SEEDS.stop], "cpu_seconds": CPU_LIMIT, "widths": WIDTHS,
    })


def source_groups(verse, locations):
    origins = defaultdict(Counter)
    skipped = 0
    for runo, _, _, offset in locations:
        if runo < 9:
            continue
        if offset + LENGTHS[-1] > len(verse):
            skipped += 1
            continue
        source = verse[offset:offset + WIDTH + HOLD]
        origins[source[:WIDTH]][source] += 1
    heads = sorted(origins)
    same16 = Counter(head[:WIDTH - 1] for head in heads)
    tokens, owner, weight, close = [], [], [], []
    for i, head in enumerate(heads):
        continuations = origins[head]
        occurrence_count = sum(continuations.values())
        for source, count in sorted(continuations.items()):
            tokens.append(codes(source))
            owner.append(i)
            weight.append(count / occurrence_count)
            close.append(same16[head[:WIDTH - 1]] > 1)
    assert len(set(owner)) == len(heads)
    return heads, tokens, owner, weight, close, skipped, sum(sum(rows.values()) for rows in origins.values())


def matches_by_schedule(frontier, tokens, owners, ciphertext, budget):
    masks = {depth: [0] * len(tokens) for depth in WIDTHS}
    for schedule, bindings in frontier:
        budget.check()
        by_slot = [-1] * SIZE
        by_glyph = [-1] * SIZE
        for slot, glyph, _ in bindings:
            by_slot[slot] = by_glyph[glyph] = glyph
        first = {depth: defaultdict(int) for depth in WIDTHS}
        second = {depth: defaultdict(int) for depth in WIDTHS}
        for i, (src, entry) in enumerate(zip(tokens, owners)):
            if i % 256 == 0:
                budget.check()
            code = labeled_signature(primary_trace(src, schedule), by_slot)
            literal, _ = oracle.trace(src, range(SIZE), schedule)
            pattern, fixed = separate_signature(literal, by_slot)
            mask = 1 << entry
            for depth in WIDTHS:
                first[depth][code[:depth]] |= mask
                second[depth][(pattern[:depth], fixed[:depth])] |= mask
        for i, wire in enumerate(ciphertext):
            if i % 256 == 0:
                budget.check()
            code = labeled_signature(wire, by_glyph)
            pattern, fixed = separate_signature(wire, by_glyph)
            for depth in WIDTHS:
                proposed = first[depth].get(code[:depth], 0)
                checked = second[depth].get((pattern[:depth], fixed[:depth]), 0)
                assert checked == proposed, (schedule, i, depth)
                masks[depth][i] |= proposed
    return masks


def count_bits(mask):
    return bin(mask).count("1")


def sole_probability(population, hits, draw):
    def no_hit(n, m, k):
        if n - m < k:
            return 0.0
        return math.prod((n - k - i) / (n - i) for i in range(m))

    true_unique = no_hit(population, hits, draw - 1)
    null_any = 1 - no_hit(population, hits, draw)
    null_unique = (hits * draw / population) * no_hit(population - 1, hits - 1, draw - 1) if hits else 0.0
    denom = math.comb(population, draw)
    exact = (
        math.comb(population - hits, draw - 1) / math.comb(population, draw - 1),
        (denom - math.comb(population - hits, draw)) / denom,
        hits * math.comb(population - hits, draw - 1) / denom,
    )
    computed = (true_unique, null_any, null_unique)
    assert max(abs(a - b) for a, b in zip(computed, exact)) < 1e-13
    return computed


def calculate(masks, owners, weights, close, n, menu_sizes, cache):
    histogram = {depth: {"all": defaultdict(float), "near16": defaultdict(float)} for depth in WIDTHS}
    alias_counts = {depth: Counter() for depth in WIDTHS}
    maximum = {depth: 0 for depth in WIDTHS}
    for i, (entry, weight, near) in enumerate(zip(owners, weights, close)):
        true = 1 << entry
        before, after = (masks[depth][i] for depth in WIDTHS)
        assert before & true and after & true and after & before == after
        for depth, mask in zip(WIDTHS, (before, after)):
            n_aliases = count_bits(mask ^ true)
            histogram[depth]["all"][n_aliases] += weight
            if near:
                histogram[depth]["near16"][n_aliases] += weight
            alias_counts[depth][n_aliases] += 1
            maximum[depth] = max(maximum[depth], n_aliases)
    result = {}
    for depth in WIDTHS:
        risks = {}
        for kind, mass in histogram[depth].items():
            denom = sum(mass.values())
            risks[kind] = {}
            for menu in menu_sizes:
                total_risk = [0.0, 0.0, 0.0]
                for hits, weight in mass.items():
                    if (hits, menu) not in cache:
                        cache[hits, menu] = sole_probability(n - 1, hits, menu)
                    for i, value in enumerate(cache[hits, menu]):
                        total_risk[i] += value * weight / denom
                risks[kind][str(menu)] = total_risk
        result[str(depth)] = {"risks": risks, "distinct_source25_alias_histogram": dict(alias_counts[depth]),
                              "max_other_entries": maximum[depth]}
    return result


def study(utc):
    settings = load(BULK / "menu-size-freeze.json")
    assert settings["protocol"] == note_pin()
    assert all(pin == file_pin(Path(__file__).with_name(name)) for name, pin in settings["code"].items())
    primary = checked_load(RESULTS / "primary.json", settings["primary"])
    census = checked_load(RESULTS / "census.json", settings["census"])
    cumulative = sum(primary[k]["cpu_seconds"] for k in ("scan", "replay")) + primary["score_cpu_seconds"] + census["cpu_seconds"]
    budget = Budget(limit=min(CPU_LIMIT, 2400 - cumulative - 5))
    verse, locations, _ = index_book()
    heads, tokens, owners, weights, close, skipped, occurrences = source_groups(verse, locations)
    n = len(heads)
    menu_sizes = (159, 1024, 4096, n - 1)
    assert menu_sizes == tuple(sorted(set(menu_sizes)))
    close_prefixes = len({entry for entry, near in zip(owners, close) if near})
    assert close_prefixes > 0
    choices = list(context_pool(locations, len(verse)))
    tree = model.Verse("FI30")
    tree.text = verse[:next(offset for runo, _, _, offset in locations if runo == 9) - 1]
    menu = verified_menu("FI30")
    rows, cache = [], {}
    for seed in SEEDS:
        try:
            budget.check()
            deck = list(range(SIZE))
            rng(seed, "deck").shuffle(deck)
            planted = rng(seed, "schedule").choice(menu)
            cipher = [oracle.trace(text, deck, planted)[0] for text in tokens]
            contexts = make_contexts(verse, tree, choices, seed)
            outcomes = {}
            for arm in ARMS:
                known, wire = calibration(contexts[arm], deck, planted)
                frontier = calibration_frontier(known, wire, menu, budget)
                assert any(schedule == planted for schedule, _ in frontier)
                matches = matches_by_schedule(frontier, tokens, owners, cipher, budget)
                outcomes[arm] = calculate(matches, owners, weights, close, n, menu_sizes, cache)
            budget.check()
            rows.append({"seed": seed, "arms": outcomes})
        except TimeoutError:
            break
        if len(rows) % 4 == 0:
            print(f"Audited {len(rows)} broad-bank paired sheets in {budget.elapsed:.1f} CPU seconds", flush=True)
    save(RESULTS / "menu_size.json", {
        "utc": utc, "settings": settings, "cpu_seconds": budget.elapsed, "wall_seconds": budget.wall,
        "eligible_source17": n, "eligible_source25": len(tokens), "eligible_line_occurrences": occurrences,
        "unavailable_end_of_book_starts": skipped, "available_same16_prefixes": close_prefixes,
        "menu_sizes": menu_sizes, "risk_order": ("correct_unique_given_in", "any_given_out", "false_unique_given_out"),
        "checked_hypergeometric_pairs": len(cache), "unknown_seeds": list(SEEDS[len(rows):]), "records": rows,
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "study"))
    parser.add_argument("--utc", required=True)
    args = parser.parse_args()
    {"freeze": freeze, "study": study}[args.stage](args.utc)
