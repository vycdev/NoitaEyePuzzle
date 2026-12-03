"""Exact population census of substitution opportunity over later-rune starts."""

import argparse
import random
import time
from collections import Counter, defaultdict
from fractions import Fraction
from runpy import run_path

from common import (
    ALPHABET, CARRIER, CORE, CORPORA, EXCESSES, GENERATED, HALO, HERE,
    RESULTS, STARTS, WARM, load, no_doubles, record, save, utc,
)

HORIZONS = {58: (8, 16), 106: (8, 16, 24, 32, 48, 64)}
END_CORE = WARM + CORE


def bin_name(excess):
    return next((name for name, supported in EXCESSES.items() if excess in supported), None)


def observe(tally, language, length, stratum, width, exact, opportunity, forbidden, alphabet_size):
    row = tally[language, length, stratum, width, forbidden]
    legal = alphabet_size - forbidden
    row["sites"] += 1
    row["legal_glyphs"] += legal
    row["predicted_calls"] += exact
    row["insufficient_arrows"] += legal if not opportunity else 0
    row["unchanged_compatible"] += legal - exact if opportunity else 0


def primary_book(language, work, sample):
    from generate import read_book

    receipts = {}
    runes, alphabet = read_book(language, receipts)
    ranks = {letter: i for i, letter in enumerate(ALPHABET)}
    roots, admitted = Counter(), Counter()
    tallies = defaultdict(Counter)
    for rune in range(26, 51):
        rank = [ranks[letter] for letter in runes[rune]]
        padded = [0, 0] + rank
        emitted = [3 * letter + (previous + 2 * older) % 3
                   for letter, previous, older in zip(rank, padded[1:], padded)]
        doubles = [0]
        for i, glyph in enumerate(emitted):
            doubles.append(doubles[-1] + (i > 0 and glyph == emitted[i - 1]))
        for length, widths in HORIZONS.items():
            for start in range(len(emitted) - length + 1):
                roots[length] += 1
                core = set(emitted[start + WARM:start + END_CORE])
                density = bin_name(CORE - len(core))
                if density is None:
                    continue
                first = 3 * rank[start]
                second = 3 * rank[start + 1] + (rank[start] % 3)
                if (doubles[start + length] != doubles[start + 3]
                        or first == second or second == emitted[start + 2]):
                    continue
                admitted[length, density, rune] += 1
                if length == 106:
                    sample[language, density].append((rune, start))
                for width in widths:
                    inner_end = start + END_CORE + HALO
                    extent = inner_end + width
                    opportunity = len(core.intersection(emitted[inner_end:extent])) >= 2
                    counts = Counter(emitted[start + WARM:extent])
                    for site in range(start + END_CORE, start + END_CORE + 4):
                        banned = len(set(emitted[site - 1:site + 2]))
                        if not opportunity:
                            success = 0
                        elif counts[emitted[site]] > 1:
                            success = 3 * len(alphabet) - banned
                        else:
                            success = len(counts) - banned
                        observe(tallies, language, length, density, width, success,
                                opportunity, banned, 3 * len(alphabet))
    work["roots"][language] = roots
    work["admitted"].update({(language, *key): count for key, count in admitted.items()})
    work["tallies"].update(tallies)
    work["sources"].update(receipts)


def independent_book(language, work, literal):
    runes = literal["book_index"](language)
    alphabet = sorted(set("".join(runes.values())))
    table = {(letter, phase): n for n, (letter, phase) in enumerate(
        (letter, phase) for letter in alphabet for phase in range(3))}
    total = len(table)
    encrypt = literal["literal_encrypt"]
    roots, admitted = Counter(), Counter()
    tallies = defaultdict(Counter)
    for rune, text in runes.items():
        if rune < 26:
            continue
        for length, widths in HORIZONS.items():
            for start in range(len(text) - length + 1):
                roots[length] += 1
                a = encrypt(text[start:start + END_CORE], table)
                core_symbols = set(a[WARM:END_CORE])
                repeat_excess = CORE - len(core_symbols)
                if repeat_excess in (2, 3, 4):
                    density = "P11"
                elif repeat_excess in (5, 6, 7):
                    density = "P18"
                else:
                    continue
                coded = encrypt(text[start:start + length], table)
                assert a == coded[:END_CORE]
                if not all(coded[i - 1] != coded[i] for i in range(1, len(coded))):
                    continue
                admitted[length, density, rune] += 1
                for width in widths:
                    cut = END_CORE + HALO + width
                    good = len(set(coded[END_CORE + HALO:cut]) & core_symbols) >= 2
                    for site in range(END_CORE, END_CORE + 4):
                        unseen = set(coded[WARM:site] + coded[site + 1:cut])
                        banned = set(coded[site - 1:site + 2])
                        if not good:
                            wins = 0
                        elif coded[site] in unseen:
                            wins = total - len(banned)
                        else:
                            wins = len(unseen - banned)
                        observe(tallies, language, length, density, width, wins, good, len(banned), total)
    work["roots"][language] = roots
    work["admitted"].update({(language, *key): count for key, count in admitted.items()})
    work["tallies"].update(tallies)


def census():
    start_utc, started = utc(), time.perf_counter()
    actual = {"roots": {}, "admitted": {}, "tallies": {}, "sources": {}}
    independent = {"roots": {}, "admitted": {}, "tallies": {}}
    choices = defaultdict(list)
    for language in CORPORA:
        primary_book(language, actual, choices)
    primary_seconds = time.perf_counter() - started
    literal = run_path(str(HERE / "replay.py"))
    for language in CORPORA:
        independent_book(language, independent, literal)
    assert all(actual[key] == value for key, value in independent.items())
    inventory = Counter()
    for (language, length, density, _), n in actual["admitted"].items():
        inventory[language, length, density] += n
    totals = defaultdict(Counter)
    fractions = defaultdict(lambda: defaultdict(Fraction))
    for (language, length, density, width, banned), row in actual["tallies"].items():
        assert row["predicted_calls"] + row["insufficient_arrows"] + row["unchanged_compatible"] == row["legal_glyphs"]
        keys = language, length, density, width
        totals[keys].update(row)
        alphabet_size = row["legal_glyphs"] // row["sites"] + banned
        for field in ("predicted_calls", "insufficient_arrows", "unchanged_compatible"):
            fractions[keys][field] += Fraction(row[field], alphabet_size - banned)
    rates = {}
    for (language, length, density, width), row in totals.items():
        assert row["sites"] == 4 * inventory[language, length, density]
        keys = language, length, density, width
        normal = {field: value / row["sites"] for field, value in fractions[keys].items()}
        assert sum(normal.values()) == 1
        rates[keys] = {"raw": row, "exact_rates": {k: str(v) for k, v in normal.items()},
                       "decimal_rates": {k: float(v) for k, v in normal.items()}}
    minima = {}
    for length, widths in HORIZONS.items():
        reached = [width for width in widths if all(
            Fraction(rates[language, length, density, width]["exact_rates"]["predicted_calls"]) >= Fraction(3, 4)
            for language in CORPORA for density in EXCESSES)]
        minima[length] = min(reached) if reached else None
    rng = random.Random(1370501)
    sampled = [{"language": lang, "density": density, "rune": rune, "offset": start}
               for (lang, density), option in sorted(choices.items()) for rune, start in rng.sample(option, 8)]
    receipt = {
        "roots": actual["roots"], "sources": actual["sources"], "census": {
            " ".join(map(str, key)): row for key, row in rates.items()},
        "admitted": {" ".join(map(str, key)): value for key, value in inventory.items()},
        "admitted_by_rune": {" ".join(map(str, key)): value for key, value in actual["admitted"].items()},
        "minimum_joint_width": minima, "sampled_starts": sampled, "primary_seconds": primary_seconds,
        "code": record(HERE / "horizon.py"), "start_utc": start_utc, "end_utc": utc(),
        "seconds": time.perf_counter() - started,
    }
    save(RESULTS / "horizon_census.json", receipt)
    print({"roots": actual["roots"], "admitted": inventory, "minimum_joint_width": minima,
           "primary_seconds": primary_seconds, "seconds": receipt["seconds"]})


def spot():
    from score import classify

    start_utc, started = utc(), time.perf_counter()
    primary = load(RESULTS / "horizon_census.json")
    assert primary["code"] == record(HERE / "horizon.py")
    literal = run_path(str(HERE / "replay.py"))
    encrypt = literal["literal_encrypt"]
    books = {lang: literal["book_index"](lang) for lang in CORPORA}
    controls = []
    rng = random.Random(1370501)
    checked = 0
    for row in primary["sampled_starts"]:
        language, density = row["language"], row["density"]
        offset, rune = row["offset"], row["rune"]
        text = books[language][rune][offset:offset + 106]
        alphabet = sorted(set("".join(books[language].values())))
        pairs = [(letter, tag) for letter in alphabet for tag in range(3)]
        charts = [dict(zip(pairs, rng.sample(range(len(pairs)), len(pairs)))) for _ in range(2)]
        a, b = [encrypt(text, chart) for chart in charts]
        assert no_doubles(a) and no_doubles(b) and CORE - len(set(b[WARM:END_CORE])) in EXCESSES[density]
        generated = []
        for start, body in zip(STARTS[density], (a, b)):
            head = []
            tail = []
            for _ in range(start - WARM):
                neighbor = head[0] if head else body[0]
                head.insert(0, rng.choice([glyph for glyph in range(len(pairs)) if glyph != neighbor]))
            for _ in range(CARRIER - len(head)):
                neighbor = tail[-1] if tail else body[-1]
                tail.append(rng.choice([glyph for glyph in range(len(pairs)) if glyph != neighbor]))
            generated.append((head, tail))
        for width in (16, 64):
            end = END_CORE + HALO + width
            enough = len(set(b[WARM:END_CORE]) & set(b[END_CORE + HALO:end])) >= 2
            for k in range(4):
                site = END_CORE + k
                legal = set(range(len(pairs))) - set(b[site - 1:site + 2])
                present = set(b[WARM:end])
                for pool in (present & legal, legal - present):
                    if not pool:
                        continue
                    new = rng.choice(sorted(pool))
                    alternative = b[:site] + [new] + b[site + 1:]
                    packet = {
                        "starts": STARTS[density],
                        "bodies": [head + body + tail for (head, tail), body in zip(generated, (a, alternative))],
                    }
                    assert all(no_doubles(message) for message in packet["bodies"])
                    outcome = classify(packet, width)
                    correct = enough and (b[WARM:end].count(b[site]) > 1 or new in present)
                    assert (outcome["call"] == "substitution") == correct
                    assert set(outcome["types"]) <= {"substitution", "none"}
                    controls.append({"placement": row, "width": width, "site": k, "glyph_seen": new in present,
                                     "call": outcome["call"], "types": outcome["types"]})
                    checked += len(outcome["rows"])
    out = {"cases": len(controls), "candidate_checks": checked, "checks": controls,
           "start_utc": start_utc, "end_utc": utc(), "seconds": time.perf_counter() - started}
    save(RESULTS / "horizon_spot.json", out)
    print({"cases": len(controls), "candidate_checks": checked, "seconds": out["seconds"]})


if __name__ == "__main__":
    stages = {"census": census, "spot": spot}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=stages)
    stages[parser.parse_args().stage]()
