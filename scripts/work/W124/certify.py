"""Certify pair bindings against every legal one-span transposition repair."""

import itertools
import random
import time
from collections import Counter, defaultdict
from pathlib import Path

import dose
import fresh
from ceiling import section_hash
from one_wrong_span import SWAPS
from prepare import RESULTS, digest, read_json, utc, write_json


HEADING = "### Follow-up 10 — Exact anchor certification with one possibly wrong span"
SEED = 124051
TINY_SEED = 124052
DRAWS = 16


def chart_from(spans):
    seen, uses = {}, {}
    for row in spans:
        for glyph, pair in row:
            if seen.setdefault(glyph, pair) != pair or uses.setdefault(pair, glyph) != glyph:
                return None
    return seen


def single_values(possible):
    return {glyph: next(iter(names)) for glyph, names in possible.items() if len(names) == 1}


def register(chart, possible, bank, absent):
    for g, p in chart.items():
        possible[g].add(p)
    if len(absent) == 1:
        possible[absent[0]].update(bank.difference(chart.values()))


def certify(spans, vocabulary):
    bank = set(vocabulary)
    swaps = list(itertools.combinations(vocabulary, 2))
    absent = sorted(set(range(len(bank))).difference(g for row in spans for g, _ in row))
    possible = defaultdict(set)
    no_error = chart_from(spans)
    if no_error is not None:
        register(no_error, possible, bank, absent)

    for i, row in enumerate(spans):
        fixed = chart_from(spans[:i] + spans[i + 1:])
        if fixed is None:
            continue
        touched = dict(row)
        owner = {p: g for g, p in touched.items()}
        assert len(touched) == len(owner)
        used = set(fixed.values())

        def permits(old, new):
            if old not in owner:
                return True
            glyph = owner[old]
            return fixed[glyph] == new if glyph in fixed else new not in used

        bad = [p for p in owner if not permits(p, p)]
        if len(bad) > 2:
            continue
        if len(bad) == 2:
            candidates = [tuple(bad)]
        elif len(bad) == 1:
            candidates = [(bad[0], q) for q in vocabulary if q != bad[0]]
        else:
            candidates = swaps

        changed = Counter()
        feasible = 0
        for a, b in candidates:
            if not (permits(a, b) and permits(b, a)):
                continue
            feasible += 1
            for old, new in ((a, b), (b, a)):
                if old in owner:
                    changed[old] += 1
                    possible[owner[old]].add(new)
            if len(absent) == 1:
                translation = {a: b, b: a}
                remaining = bank - used - {translation.get(p, p) for p in owner}
                assert len(remaining) == 1
                possible[absent[0]].update(remaining)
        if feasible:
            for g, p in fixed.items():
                possible[g].add(p)
            for g, p in touched.items():
                if changed[p] < feasible:
                    possible[g].add(p)

    # With at least two unseen glyphs, each feasible partial chart leaves them interchangeable.
    return single_values(possible)


def verify_complete(full, spans):
    faulty = [row for row in spans if any(full[g] != p for g, p in row)]
    if not faulty:
        return True
    if len(faulty) > 1:
        return False
    p, q = next((p, full[g]) for g, p in faulty[0] if full[g] != p)
    values = {p: q, q: p}
    return all(values.get(p, p) == full[g] for g, p in faulty[0])


def literal_repairs(spans, vocabulary):
    possible = defaultdict(set)
    bank = set(vocabulary)
    absent = sorted(set(range(len(bank))).difference(g for row in spans for g, _ in row))
    clean = chart_from(spans)
    if clean is not None:
        register(clean, possible, bank, absent)
    for i, suspicious in enumerate(spans):
        fixed = chart_from(spans[:i] + spans[i + 1:])
        if fixed is None:
            continue
        for a, b in itertools.combinations(vocabulary, 2):
            chart = dict(fixed)
            inverse = {p: g for g, p in fixed.items()}
            for glyph, observed in suspicious:
                value = b if observed == a else a if observed == b else observed
                if chart.setdefault(glyph, value) != value or inverse.setdefault(value, glyph) != glyph:
                    break
            else:
                register(chart, possible, bank, absent)
    return single_values(possible)


def corrupt(spans, span, a, b, full):
    translation = {full[a]: full[b], full[b]: full[a]}
    observed = list(spans)
    observed[span] = [(g, translation.get(p, p)) for g, p in spans[span]]
    return observed


def check_clean_theorem(spans, full, computed):
    supporters = Counter(g for row in spans for g in {label for label, _ in row})
    unbound = sorted(set(full) - supporters.keys())
    assert len(unbound) >= 2
    target = {g: full[g] for g in supporters if supporters[g] >= 2}
    assert target == computed
    outsider = unbound[0]
    alternatives = 0
    for i, row in enumerate(spans):
        for g in {label for label, _ in row}:
            if supporters[g] == 1:
                alternative = dict(full)
                alternative[g], alternative[outsider] = alternative[outsider], alternative[g]
                assert alternative[g] != full[g] and len(set(alternative.values())) == len(full)
                assert all(alternative[label] == pair for j, rows in enumerate(spans) if i != j
                           for label, pair in rows)
                assert verify_complete(alternative, spans)
                alternatives += 1
    return alternatives


def metrics(bindings, cipher, truth):
    starts = covered = exact = 0
    for labels, material in zip(cipher, truth):
        starts += len(labels) - 2
        for i in range(len(labels) - 2):
            if all(g in bindings for g in labels[i:i + 3]):
                covered += 1
                exact += "".join(bindings[g] for g in labels[i:i + 3]) == "".join(material[i:i + 3])
    return {
        "starts": starts, "covered": covered, "exact": exact,
        "at_least_20_percent": 5 * covered >= starts,
        "certified_glyphs": len(bindings),
    }


def tiny_replay():
    rng = random.Random(TINY_SEED)
    for size in (3, 4, 5):
        pool = tuple(range(size))
        tables = [dict(enumerate(order)) for order in itertools.permutations(pool)]
        for i in range(50):
            chart = rng.choice(tables)
            spans = [[(g, chart[g]) for g in pool if rng.randrange(2)] for _ in range(3)]
            if i % 2:
                a, b = rng.sample(pool, 2)
                spans = corrupt(spans, rng.randrange(len(spans)), a, b, chart)
            possible = defaultdict(set)
            for option in tables:
                if verify_complete(option, spans):
                    for g, meaning in option.items():
                        possible[g].add(meaning)
            assert certify(spans, pool) == single_values(possible)
    return 150


def compare_packet(given, secret, vocabulary, rng):
    full = dict(zip(secret["chart"], vocabulary))
    spans = [[tuple(cell) for cell in row if cell is not None] for row in given["labelled"]]
    ciphertext, truth = given["holdouts"], secret["pairs"][6:]
    clean = certify(spans, vocabulary)
    alternative_count = check_clean_theorem(spans, full, clean)
    authentic = metrics(clean, ciphertext, truth)
    active = []
    for i, row in enumerate(spans):
        seen = {g for g, _ in row}
        active.extend((i, a, b) for a, b in SWAPS if a in seen or b in seen)
    noisy = []
    for k, (span, a, b) in enumerate(rng.sample(active, DRAWS)):
        observed = corrupt(spans, span, a, b, full)
        assert verify_complete(full, observed)
        repaired = certify(observed, vocabulary)
        if k in (0, DRAWS - 1):
            assert repaired == literal_repairs(observed, vocabulary)
        score = metrics(repaired, ciphertext, truth)
        assert score["exact"] == score["covered"]
        noisy.append({"span": span + 1, "swap": [a, b], **score})
    assert authentic["exact"] == authentic["covered"]
    return {
        "clean": authentic, "corrupt": noisy, "clean_singleton_counterexample_charts": alternative_count,
        "active_menu": len(active),
    }


def main():
    started, tick = utc(), time.monotonic()
    rng = random.Random(SEED)
    visible, answers, anchor = map(read_json, (fresh.DISCLOSURES, fresh.ANSWERS, fresh.RESULT))
    assert digest(fresh.DISCLOSURES) == anchor["prediction_seal"]["disclosures_sha256"]
    assert digest(fresh.ANSWERS) == anchor["preparation"]["answers_sha256"]
    inventory = fresh.reserved_inputs()["books"]
    tiny = tiny_replay()
    books = {}
    for language, cohort in visible["packets"].items():
        pairs = [p for p, _ in inventory[language]["inventory"]]
        rows = [compare_packet(given["singleton64"], answer, pairs, rng)
                for given, answer in zip(cohort, answers[language])]
        clean = [row["clean"] for row in rows]
        noisy = [w for row in rows for w in row["corrupt"]]
        clean_pass = sum(n["at_least_20_percent"] for n in clean)
        noisy_pass = sum(n["at_least_20_percent"] for n in noisy)
        books[language] = {
            "packets": rows, "clean_packets_at_20_percent": clean_pass, "noisy_draws_at_20_percent": noisy_pass,
            "clean_covered": sum(row["covered"] for row in clean),
            "noisy_covered": sum(row["covered"] for row in noisy),
            "noisy_draws": len(noisy), "literal_noisy_draws_replayed": 2 * len(rows),
            "clean_counterexample_charts": sum(row["clean_singleton_counterexample_charts"] for row in rows),
            "coverage_qualifies": clean_pass >= 18 and 4 * noisy_pass >= 3 * len(noisy),
        }
    receipt = {
        **dose.timing(started, tick), "books": books, "protocol_sha256": section_hash(HEADING),
        "script_sha256": digest(Path(__file__)), "seed": SEED, "tiny_seed": TINY_SEED,
        "tiny_complete_chart_replays": tiny, "draws_per_packet": DRAWS,
        "command": "python3 -B scripts/work/W124/certify.py",
    }
    write_json(RESULTS / "certify.json", receipt)
    print({lang: [row["clean_packets_at_20_percent"], row["noisy_draws_at_20_percent"], row["noisy_draws"]]
           for lang, row in books.items()})


if __name__ == "__main__":
    main()
