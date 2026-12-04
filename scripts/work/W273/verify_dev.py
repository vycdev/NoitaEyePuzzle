"""Independent development audits and exact short-order near-copy controls."""

import argparse
import itertools
import time
import unicodedata
from collections import Counter, defaultdict

from audit import check_solved, convolution, edge_counts, forward, impulse, independent_census
from healing import order
from samples import Exhausted, load_books, make_plant
from selector import models, solve_ticket
from spec import (
    ALPHABET, BODIES, BULK, CALIBRATION, KEYS, LENGTHS, MOD, OUT, PALETTES, PREFIX,
    SOURCES, TRAIN, hamming, read, rng_for, text, utc, write,
)


def from_roman(numeral):
    values = {"I": 1, "V": 5, "X": 10, "L": 50}
    terms = [values[char] for char in numeral]
    return sum(-value if value < next_value else value
               for value, next_value in zip(terms, terms[1:] + [0]))


def independent_books():
    books = {}
    for language, path in SOURCES.items():
        chapters, subtitles = [], False
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            if line == "EPILOGUE" and language == "EN":
                break
            if line.startswith("*** END OF THE PROJECT GUTENBERG"):
                break
            if language == "EN":
                if line.startswith("RUNE ") and line.rstrip().endswith("."):
                    assert from_roman(line.rstrip()[5:-1]) == len(chapters) + 1
                    chapters.append([])
                    subtitles = True
                    continue
                if subtitles:
                    if line.strip():
                        subtitles = False
                    continue
            else:
                heading = line.strip().split()
                indent = len(line) - len(line.lstrip(" "))
                if (2 <= indent <= 4 and len(heading) == 2 and heading[-1] == "runo"
                        and heading[0].isalpha() and heading[0].istitle()):
                    chapters.append([])
                    continue
            if chapters:
                chapters[-1].append(line)
        assert len(chapters) == 50
        legal = {ALPHABET[rank] for rank in PALETTES[language] if ALPHABET[rank] != " "}
        books[language] = {}
        for n, chapter in enumerate(chapters, 1):
            word_stream = (
                char if char in legal else " "
                for char in unicodedata.normalize("NFC", "\n".join(chapter)).upper()
            )
            clean = " ".join("".join(word_stream).split())
            books[language][n] = bytes(ALPHABET.index(char) for char in clean)
    return books


def verify_normalization():
    independent = independent_books()
    assert independent == load_books()
    models_by_rune = {}
    for language, runes in independent.items():
        counts = Counter()
        for rune in TRAIN:
            body = runes[rune]
            counts.update(tuple(body[t:t + 3]) for t in range(len(body) - 2))
        models_by_rune[language] = [list(triple) + [n] for triple, n in sorted(counts.items())]
    return independent, models_by_rune


def verify_swaps(dev, pressure):
    edge_recounts, complete_censuses = 0, 0
    for ticket, reported in pressure["transpositions"].items():
        parent = dev["tickets"][ticket]["cipher"]
        edge_matches, legal_matches = set(), set()
        for index, body in enumerate(parent):
            original = Counter(zip(body, body[1:]))
            for i, j in itertools.combinations(range(PREFIX + 1, len(body) - 1), 2):
                if body[i] == body[j]:
                    continue
                trial = body[:]
                trial[i], trial[j] = trial[j], trial[i]
                edge_recounts += 1
                if Counter(zip(trial, trial[1:])) != original:
                    continue
                label = (BODIES[index], i, j)
                edge_matches.add(label)
                edited = parent[:]
                edited[index] = trial
                census = independent_census(edited)
                complete_censuses += 1
                if any(census.values()):
                    legal_matches.add(label)
        signature = lambda row: (row["body"], *row["positions"])
        assert edge_matches == {signature(row) for row in reported["edge_matched"]}
        assert legal_matches == {signature(row) for row in reported["palette_legal"]}
    return {"direct_full_edge_recounts": edge_recounts, "independent_censuses": complete_censuses}


def locate_trials(plant, language, key, period):
    allowed = PALETTES[language]
    weights = impulse(key, max(LENGTHS))
    for slot, (plain, cipher) in enumerate(zip(plant["text"], plant["cipher"])):
        peers = defaultdict(list)
        for t in range(PREFIX + 1, len(cipher) - 1):
            peers[cipher[t - 1], cipher[t + 1], t % period].append(t)
        for group in peers.values():
            for i, j in itertools.combinations(group, 2):
                if j - i < 3 or cipher[i] == cipher[j]:
                    continue
                assert weights[j - i] == 1 and weights[j - i - 1] == 0
                delta = (cipher[j] - cipher[i]) % MOD
                mid = [(plain[t] + delta * weights[t - i]) % MOD for t in range(i, j)]
                if not set(mid) <= allowed:
                    yield None
                    continue
                decoded = plain[:i] + mid + plain[j:]
                edited = cipher[:]
                edited[i], edited[j] = edited[j], edited[i]
                assert edge_counts(cipher) == edge_counts(edited)
                assert Counter(cipher) == Counter(edited)
                assert cipher[:PREFIX + 1] == edited[:PREFIX + 1] and cipher[-1] == edited[-1]
                assert convolution(edited, weights) == decoded
                assert forward(decoded, key) == edited
                yield slot, i, j, decoded, edited


def near_copy_sources(books, counts, cutoffs):
    tables = models(counts)
    periods = {key: period for key in KEYS if (period := order(key)) <= 14}
    totals, representatives = [], {}
    for language in PALETTES:
        best = None
        for key, period in periods.items():
            complete, source_caps, candidates, legal = 0, 0, 0, 0
            for ordinal in range(1, 65):
                random = rng_for("targeted-null", language, *key, ordinal)
                try:
                    plant = make_plant(books[language], CALIBRATION, key, random, [])
                except Exhausted:
                    source_caps += 1
                    continue
                complete += 1
                for candidate in locate_trials(plant, language, key, period):
                    candidates += 1
                    if candidate is None:
                        continue
                    legal += 1
                    slot, i, j, decoded, edited = candidate
                    changed = sum(a != b for a, b in zip(decoded, plant["text"][slot]))
                    merit = (changed, key, ordinal, slot, i, j)
                    if best is None or merit < best["merit"]:
                        ciphers = plant["cipher"][:]
                        ciphers[slot] = edited
                        best = {"merit": merit, "cipher": ciphers, "plant": plant}
            totals.append({
                "language": language, "key": key, "period": period, "complete": complete,
                "source_caps": source_caps, "proposed": candidates, "legal": legal,
            })
        if best is not None:
            result = solve_ticket(best["cipher"], tables, cutoffs)
            census = check_solved(best["cipher"], result, counts, cutoffs)
            changed, key, _, _, _, _ = best["merit"]
            assert hamming(census[language][key], best["plant"]["text"]) == changed
            assert hamming(best["cipher"], best["plant"]["cipher"]) == 2
            representatives[language] = {**best, "result": result}
    return totals, representatives


def run():
    started = utc()
    cpu_start = time.process_time()
    development = read(BULK / "development.json")
    books, counts = verify_normalization()
    assert counts == development["counts"]
    direct = verify_swaps(development, read(OUT / "pressure.json"))
    results, examples = near_copy_sources(books, counts, development["cutoffs"])
    print("short-order plants", sum(row["complete"] for row in results),
          "legal swaps", sum(row["legal"] for row in results),
          "examples", sorted(examples), flush=True)
    examples_hash = write(BULK / "short_order_examples.json", examples)
    write(OUT / "verify_dev.json", {
        "started": started, "finished": utc(), "cpu_seconds": time.process_time() - cpu_start,
        "rune_counts": {language: len(runes) for language, runes in books.items()},
        "training_count_cells": {language: len(table) for language, table in counts.items()},
        **direct, "near_copy_sources": results, "examples_sha256": examples_hash,
        "examples": {
            language: {
                "plain_changes": row["merit"][0], "key": row["merit"][1],
                "source_draw": row["merit"][2], "body": BODIES[row["merit"][3]],
                "positions": row["merit"][4:],
                "legal_key_language_cells": len(row["result"]["census"]),
                "offer_key": row["result"]["offer"]["key"] if row["result"]["offer"] else None,
            }
            for language, row in examples.items()
        },
    })


def review():
    for language, example in read(BULK / "short_order_examples.json").items():
        offer = example["result"]["offer"]
        if offer is None:
            print(language, "no offer")
            continue
        print(language, "selected", offer["key"])
        for name, body in zip(BODIES, offer["text"]):
            print(f"{name}  {text(body)}")
        print()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("run", "review"))
    args = parser.parse_args()
    {"run": run, "review": review}[args.command]()


if __name__ == "__main__":
    main()
